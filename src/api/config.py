"""Пути к файлам сервиса."""

from dataclasses import dataclass
from os import getenv
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    features: Path
    model: Path
    importance: Path
    model_version: str

    @classmethod
    def from_env(cls):
        return cls(
            features=Path(
                getenv("API_FEATURES_PATH", "data/processed/features.parquet")
            ),
            model=Path(getenv("API_MODEL_PATH", "models/desktop_classifier.joblib")),
            importance=Path(
                getenv("API_IMPORTANCE_PATH", "models/desktop_importance.json")
            ),
            model_version=getenv("API_MODEL_VERSION", "brfss-logreg-8-v1"),
        )
