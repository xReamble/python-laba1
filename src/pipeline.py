"""Запуск обработки из терминала VS Code или другого Python-окружения."""
import argparse
import json
import logging
from pathlib import Path

import pandas as pd

from .cleaning import STEPS, apply_schema, decode_dates_and_text, normalize_names
from .cleaning import set_types
from .config import INTERIM, LOGS, PROCESSED, RAW, schema_for
from .io_utils import column_profile, read_csv, sample_csv, write_table


def clean_step(function, frame, schema):
    return function(frame, schema) if function is set_types else function(frame)


def input_path(source, interim, sample):
    if not sample:
        return source
    target = interim / "sample_200k.csv"
    logging.info("Срез: %d строк", sample_csv(source, target))
    return target


def serialize_source(source, interim, extension):
    frame = read_csv(source)
    write_table(frame, interim / f"source{extension}")
    column_profile(frame).to_csv(interim / "columns_before.csv")
    return frame


def optimize_source(frame, interim, extension):
    schema = schema_for(frame)
    typed, _ = normalize_names(frame)
    typed, _ = decode_dates_and_text(typed)
    typed = apply_schema(typed, schema)
    write_table(typed, interim / f"source_typed{extension}")
    column_profile(typed).to_csv(interim / "columns_typed.csv")
    (interim / "schema.json").write_text(json.dumps(schema, indent=2), encoding="utf-8")
    return schema


def save_clean_result(frame, audit, output):
    write_table(frame, output)
    data = {"rows": len(frame), "columns": len(frame.columns),
            "audit": [item.summary() for item in audit]}
    output.with_suffix(".json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def run(source, output, interim, sample=False, stage="all"):
    interim.mkdir(parents=True, exist_ok=True)
    extension = output.suffix
    if stage == "sample":
        return input_path(source, interim, True)
    source = input_path(source, interim, sample)
    if stage in {"all", "serialize"}:
        frame = serialize_source(source, interim, extension)
    else:
        frame = read_csv(source)
    if stage == "serialize":
        return interim / f"source{extension}"
    if stage in {"all", "types"}:
        schema = optimize_source(frame, interim, extension)
    else:
        schema = schema_for(frame)
    if stage == "types":
        return interim / f"source_typed{extension}"
    audit = []
    for function in STEPS:
        frame, item = clean_step(function, frame, schema)
        audit.append(item)
    save_clean_result(frame, audit, output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RAW)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--stage", choices=("all", "sample", "serialize", "types", "clean"),
                        default="all")
    parser.add_argument("--interim", type=Path)
    args = parser.parse_args()
    output_name = "clean_sample.parquet" if args.sample else "clean.parquet"
    output = (args.output or PROCESSED / output_name).resolve()
    source = args.input.resolve()
    interim = (args.interim or (INTERIM / "sample" if args.sample else INTERIM)).resolve()
    if (output == source or output.is_relative_to(RAW.parent)
            or interim.is_relative_to(RAW.parent)):
        parser.error("Промежуточные файлы и результат должны лежать вне data/raw")
    LOGS.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(LOGS / "cleaning.log", encoding="utf-8"),
                  logging.StreamHandler()],
    )
    try:
        logging.info("Результат: %s", run(source, output, interim, args.sample, args.stage))
    except (OSError, ValueError, ImportError, pd.errors.ParserError) as error:
        logging.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
