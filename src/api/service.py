"""Загрузка витрины и модели, вычисление статистики и предсказания."""

import json
import logging

import joblib
import pandas as pd

from src.api.config import Settings
from src.eda import GROUP, GROUP_NAMES, NO_ANSWER, TARGET
from src.features import MISSING, STATE, encode_records

LOGGER = logging.getLogger("uvicorn.error")
STAT_COLUMNS = [GROUP, TARGET]
REFERENCE_COLUMNS = [STATE, "state_count", "state_age_median"]
GROUP_LABELS = GROUP_NAMES | {MISSING: NO_ANSWER}
GROUP_CODES = {label.casefold(): code for code, label in GROUP_LABELS.items()}


def load_file(path, reader, default):
    try:
        return reader(path)
    except FileNotFoundError:
        LOGGER.warning("Файл не найден: %s", path)
        return default


def load_importance(path):
    return json.loads(path.read_text(encoding="utf-8"))


class SurveyService:
    def __init__(self, settings: Settings):
        self.features = load_file(
            settings.features,
            lambda path: pd.read_parquet(
                path, columns=STAT_COLUMNS + REFERENCE_COLUMNS
            ),
            pd.DataFrame(columns=STAT_COLUMNS + REFERENCE_COLUMNS),
        )
        self.reference = (
            self.features[REFERENCE_COLUMNS]
            .drop_duplicates(subset=STATE)
            .assign(state=lambda table: table[STATE].astype("string").fillna(MISSING))
            .set_index(STATE)
        )
        self.model = load_file(settings.model, joblib.load, None)
        self.version = settings.model_version if self.model is not None else None
        self.importance = load_file(settings.importance, load_importance, [])

    def health(self):
        return {
            "status": "ok"
            if self.model is not None and len(self.features)
            else "degraded",
            "model_loaded": self.model is not None,
            "rows": len(self.features),
            "model_version": self.version,
        }

    def group_stats(self, name):
        key = name.strip().casefold()
        code = GROUP_CODES.get(key, key)
        if code not in GROUP_LABELS:
            return None
        values = self.features.loc[self.features[GROUP].eq(code), TARGET]
        if values.empty:
            return None
        count = int(values.count())
        return {
            "group": GROUP_LABELS[code],
            "count": len(values),
            "median": float(values.median()) if count else None,
            "mean": float(values.mean()) if count else None,
            "missing_share": float(values.isna().mean()),
        }

    def top_features(self, limit):
        return self.importance[:limit]

    def predict(self, item):
        encoded = encode_records(pd.DataFrame([item.model_dump()]), self.reference)
        model_input = encoded.loc[:, self.model.feature_names_in_]
        scores = self.model.predict_proba(model_input)[0]
        codes = self.model.classes_
        code = str(codes[scores.argmax()])
        probabilities = [
            {
                "code": str(key),
                "label": GROUP_NAMES[str(key)],
                "probability": float(score),
            }
            for key, score in zip(codes, scores, strict=True)
        ]
        return {
            "code": code,
            "prediction": GROUP_NAMES[code],
            "probabilities": probabilities,
            "model_version": self.version,
        }
