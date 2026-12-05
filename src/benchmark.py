"""Сопоставимые замеры форматов, изменения схемы и pandas/Polars."""
from argparse import ArgumentParser
import gc
import importlib.util
import json
from pathlib import Path
import platform
from statistics import median
import sys
from threading import Event, Thread
from time import perf_counter

import pandas as pd

from .config import GROUP, INTERIM, RAW, VALUE
from .io_utils import read_csv, read_table


def memory_reader():
    if importlib.util.find_spec("psutil"):
        import psutil
        process = psutil.Process()
        return lambda: process.memory_info().rss
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD), ("faults", wintypes.DWORD),
                *[(name, ctypes.c_size_t) for name in (
                    "peak", "rss", "peak_paged", "paged", "peak_nonpaged",
                    "nonpaged", "pagefile", "peak_pagefile"
                )],
            ]

        kernel = ctypes.WinDLL("kernel32")
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        handle = kernel.GetCurrentProcess()
        get_info = ctypes.WinDLL("psapi").GetProcessMemoryInfo
        get_info.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]

        def working_set():
            values = Counters()
            values.cb = ctypes.sizeof(values)
            return values.rss if get_info(handle, ctypes.byref(values), values.cb) else 0
        return working_set
    return None


def measure(action, read_rss=None):
    action()
    times, peaks = [], []
    for _ in range(3):
        gc.collect()
        stop = Event()
        peak = [read_rss()] if read_rss else [0]

        def sample():
            while not stop.wait(0.002):
                peak[0] = max(peak[0], read_rss())

        sampler = Thread(target=sample) if read_rss else None
        if sampler:
            sampler.start()
        start = perf_counter()
        try:
            result = action()
            times.append(perf_counter() - start)
            if read_rss:
                peak[0] = max(peak[0], read_rss())
                peaks.append(peak[0])
            del result
        finally:
            stop.set()
            if sampler:
                sampler.join()
    return {"sec": median(times), "peak_bytes": max(peaks) if peaks else None}


def formats(raw, interim, extension):
    frame = read_table(interim / f"source{extension}")
    metrics = [{"format": "CSV", "bytes": raw.stat().st_size,
                "write": measure(lambda: frame.to_csv(interim / "benchmark.csv", index=False)),
                "read": measure(lambda: read_csv(raw))}]
    pick = interim / "benchmark.pkl"
    metrics.append({"format": "Pickle",
                    "write": measure(lambda: frame.to_pickle(pick)),
                    "read": measure(lambda: pd.read_pickle(pick)),
                    "bytes": pick.stat().st_size})
    if importlib.util.find_spec("pyarrow"):
        paths = {label: interim / f"benchmark.{suffix}" for label, suffix in
                 (("Feather", "feather"), ("Parquet", "parquet"))}
        feather, parquet = paths.values()
        metrics.extend([
            {"format": "Feather", "write": measure(lambda: frame.to_feather(feather)),
             "read": measure(lambda: pd.read_feather(feather)),
             "bytes": feather.stat().st_size},
            {"format": "Parquet",
             "write": measure(lambda: frame.to_parquet(parquet, compression="snappy",
                                                       index=False)),
             "read": measure(lambda: pd.read_parquet(parquet)),
             "bytes": parquet.stat().st_size},
            {"format": "Parquet (3 столбца)", "write": None,
             "read": measure(lambda: pd.read_parquet(parquet, columns=["AGE", "GENHLTH",
                                                                       "_BMI5"])),
             "bytes": parquet.stat().st_size},
        ])
    return metrics


def schema_effect(interim, extension):
    output = {}
    for label, file, group, value in (
        ("before", f"source{extension}", "GENHLTH", "_BMI5"),
        ("after", f"source_typed{extension}", GROUP, VALUE),
    ):
        path = interim / file
        frame = read_table(path)
        memory = int(frame.memory_usage(deep=True).sum())
        categories = sum(isinstance(t, pd.CategoricalDtype) for t in frame.dtypes)
        output[label] = {"bytes": path.stat().st_size, "memory_bytes": memory,
                         "categories": categories,
                         "read": measure(lambda: read_table(path)),
                         "group": measure(lambda: frame.groupby(group, observed=True)[value]
                                          .median())}
        del frame
    return output


def libraries(parquet):
    import polars as pl
    p = pd.read_parquet(parquet)
    q = pl.read_parquet(parquet)
    labels = {"1": "Отличное", "2": "Очень хорошее", "3": "Хорошее",
              "4": "Удовлетворительное", "5": "Плохое"}
    p_codes = pd.DataFrame({GROUP: list(labels), "label": list(labels.values())})
    q_codes = pl.DataFrame({GROUP: list(labels), "label": list(labels.values())})

    def p_filter(frame):
        return frame.loc[frame[VALUE].gt(0) & frame[GROUP].notna(), [GROUP, VALUE]]

    def q_filter(frame):
        return frame.filter(pl.col(VALUE).gt(0) & pl.col(GROUP).is_not_null()).select(
            pl.col(GROUP).cast(pl.String), VALUE
        )

    def p_group(frame):
        return frame.groupby(GROUP, observed=True, as_index=False)[VALUE].median()

    def q_group(frame):
        return frame.group_by(GROUP).agg(pl.col(VALUE).median())

    def p_chain():
        return p_group(p_filter(pd.read_parquet(parquet, columns=[GROUP, VALUE]))).sort_values(
            VALUE, ascending=False
        ).merge(p_codes, how="left")

    def q_chain():
        return q_group(q_filter(pl.scan_parquet(parquet))).sort(
            VALUE, descending=True
        ).join(q_codes.lazy(), on=GROUP, how="left").collect()

    pf, qf = p_filter(p), q_filter(q)
    pg, qg = p_group(pf), q_group(qf)
    qf_lazy = qf.lazy()

    def q_group_lazy():
        return q_group(qf_lazy).collect()

    assert qg.sort(GROUP).equals(q_group_lazy().sort(GROUP))
    expected = p_chain().astype({GROUP: "string"}).sort_values(GROUP).reset_index(drop=True)
    actual = q_chain().to_pandas().astype({GROUP: "string"}).sort_values(GROUP)
    pd.testing.assert_frame_equal(expected, actual.reset_index(drop=True),
                                  check_dtype=False, check_like=True)
    operations = {
        "Чтение Parquet": (lambda: pd.read_parquet(parquet), lambda: pl.read_parquet(parquet)),
        "Фильтрация": (lambda: p_filter(p), lambda: q_filter(q)),
        "Группировка и медиана": (lambda: p_group(pf), lambda: q_group(qf)),
        "Сортировка": (lambda: pf.sort_values(VALUE), lambda: qf.sort(VALUE)),
        "Соединение": (lambda: pg.merge(p_codes, how="left"), lambda: qg.join(
            q_codes, on=GROUP, how="left")),
        "Цепочка от файла до справочника": (p_chain, q_chain),
    }
    rss = memory_reader()
    return {"polars": pl.__version__, "pandas": pd.__version__,
            "polars_lazy_group": measure(q_group_lazy, rss),
            "operations": {name: {"pandas": measure(pair[0], rss),
                                  "polars": measure(pair[1], rss)}
                           for name, pair in operations.items()}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=RAW)
    parser.add_argument("--interim", type=Path, default=INTERIM)
    parser.add_argument("--extension", choices=(".parquet", ".pkl"), default=".parquet")
    parser.add_argument("--section", choices=("all", "formats", "schema", "libraries"),
                        default="all")
    args = parser.parse_args()
    file = args.interim / "benchmark.json"
    values = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    values["runtime"] = {"python": platform.python_version(),
                         "system": platform.platform(), "pandas": pd.__version__}
    sections = {
        "formats": lambda: formats(args.raw, args.interim, args.extension),
        "schema": lambda: schema_effect(args.interim, args.extension),
        "libraries": lambda: libraries(args.interim / f"source_typed{args.extension}"),
    }
    for name in sections if args.section == "all" else (args.section,):
        values[name] = sections[name]()
        file.write_text(json.dumps(values, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
