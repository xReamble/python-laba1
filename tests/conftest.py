"""Маленькая витрина и модель для тестов без исходного CSV."""

import json

import joblib
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from src.api.train import INPUT_FEATURES
from src.eda import GROUP, TARGET
from src.features import STATE, encode_records
from src.models import candidates, preprocess


@pytest.fixture
def api_env(monkeypatch, tmp_path):
    rows = 60
    raw = pd.DataFrame(
        {
            "age": [30 + i % 45 for i in range(rows)],
            "sex": ["1", "2"] * (rows // 2),
            "educa": ["5"] * rows,
            "exerany2": ["1"] * rows,
            "physhlth": [i % 9 for i in range(rows)],
            "menthlth": [i % 7 for i in range(rows)],
            "poorhlth": [i % 4 for i in range(rows)],
            "state": ["6"] * rows,
        }
    )
    reference = pd.DataFrame(
        {"state_count": [6.0], "state_age_median": [48.0]},
        index=pd.Index(["6"], name=STATE),
    )
    inputs = encode_records(raw, reference)[INPUT_FEATURES]
    targets = pd.Series(["1", "2", "3", "4", "5"] * (rows // 5))
    vitrine = inputs.assign(
        **{STATE: raw[STATE], GROUP: targets, TARGET: [None] + [26.0] * (rows - 1)}
    )
    model = Pipeline(
        [
            ("prepare", preprocess(inputs)),
            ("model", candidates(classification=True)["LogisticRegression"]),
        ]
    )
    model.fit(inputs, targets)
    features_path = tmp_path / "features.parquet"
    model_path = tmp_path / "model.joblib"
    importance_path = tmp_path / "importance.json"
    vitrine.to_parquet(features_path, index=False)
    joblib.dump(model, model_path)
    importance = [
        {"feature": field, "importance": 1 / rank}
        for rank, field in enumerate(INPUT_FEATURES, start=1)
    ]
    importance_path.write_text(json.dumps(importance), encoding="utf-8")
    monkeypatch.setenv("API_FEATURES_PATH", str(features_path))
    monkeypatch.setenv("API_MODEL_PATH", str(model_path))
    monkeypatch.setenv("API_IMPORTANCE_PATH", str(importance_path))
    monkeypatch.setenv("API_MODEL_VERSION", "test")
    return model_path
