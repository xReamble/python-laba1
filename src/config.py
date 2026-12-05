"""Пути, правила BRFSS 2011 и компактная схема хранения."""
from pathlib import Path
import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/2011.csv"
INTERIM = ROOT / "data/interim"
PROCESSED = ROOT / "data/processed"
LOGS = ROOT / "logs"
SAMPLE_ROWS = 200_000
KEY = ["state", "seqno"]
GROUP = "genhlth"
VALUE = "bmi5"
CDC = "https://www.cdc.gov/brfss/annual_data/2011/annual_2011.htm"
CODEBOOK = "https://www.cdc.gov/brfss/annual_data/2011/pdf/CODEBOOK11_LLCP.pdf"
BYTE_COLUMNS = ("IDATE", "IMONTH", "IDAY", "IYEAR", "INTVID", "MRACE",
                "RCSBIRTH", "RCSRACE", "RCVFVCH4", "MRACEORG")
DIMENSIONS = {
    "states": ("state", "state_code"),
    "sex_codes": ("sex", "sex_code"),
    "health_codes": ("genhlth", "health_code"),
}
SEX_LABELS = {1: "Мужской", 2: "Женский"}
HEALTH_LABELS = {1: "Отличное", 2: "Очень хорошее", 3: "Хорошее",
                 4: "Удовлетворительное", 5: "Плохое"}
STATE_NAMES = dict(zip(
    (1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22,
     23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39,
     40, 41, 42, 44, 45, 46, 47, 48, 49, 50, 51, 53, 54, 55, 56, 66, 72, 78),
    ("Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
     "Connecticut", "Delaware", "District of Columbia", "Florida", "Georgia",
     "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky",
     "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
     "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
     "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota",
     "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
     "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia",
     "Washington", "West Virginia", "Wisconsin", "Wyoming", "Guam",
     "Puerto Rico", "U.S. Virgin Islands"),
    strict=True,
))
RANGES = {"age": (18, 99), "genhlth": (1, 5), "sex": (1, 2),
          "physhlth": (0, 30), "menthlth": (0, 30), "poorhlth": (0, 30)}
MISSING_CODES = {
    "genhlth": (7, 9), "physhlth": (77, 99), "menthlth": (77, 99),
    "poorhlth": (77, 99), "weight2": (7777, 9999), "height3": (7777, 9999),
    "sleptime": (77, 99),
}
MEASUREMENTS = {"age", "bmi5", "weight2", "height3", "htm4", "wtkg3",
                "physhlth", "menthlth", "poorhlth", "sleptime",
                "imonth", "iday", "iyear"}
ID_FIELDS = {"seqno", "psu", "intvid", "ctycode1", "ststr", "geostr", "denstr2",
             "ctelenum", "ctelnum1", "mscode"}
CODE_FIELDS = {"state", "genhlth", "sex", "fmonth", "educa", "smoke100", "exerany2"}
CATEGORY_LIMIT = 40


def column_name(name):
    if name.upper() in {'_CHOLCHK', '_MRACE'}:
        return 'calc_' + name[1:].lower()
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def schema_for(frame):
    """Фиксированные типы ключевых полей, затем проверка точности для остальных."""
    schema = {}
    for original, col in frame.items():
        name = column_name(original)
        if name == "idate":
            kind = "datetime64[ns]"
        elif name == "seqno":
            kind = "Int64"
        elif name in {"imonth", "iday", "iyear"}:
            kind = "Int16"
        elif original.upper() in BYTE_COLUMNS:
            kind = "string"
        elif name in CODE_FIELDS:
            kind = "category"
        elif not pd.api.types.is_numeric_dtype(col):
            kind = "string"
        else:
            values = col.dropna()
            integral = not values.empty and values.mod(1).eq(0).all()
            if not integral:
                kind = "float64"
            elif (name not in MEASUREMENTS | ID_FIELDS
                  and values.nunique() <= CATEGORY_LIMIT
                  and values.between(-32768, 32767).all()):
                kind = "category"
            elif values.between(-32768, 32767).all() and name not in ID_FIELDS:
                kind = "Int16"
            elif values.between(-2147483648, 2147483647).all():
                kind = "Int32"
            else:
                kind = "Int64"
        schema[name] = kind
    return schema
