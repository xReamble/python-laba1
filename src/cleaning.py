"""Воспроизводимые правила, применяемые к полному набору и к срезу."""
from dataclasses import asdict, dataclass
import logging

import pandas as pd

from .config import BYTE_COLUMNS, KEY, MISSING_CODES, RANGES, STATE_NAMES
from .config import column_name


@dataclass
class Audit:
    step: str
    before: int
    after: int
    changed: int
    details: dict

    def summary(self):
        return {**asdict(self), "removed": self.before - self.after}


def result(step, before, frame, changed=0, **details):
    entry = Audit(step, before, len(frame), int(changed), details)
    logging.getLogger(__name__).info("%s", entry.summary())
    return frame, entry


def normalize_names(frame):
    names = [column_name(c) for c in frame]
    if len(set(names)) != len(names):
        raise ValueError("Имена колонок совпали после нормализации")
    renamed = sum(left != right for left, right in zip(frame, names))
    return result("names", len(frame), frame.set_axis(names, axis=1),
                  renamed=renamed)


def decode_dates_and_text(frame):
    changed = pd.Series(False, index=frame.index)
    invalid_dates = 0
    empty_values = {}
    for original in BYTE_COLUMNS:
        col = column_name(original)
        if col not in frame:
            continue
        previous = frame[col].astype("string")
        values = (previous.str.strip()
                  .str.replace(r"""^b(['"])(.*?)\1$""", r"\2", regex=True)
                  .str.strip())
        hidden = values.str.lower().isin(["", "нет данных", "n/a", "nan", "-", "—"])
        values = values.mask(hidden)
        empty_values[col] = int(hidden.sum())
        changed |= previous.ne(values).fillna(False) | hidden
        if col == "idate":
            dates = pd.to_datetime(values.str.zfill(8), format="%m%d%Y", errors="coerce")
            valid = dates.ge("2011-01-01") & dates.lt("2013-01-01")
            invalid_dates = int((values.notna() & ~valid).sum())
            changed |= values.notna()
            frame[col] = dates.where(valid)
        elif col in {"imonth", "iday", "iyear"}:
            frame[col] = pd.to_numeric(values, errors="coerce").astype("Int16")
            changed |= values.notna()
        else:
            frame[col] = values
    for col in ("imonth", "iday", "iyear"):
        frame[col] = frame[col].where(frame["idate"].notna())
    return result("decode", len(frame), frame, changed.sum(),
                  invalid_dates=invalid_dates, hidden_empty=empty_values)


def normalize_missing(frame):
    changed = pd.Series(False, index=frame.index)
    by_column = {}
    for col, codes in MISSING_CODES.items():
        if col in frame:
            mask = frame[col].isin(codes)
            frame[col] = frame[col].mask(mask)
            changed |= mask
            by_column[col] = int(mask.sum())
    for col in ("physhlth", "menthlth", "poorhlth"):
        mask = frame[col].eq(88)
        frame[col] = frame[col].mask(mask, 0)
        changed |= mask
        by_column[f"{col}_zero"] = int(mask.sum())
    overall = frame.isna().mean()
    by_sex = frame.groupby("sex", observed=True)["bmi5"].apply(
        lambda values: float(values.isna().mean())
    )
    return result("missing", len(frame), frame, changed.sum(), converted=by_column,
                  top_missing=overall.nlargest(10).to_dict(),
                  bmi_missing_by_sex={str(k): v for k, v in by_sex.items()})


def drop_duplicates(frame):
    before = len(frame)
    valid = frame[KEY].notna().all(axis=1)
    # A full duplicate with a present key is among the repeated-key candidates.
    candidates = ~valid | frame.duplicated(KEY, keep=False)
    duplicate = frame.loc[candidates].duplicated()
    full = int(duplicate.sum())
    frame = frame.drop(index=duplicate.index[duplicate])
    valid = frame[KEY].notna().all(axis=1)
    repeated = valid & frame.duplicated(KEY, keep=False)
    tied = frame.loc[repeated].sort_values("idate", kind="stable", na_position="first")
    drop = tied.index[tied.duplicated(KEY, keep="last")]
    frame = frame.drop(index=drop).reset_index(drop=True)
    return result("duplicates", before, frame, full_duplicates=full,
                  key_duplicates=len(drop))


def validate_domains(frame):
    changed = pd.Series(False, index=frame.index)
    invalid = {}
    for col, (low, high) in RANGES.items():
        mask = frame[col].notna() & ~frame[col].between(low, high)
        frame[col] = frame[col].mask(mask)
        changed |= mask
        invalid[col] = int(mask.sum())
    for col in ("bmi5", "htm4", "wtkg3", "llcpwt"):
        mask = frame[col].notna() & frame[col].le(0)
        frame[col] = frame[col].mask(mask)
        changed |= mask
        invalid[col] = int(mask.sum())
    bmi = frame["bmi5"].div(100)
    mass = frame["wtkg3"].div(100)
    height = frame["htm4"].div(100)
    out = frame.assign(bmi5=bmi, wtkg3=mass, htm4=height)
    changed |= bmi.notna() | mass.notna() | height.notna()
    required = (out["state"].isin(STATE_NAMES) & out["seqno"].notna()
                & out["seqno"].gt(0) & out["seqno"].mod(1).eq(0))
    return result("domains", len(frame), out.loc[required].reset_index(drop=True),
                  changed.sum(), invalid=invalid,
                  normalized_units={"bmi5": "кг/м²", "wtkg3": "кг", "htm4": "м"})


def apply_schema(frame, schema):
    result_columns = {}
    for name in frame:
        col = frame[name]
        kind = schema[name]
        if kind == "category":
            codes = col.astype("Int64").astype("string") if (
                pd.api.types.is_numeric_dtype(col)
            ) else col.astype("string")
            result_columns[name] = codes.astype("category")
        else:
            result_columns[name] = col.astype(kind)
    return pd.DataFrame(result_columns, index=frame.index)


def set_types(frame, schema):
    schema = {**schema, "bmi5": "float64", "wtkg3": "float64", "htm4": "float64"}
    out = apply_schema(frame, schema)
    changed = sum(frame[c].dtype != out[c].dtype for c in frame)
    return result("types", len(frame), out, columns_retyped=changed)


def inspect_outliers(frame):
    bmi = frame["bmi5"]
    q1, q3 = bmi.quantile([0.25, 0.75])
    iqr = q3 - q1
    iqr_low, iqr_high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    z = ((bmi - bmi.mean()) / bmi.std(ddof=0)).abs()
    outside_iqr = bmi.notna() & ~bmi.between(iqr_low, iqr_high)
    outside_z = z.gt(3)
    return result("outliers", len(frame), frame,
                  iqr_bounds=[float(iqr_low), float(iqr_high)],
                  iqr=int(outside_iqr.sum()), z3=int(outside_z.sum()),
                  overlap=int((outside_iqr & outside_z).sum()),
                  retained=int((outside_iqr | outside_z).sum()))


STEPS = (normalize_names, decode_dates_and_text, normalize_missing,
         drop_duplicates, validate_domains, set_types, inspect_outliers)
