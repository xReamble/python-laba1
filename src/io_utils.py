"""Чтение исходных данных, создание среза и запись таблиц."""
import csv
from itertools import islice
from pathlib import Path

import pandas as pd

from .config import SAMPLE_ROWS

READ_OPTIONS = {"encoding": "utf-8-sig", "float_precision": "round_trip",
                "low_memory": False, "on_bad_lines": "error"}


def read_csv(path, nrows=None):
    if not Path(path).is_file():
        raise FileNotFoundError(f"Исходный файл отсутствует: {path}")
    if Path(path).suffix.lower() != ".csv":
        raise ValueError(f"Ожидался файл CSV: {path}")
    frame = pd.read_csv(path, nrows=nrows, **READ_OPTIONS)
    required = {"_STATE", "SEQNO", "IDATE", "GENHLTH", "SEX", "AGE", "_BMI5"}
    if missing := required.difference(frame.columns):
        raise ValueError(f"Отсутствуют обязательные столбцы: {sorted(missing)}")
    return frame


def sample_csv(source, target, nrows=SAMPLE_ROWS):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".tmp")
    count = 0
    with open(source, newline="", encoding="utf-8-sig") as src:
        with temporary.open("w", newline="", encoding="utf-8") as dst:
            rows = csv.reader(src, strict=True)
            writer = csv.writer(dst, lineterminator="\n")
            header = next(rows)
            writer.writerow(header)
            for row in islice(rows, nrows):
                if len(row) != len(header):
                    raise ValueError(f"Неверное количество полей в строке {rows.line_num}")
                writer.writerow(row)
                count += 1
    temporary.replace(target)
    return count


def write_table(frame, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_stem(path.stem + ".tmp")
    if path.suffix == ".parquet":
        frame.to_parquet(temporary, engine="pyarrow", compression="snappy", index=False)
    elif path.suffix == ".pkl":
        frame.to_pickle(temporary)
    else:
        raise ValueError(f"Формат результата должен быть .parquet или .pkl: {path}")
    temporary.replace(path)


def read_table(path):
    path = Path(path)
    if path.suffix == ".parquet":
        return pd.read_parquet(path, engine="pyarrow")
    if path.suffix == ".pkl":
        return pd.read_pickle(path)
    raise ValueError(f"Неизвестный формат таблицы: {path}")


def column_profile(frame):
    return pd.DataFrame({
        "type": frame.dtypes.astype(str),
        "unique": frame.nunique(),
        "missing": frame.isna().sum(),
        "missing_pct": frame.isna().mean().mul(100),
        "memory_bytes": frame.memory_usage(deep=True, index=False),
    })
