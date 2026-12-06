"""Регрессия ИМТ и классификация самооценки здоровья."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    r2_score,
    root_mean_squared_error,
)
from sklearn.model_selection import (
    KFold,
    StratifiedKFold,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from threadpoolctl import threadpool_limits

from src.eda import GROUP, GROUP_NAMES, TARGET
from src.features import FEATURES, METADATA, MISSING, REFERENCE, definitions
from src.stats import SEED, save_figure

MODELS = Path("models")
SAMPLE = 24_000
TEST_SIZE = 0.20
REGRESSION = "Регрессия"
CLASSIFICATION = "Классификация"
LEAKAGE = {
    "bmi5": "Цель регрессии. Исключаю и из классификации, чтобы использовать единый набор признаков.",
    "genhlth, rfhlth": "Самооценка здоровья и её двоичная перекодировка.",
    "bmi5cat, rfbmi5": "Категории, рассчитанные по ИМТ.",
    "weight2, height3, wtkg3, htin4, htm4": "Вес и рост в разных единицах, из которых вычисляется ИМТ.",
}
DEPTHS = [1, 2, 4, 8, 16, None]


def preprocess(frame):
    numeric = list(frame.select_dtypes(include="number").columns)
    categorical = list(frame.columns.difference(numeric, sort=False))
    numbers = Pipeline(
        [("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())]
    )
    categories = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    return ColumnTransformer(
        [("numeric", numbers, numeric), ("category", categories, categorical)]
    )


def candidates(classification):
    if classification:
        return {
            "Baseline": DummyClassifier(strategy="most_frequent"),
            "LogisticRegression": LogisticRegression(
                max_iter=400, class_weight="balanced", C=0.5
            ),
            "HistGradientBoosting": HistGradientBoostingClassifier(
                random_state=SEED,
                max_iter=100,
                max_leaf_nodes=15,
                class_weight="balanced",
            ),
        }
    return {
        "Baseline": DummyRegressor(strategy="median"),
        "Ridge": Ridge(alpha=10),
        "HistGradientBoosting": HistGradientBoostingRegressor(
            random_state=SEED,
            max_iter=130,
            max_leaf_nodes=15,
            loss="absolute_error",
        ),
    }


def experiment_split(vitrine, classification):
    target = GROUP if classification else TARGET
    values = vitrine[target]
    valid = values.ne(MISSING) if classification else values.notna()
    sample = vitrine.loc[valid & ~vitrine[REFERENCE]].sample(
        n=SAMPLE, random_state=SEED
    )
    X = sample.drop(columns=METADATA)
    y = sample[target].astype("string") if classification else sample[target]
    return train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=SEED,
        stratify=y if classification else None,
    )


def run_experiment(vitrine, classification):
    X_train, X_test, y_train, y_test = experiment_split(vitrine, classification)
    splitter = StratifiedKFold if classification else KFold
    cv = splitter(n_splits=5, shuffle=True, random_state=SEED)
    scoring = "f1_macro" if classification else "neg_mean_absolute_error"
    summaries, pipelines, means = [], {}, {}
    for name, estimator in candidates(classification).items():
        model = Pipeline([("prepare", preprocess(X_train)), ("model", estimator)])
        scores = cross_val_score(
            model, X_train, y_train, cv=cv, scoring=scoring, error_score="raise"
        )
        model.fit(X_train, y_train)
        prediction = model.predict(X_test)
        pipelines[name] = model
        means[name] = scores.mean()
        common = {
            "Модель": name,
            "CV": scores.mean() if classification else -scores.mean(),
            "SD": scores.std(),
            "Анкет в тесте": len(y_test),
        }
        if classification:
            metrics = {
                "F1 macro": f1_score(y_test, prediction, average="macro"),
                "Accuracy": accuracy_score(y_test, prediction),
            }
        else:
            metrics = {
                "MAE": mean_absolute_error(y_test, prediction),
                "RMSE": root_mean_squared_error(y_test, prediction),
                "R²": r2_score(y_test, prediction),
            }
        summaries.append(common | metrics)
    name = max(means, key=means.get)
    best = pipelines[name]
    importance = permutation_importance(
        best, X_test, y_test, n_repeats=5, random_state=SEED, scoring=scoring
    )
    ranking = (
        pd.DataFrame(
            {
                "feature": X_test.columns,
                "importance": importance.importances_mean,
                "sd": importance.importances_std,
            }
        )
        .sort_values("importance", ascending=False, kind="stable")
        .head(10)
    )
    return {
        "best": name,
        "model": best,
        "table": pd.DataFrame(summaries).set_index("Модель"),
        "ranking": ranking,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
    }


def train(vitrine):
    with threadpool_limits(limits=2):
        return run_experiment(vitrine, False), run_experiment(vitrine, True)


def compare_tree_depths(result):
    train, test = result["X_train"], result["X_test"]
    y_train, y_test = result["y_train"], result["y_test"]
    preparation = preprocess(train)
    matrix_train = preparation.fit_transform(train)
    matrix_test = preparation.transform(test)
    rows = []
    for depth in DEPTHS:
        model = DecisionTreeRegressor(max_depth=depth, random_state=SEED).fit(
            matrix_train, y_train
        )
        rows.append(
            (
                str(depth) if depth else "Без ограничения",
                mean_absolute_error(y_train, model.predict(matrix_train)),
                mean_absolute_error(y_test, model.predict(matrix_test)),
            )
        )
    errors = pd.DataFrame(rows, columns=["Глубина", "Обучение", "Тест"])
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
    for value, color in [("Обучение", "#356b91"), ("Тест", "#cb6930")]:
        ax.plot(errors["Глубина"], errors[value], marker="o", label=value, color=color)
    ax.set(xlabel="Максимальная глубина", ylabel="MAE, кг/м²")
    ax.legend()
    candidate = errors.iloc[errors["Тест"].argmin()]
    end = errors.iloc[-1]
    obs = (
        f"Минимальная тестовая MAE у демонстрационного дерева — {candidate['Тест']:.3f} "
        f"на глубине «{candidate['Глубина']}». Для дерева без ограничения MAE на обучении "
        f"{end['Обучение']:.3f}, на тесте {end['Тест']:.3f} кг/м²."
    )
    return errors, save_figure(
        fig, "12_overfit", "Зависимость ошибки дерева от глубины", obs
    )


def model_summary(regression, classification):
    rows = []
    for task, result, metric in [
        (REGRESSION, regression, "MAE"),
        (CLASSIFICATION, classification, "F1 macro"),
    ]:
        for model, row in result["table"].iterrows():
            rows.append(
                (
                    task,
                    model,
                    f"{row['CV']:.3f} ± {row['SD']:.3f}",
                    f"{row[metric]:.3f}",
                )
            )
    return pd.DataFrame(rows, columns=["Задача", "Модель", "Кросс-валидация", "Тест"])


def importance_picture(regression, classification):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.1), layout="constrained")
    for ax, result, color, label in [
        (axes[0], regression, "#356b91", "Рост MAE, кг/м²"),
        (axes[1], classification, "#cb6930", "Снижение F1 macro"),
    ]:
        ranked = result["ranking"].iloc[::-1]
        ax.barh(
            ranked["feature"],
            ranked["importance"],
            xerr=ranked["sd"],
            color=color,
            error_kw={"elinewidth": 1},
        )
        ax.axvline(0, color="0.35", lw=0.8)
        ax.set(xlabel=label)
    first, second = [r["ranking"].iloc[0] for r in (regression, classification)]
    observation = (
        f"Перестановка {first['feature']} увеличивала MAE регрессии на "
        f"{first['importance']:.3f} кг/м², перестановка {second['feature']} "
        f"снижала F1 macro классификации на {second['importance']:.3f}."
    )
    return save_figure(
        fig, "13_importance", "Перестановочная важность признаков", observation
    )


def compare_with_hypotheses(feature):
    if feature == "educa":
        return "Образование сравнивалось во второй гипотезе."
    if feature == "exerany2":
        return "Активность сравнивалась по долям в третьей гипотезе."
    if feature in ("physhlth", "menthlth", "poorhlth"):
        return "Самочувствие связано по смыслу с самооценкой из первой гипотезы."
    source, _ = definitions()[feature]
    return f"Источник витрины — «{source}». Отдельной гипотезы для признака не было."


def conclusions(regression, classification):
    regression_table = regression["table"]
    classification_table = classification["table"]
    mae = regression_table.loc[regression["best"], "MAE"]
    base_mae = regression_table.loc["Baseline", "MAE"]
    f1 = classification_table.loc[classification["best"], "F1 macro"]
    base_f1 = classification_table.loc["Baseline", "F1 macro"]
    return (
        f"По кросс-валидации выбрал {regression['best']} для регрессии и "
        f"{classification['best']} для классификации. На тесте MAE регрессии "
        f"{mae:.3f} против {base_mae:.3f} у baseline (снижение на {base_mae - mae:.3f} кг/м², "
        f"{1 - mae / base_mae:.1%}). F1 macro классификации {f1:.3f} против "
        f"{base_f1:.3f} (разница {f1 - base_f1:+.3f}). Для предсказания ИМТ в ЛР4 "
        f"сохранил Pipeline с {regression['best']}."
    )


def analyze():
    regression, classification = train(pd.read_parquet(FEATURES))
    table11, tree_picture = compare_tree_depths(regression)
    ranking = regression["ranking"].head(5)
    table12 = pd.DataFrame(
        [
            (
                i,
                row.feature,
                f"{row.importance:.4f}",
                compare_with_hypotheses(row.feature),
            )
            for i, row in enumerate(ranking.itertuples(index=False), 1)
        ],
        columns=["Ранг", "Признак", "Важность", "Гипотезы и витрина"],
    )
    y_test = classification["y_test"]
    prediction = classification["model"].predict(classification["X_test"])
    labels = list(GROUP_NAMES)
    confusion = pd.DataFrame(
        confusion_matrix(y_test, prediction, labels=labels),
        index=GROUP_NAMES.values(),
        columns=GROUP_NAMES.values(),
    )
    return {
        "tables": {
            10: model_summary(regression, classification),
            11: table11.round(3),
            12: table12,
        },
        "extras": {
            "Метрики регрессии": regression["table"],
            "Метрики классификации": classification["table"],
            "Матрица ошибок (строки — факт)": confusion,
            "Важность для регрессии": regression["ranking"],
            "Важность для классификации": classification["ranking"],
        },
        "notes": [
            (
                "По каждой задаче случайно выбрал 24 000 анкет с известной целью. "
                "Разбил на обучение (19 200) и тест (4 800), для классификации с сохранением долей классов. "
                "Модели предсказывают значения для новых анкет того же обследования. "
                "Пользуюсь пятикратной кросс-валидацией на обучающей части. "
                "Медианы, масштабирование и one-hot обучаются внутри Pipeline."
            ),
            conclusions(regression, classification),
        ],
        "figures": [tree_picture, importance_picture(regression, classification)],
    }


def save_models(regression, classification, output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as directory:
        temporary = Path(directory)
        joblib.dump(regression["model"], temporary / "regressor.joblib", compress=3)
        joblib.dump(
            classification["model"], temporary / "classifier.joblib", compress=3
        )
        ranking = regression["ranking"][["feature", "importance"]].to_dict("records")
        (temporary / "importance.json").write_text(
            json.dumps(ranking, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        for file in temporary.iterdir():
            file.replace(output / file.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=FEATURES)
    parser.add_argument("--output", type=Path, default=MODELS)
    args = parser.parse_args()
    regression, classification = train(pd.read_parquet(args.input))
    save_models(regression, classification, args.output)
    print(conclusions(regression, classification))


if __name__ == "__main__":
    main()
