"""Обучить классификатор по полям формы и проверить его на тесте ЛР3."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from src.features import FEATURES
from src.models import MODELS, candidates, experiment_split, preprocess
from src.stats import SEED

INPUT_FEATURES = [
    "age",
    "sex",
    "educa",
    "exerany2",
    "physhlth",
    "menthlth",
    "poorhlth",
    "state_count",
    "state_age_median",
]


def train(vitrine, full_model, output):
    x_train, x_test, y_train, y_test = experiment_split(vitrine, classification=True)
    inputs_train = x_train[INPUT_FEATURES]
    inputs_test = x_test[INPUT_FEATURES]
    estimators = candidates(classification=True)
    baseline = estimators["Baseline"]
    model = Pipeline(
        [
            ("prepare", preprocess(inputs_train)),
            ("model", estimators["LogisticRegression"]),
        ]
    )
    with threadpool_limits(limits=1):
        baseline.fit(inputs_train, y_train)
        model.fit(inputs_train, y_train)
        metrics = {
            "baseline_f1_macro": f1_score(
                y_test, baseline.predict(inputs_test), average="macro"
            ),
            "full_f1_macro": f1_score(
                y_test, full_model.predict(x_test), average="macro"
            ),
            "desktop_f1_macro": f1_score(
                y_test, model.predict(inputs_test), average="macro"
            ),
            "test_rows": len(y_test),
        }
        analysis = permutation_importance(
            model,
            inputs_test,
            y_test,
            scoring="f1_macro",
            n_repeats=5,
            random_state=SEED,
        )
    ranking = [
        {"feature": field, "importance": float(score)}
        for field, score in zip(INPUT_FEATURES, analysis.importances_mean, strict=True)
    ]
    ranking.sort(key=lambda result: result["importance"], reverse=True)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as directory:
        staging = Path(directory)
        joblib.dump(model, staging / "desktop_classifier.joblib", compress=3)
        for name, value in [
            ("desktop_importance.json", ranking),
            ("desktop_metrics.json", metrics),
        ]:
            (staging / name).write_text(
                json.dumps(value, indent=2) + "\n", encoding="utf-8"
            )
        for path in staging.iterdir():
            path.replace(output / path.name)
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=FEATURES)
    parser.add_argument("--full-model", type=Path, default=MODELS / "classifier.joblib")
    parser.add_argument("--output", type=Path, default=MODELS)
    args = parser.parse_args()
    metrics = train(
        pd.read_parquet(args.input), joblib.load(args.full_model), args.output
    )
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
