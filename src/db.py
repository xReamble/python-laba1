"""Загрузка очищенного BRFSS в SQLite или PostgreSQL и контрольные запросы."""
import argparse
import csv
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
from statistics import median
from time import perf_counter

import pandas as pd

from .config import DIMENSIONS, HEALTH_LABELS, PROCESSED, ROOT, SEX_LABELS, STATE_NAMES
from .io_utils import read_table

LOOKUPS = {"states": STATE_NAMES, "sex_codes": SEX_LABELS,
           "health_codes": HEALTH_LABELS}
INDEX = "CREATE INDEX idx_interviews_idate ON interviews(idate)"
COUNT = "SELECT COUNT(*) FROM interviews"
HEALTH = """
SELECT h.code, h.label, COUNT(*) AS interviews, AVG(i.bmi5) AS avg_bmi
FROM interviews i JOIN health_codes h ON i.health_code = h.code
GROUP BY h.code, h.label ORDER BY h.code
"""
DATES = """
SELECT state_code, seqno, idate, bmi5 FROM interviews
WHERE idate >= '2011-07-01' AND idate < '2011-07-08'
ORDER BY idate, state_code, seqno
"""


def sql_type(frame, name, engine):
    if name in {"state", "sex", "genhlth"}:
        return "SMALLINT" if engine == "postgres" else "INTEGER"
    if name == "idate":
        return "DATE" if engine == "postgres" else "TEXT"
    dtype = frame[name].dtype
    if isinstance(dtype, pd.CategoricalDtype) or pd.api.types.is_string_dtype(dtype):
        return "TEXT"
    if pd.api.types.is_integer_dtype(dtype):
        return {"Int16": "SMALLINT", "Int32": "INTEGER"}.get(str(dtype), "BIGINT")
    return "DOUBLE PRECISION" if engine == "postgres" else "REAL"


def schema_sql(frame, engine):
    lookups = [
        f"CREATE TABLE IF NOT EXISTS {dim} (code INTEGER PRIMARY KEY, label TEXT NOT NULL);"
        for dim in DIMENSIONS
    ]
    ref = {column: (key, table) for table, (column, key) in DIMENSIONS.items()}
    fields = []
    for col in frame:
        name, dim = ref.get(col, (col, None))
        definition = f'    "{name}" {sql_type(frame, col, engine)}'
        if col in {"state", "seqno"}:
            definition += " NOT NULL"
        if dim:
            definition += f" REFERENCES {dim}(code)"
        # The three source date components are separately verified before loading.
        if col not in {"imonth", "iday", "iyear"}:
            fields.append(definition)
    fields.append("    PRIMARY KEY (state_code, seqno)")
    ddl = "CREATE TABLE IF NOT EXISTS interviews (\n" + ",\n".join(fields) + "\n);"
    if engine == "postgres":
        date_parts = ", ".join(
            f"CAST(EXTRACT({part} FROM idate) AS SMALLINT) AS {col}"
            for part, col in (("month", "imonth"), ("day", "iday"), ("year", "iyear"))
        )
    else:
        date_parts = ", ".join(
            f"CAST(strftime('{part}', idate) AS INTEGER) AS {col}"
            for part, col in (("%m", "imonth"), ("%d", "iday"), ("%Y", "iyear"))
        )
    view = f"CREATE VIEW IF NOT EXISTS interview_dates AS SELECT state_code, seqno, idate, {date_parts} FROM interviews;"
    if engine == "postgres":
        view = view.replace("IF NOT EXISTS ", "OR REPLACE ").replace(
            "CREATE VIEW OR REPLACE", "CREATE OR REPLACE VIEW"
        )
    return "\n\n".join([*lookups, ddl, view]) + "\n"


def verify_dates(frame):
    for col, field in (("imonth", "month"), ("iday", "day"), ("iyear", "year")):
        actual = frame[col].astype("Int64")
        calculated = getattr(frame["idate"].dt, field).astype("Int64")
        if not actual.equals(calculated):
            raise ValueError(f"{col}: исходная часть даты не совпадает с IDATE")


def convert_batch(frame):
    frame = frame.drop(columns=["imonth", "iday", "iyear"]).copy()
    frame["idate"] = frame["idate"].dt.strftime("%Y-%m-%d")
    for _, (col, key) in DIMENSIONS.items():
        frame[col] = frame[col].astype("Int64")
        frame = frame.rename(columns={col: key})
    return frame.astype(object).where(frame.notna(), None)


def measure(cursor, query):
    def execute():
        start = perf_counter()
        cursor.execute(query)
        rows = cursor.fetchall()
        return rows, perf_counter() - start
    rows, _ = execute()
    timings = [execute()[1] for _ in range(3)]
    return rows, median(timings)


def db_connect(engine, sqlite_path):
    if engine == "sqlite":
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(sqlite_path)
        connection.execute("PRAGMA foreign_keys=ON")
        return connection
    import psycopg2
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    required = ("PG_HOST", "PG_PORT", "PG_DB", "PG_USER", "PG_PASSWORD")
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        raise ValueError(f"Заполните .env: {', '.join(missing)}")
    return psycopg2.connect(
        host=os.environ["PG_HOST"], port=os.environ["PG_PORT"],
        dbname=os.environ["PG_DB"], user=os.environ["PG_USER"],
        password=os.environ["PG_PASSWORD"], connect_timeout=5,
    )


def batch_insert(cursor, table, columns, rows, engine, copy):
    names = ", ".join(f'"{c}"' for c in columns)
    if copy:
        stream = StringIO()
        csv.writer(stream, lineterminator="\n").writerows(rows)
        stream.seek(0)
        cursor.copy_expert(f"COPY {table} ({names}) FROM STDIN WITH (FORMAT CSV)", stream)
    elif engine == "postgres":
        from psycopg2.extras import execute_values
        execute_values(cursor, f"INSERT INTO {table} ({names}) VALUES %s", rows,
                       page_size=150)
    else:
        placeholders = ", ".join("?" for _ in columns)
        cursor.executemany(f"INSERT INTO {table} ({names}) VALUES ({placeholders})", rows)


def load_data(connection, frame, engine, mode):
    cursor = connection.cursor()
    cursor.execute("DROP INDEX IF EXISTS idx_interviews_idate")
    cursor.execute("DELETE FROM interviews")
    for dim in DIMENSIONS:
        cursor.execute(f"DELETE FROM {dim}")
        batch_insert(cursor, dim, ("code", "label"), list(LOOKUPS[dim].items()),
                     engine, mode == "copy")
    for offset in range(0, len(frame), 2500):
        batch = convert_batch(frame.iloc[offset:offset + 2500])
        batch_insert(cursor, "interviews", batch.columns,
                     batch.itertuples(index=False, name=None), engine, mode == "copy")
    connection.commit()


def run_database(path, engine, sqlite_path, mode):
    frame = read_table(path)
    verify_dates(frame)
    connection = db_connect(engine, sqlite_path)
    try:
        ddl = schema_sql(frame, engine)
        cursor = connection.cursor()
        if engine == "sqlite":
            cursor.executescript(ddl)
        else:
            cursor.execute(ddl)
        start = perf_counter()
        load_data(connection, frame, engine, mode)
        load_sec = perf_counter() - start
        count, _ = measure(cursor, COUNT)
        assert count[0][0] == len(frame)
        aggregate, aggregate_sec = measure(cursor, HEALTH)
        dates, dates_sec = measure(cursor, DATES)
        cursor.execute(INDEX)
        connection.commit()
        indexed, index_sec = measure(cursor, DATES)
        assert dates == indexed
        if engine == "sqlite":
            assert cursor.execute("PRAGMA foreign_key_check").fetchall() == []
            size = sqlite_path.stat().st_size
            version = sqlite3.sqlite_version
        else:
            cursor.execute("SELECT SUM(pg_total_relation_size(oid)) FROM pg_class WHERE relname IN ('interviews','states','sex_codes','health_codes')")
            size = int(cursor.fetchone()[0])
            cursor.execute("SHOW server_version")
            version = cursor.fetchone()[0]
        return {
            "version": version, "load_sec": load_sec, "bytes": size,
            "count": count[0][0], "aggregate": aggregate,
            "aggregate_sec": aggregate_sec, "dates_rows": len(dates),
            "dates_first": dates[:3], "dates_sec": dates_sec, "indexed_sec": index_sec,
        }
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROCESSED / "clean.parquet")
    parser.add_argument("--sqlite", type=Path, default=PROCESSED / "brfss.sqlite")
    parser.add_argument("--engine", choices=("sqlite", "postgres", "ddl"), default="sqlite")
    parser.add_argument("--mode", choices=("batch", "copy", "both"), default="batch")
    args = parser.parse_args()
    if args.engine == "ddl":
        frame = read_table(args.input)
        for engine in ("sqlite", "postgres"):
            (ROOT / "sql" / f"schema_{engine}.sql").write_text(
                schema_sql(frame, engine), encoding="utf-8"
            )
        return
    if args.engine == "sqlite" and args.mode != "batch":
        parser.error("COPY доступен только для PostgreSQL")
    modes = ("batch", "copy") if args.mode == "both" else (args.mode,)
    for mode in modes:
        result = run_database(args.input, args.engine, args.sqlite, mode)
        output = args.input.parent / f"{args.engine}_{mode}.json"
        serialized = json.dumps(result, indent=2, ensure_ascii=False, default=str)
        output.write_text(serialized, encoding="utf-8")
        print(serialized)


if __name__ == "__main__":
    main()
