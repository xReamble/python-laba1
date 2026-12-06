"""Сегментация анкет KMeans и DBSCAN."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from src.eda import GROUP, GROUP_NAMES, TARGET
from src.features import FEATURES, REFERENCE
from src.stats import SEED, save_figure

SAMPLE = 20_000
SILHOUETTE_SAMPLE = 2500
DB_MIN_SAMPLES = 15
NAMES = {
    "age": ("Возраст", "Старше", "Моложе"),
    "physhlth": (
        "Дни плохого физ. здоровья",
        "Больше физических жалоб",
        "Меньше физических жалоб",
    ),
    "menthlth": (
        "Дни плохого псих. здоровья",
        "Больше психологических жалоб",
        "Меньше психологических жалоб",
    ),
    "education": ("Уровень образования", "Выше образование", "Ниже образование"),
    "active": ("Доля активных", "Больше активных", "Меньше активных"),
    "arthritis": (
        "Доля сообщивших об артрите",
        "Чаще сообщали об артрите",
        "Реже сообщали об артрите",
    ),
}


def cluster_input(frame):
    return pd.DataFrame(
        {
            "age": frame["age"]
            if "age" in frame
            else frame["age_from_state_median"] + frame["state_age_median"],
            "physhlth": frame["physhlth"],
            "menthlth": frame["menthlth"],
            "education": pd.to_numeric(
                frame["educa"].astype("string"), errors="coerce"
            ).astype(float),
            "active": frame["exerany2"].astype("string").map({"1": 1.0, "2": 0.0}),
            "arthritis": frame["havarth3"].astype("string").map({"1": 1.0, "2": 0.0}),
        }
    )


def kmeans_grid(matrix):
    rows, labels = [], {}
    for k in range(2, 11):
        model = KMeans(n_clusters=k, n_init=6, random_state=SEED)
        labels[k] = model.fit_predict(matrix)
        score = silhouette_score(
            matrix, labels[k], sample_size=SILHOUETTE_SAMPLE, random_state=SEED
        )
        rows.append((k, model.inertia_, score))
    scores = pd.DataFrame(rows, columns=["k", "Инерция", "Силуэт"]).set_index("k")
    start, end = scores["Инерция"].iloc[[0, -1]]
    linear = np.linspace(start, end, len(scores))
    elbow = (linear - scores["Инерция"]).idxmax()
    candidates = scores.loc[max(2, elbow - 1) : min(10, elbow + 1)]
    chosen = int(candidates["Силуэт"].idxmax())
    return scores, labels[chosen], chosen, int(elbow)


def density_clusters(matrix):
    distances = (
        NearestNeighbors(n_neighbors=DB_MIN_SAMPLES)
        .fit(matrix)
        .kneighbors(matrix)[0][:, -1]
    )
    eps_values = np.unique(np.quantile(distances, [0.80, 0.85, 0.90, 0.94, 0.97, 0.99]))
    trials = []
    for eps in eps_values:
        labels = DBSCAN(eps=float(eps), min_samples=DB_MIN_SAMPLES).fit_predict(matrix)
        keep = labels != -1
        groups = len(np.unique(labels[keep]))
        noise = 1 - keep.mean()
        trials.append((eps, groups, noise, labels))
        if noise <= 0.2 and groups >= 2:
            break
    eligible = [row for row in trials if row[2] <= 0.2 and row[1] >= 2]
    selected = eligible[0] if eligible else min(trials, key=lambda row: row[2])
    eps, groups, noise, labels = selected
    keep = labels != -1
    score = np.nan
    if groups >= 2:
        score = silhouette_score(
            matrix[keep], labels[keep], sample_size=SILHOUETTE_SAMPLE, random_state=SEED
        )
    summary = pd.DataFrame(
        [(e, n, s) for e, n, s, _ in trials],
        columns=["eps", "Кластеры без шума", "Доля шума"],
    )
    return eps, groups, noise, score, summary


def interpretation(raw, predictors, matrix, labels, chosen):
    normalized = pd.DataFrame(matrix, columns=predictors.columns, index=raw.index)
    cluster_means = normalized.groupby(labels).mean()
    global_means = predictors.mean()
    rows = []
    for group_id, differences in cluster_means.iterrows():
        mask = labels == group_id
        main = differences.abs().nlargest(2).index
        lead, second = main
        lead_info, second_info = NAMES[lead], NAMES[second]
        name = f"{lead_info[1 if differences[lead] > 0 else 2]}, {second_info[1 if differences[second] > 0 else 2].lower()}"
        description = []
        for field in main:
            actual = predictors.loc[mask, field].mean()
            average = global_means[field]
            direction = "выше среднего" if differences[field] > 0 else "ниже среднего"
            if field in {"active", "arthritis"}:
                comparison = f"{actual:.1%} против {average:.1%}"
            else:
                comparison = f"{actual:.1f} против {average:.1f}"
            description.append(f"{NAMES[field][0]} — {direction} ({comparison})")
        median = raw.loc[mask, TARGET].median()
        rows.append(
            (
                group_id,
                name,
                f"{100 * mask.mean():.1f}",
                ". ".join(description),
                f"{median:.2f}",
            )
        )
    profiles = pd.DataFrame(
        rows,
        columns=[
            "Кластер",
            "Название",
            "Размер, %",
            "Отличительные признаки",
            "Медиана ИМТ",
        ],
    )
    mapped = raw[GROUP].astype("string").map(GROUP_NAMES).fillna("Нет ответа")
    cross = pd.crosstab(pd.Series(labels, index=raw.index, name="Кластер"), mapped)
    cross = cross.reindex(columns=[*GROUP_NAMES.values(), "Нет ответа"], fill_value=0)
    explained = PCA(n_components=2)
    projected = explained.fit_transform(matrix)
    shares = explained.explained_variance_ratio_
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    rng = np.random.default_rng(SEED)
    sample = rng.choice(len(raw), size=3500, replace=False)
    for group_id in range(chosen):
        indices = sample[labels[sample] == group_id]
        ax.scatter(*projected[indices].T, s=9, alpha=0.36, label=f"Кластер {group_id}")
    ax.legend(ncols=2, fontsize=9)
    ax.set(xlabel=f"PC1 ({shares[0]:.1%})", ylabel=f"PC2 ({shares[1]:.1%})")
    dominant = cross.drop(columns="Нет ответа").idxmax(axis=1)
    note = (
        f"Две компоненты объясняют {sum(shares):.1%} дисперсии. "
        f"В {dominant.nunique()} различных категориях самооценки оказались "
        f"наиболее частые ответы для {chosen} кластеров. "
        "Состав по самооценке смешанный во всех кластерах."
    )
    return (
        profiles,
        cross,
        save_figure(fig, "11_pca", "Кластеры KMeans в проекции PCA", note),
    )


def analyze():
    all_rows = pd.read_parquet(FEATURES)
    raw = all_rows.loc[~all_rows[REFERENCE]].sample(n=SAMPLE, random_state=SEED)
    predictors = cluster_input(raw)
    matrix = StandardScaler().fit_transform(
        SimpleImputer(strategy="median").fit_transform(predictors)
    )
    with threadpool_limits(limits=2):
        scores, labels, chosen, elbow = kmeans_grid(matrix)
        eps, groups, noise, score, trials = density_clusters(matrix)
        profiles, cross, pca = interpretation(raw, predictors, matrix, labels, chosen)

    table8 = pd.DataFrame(
        [
            (f"KMeans, k = {k}", k, f"{r['Инерция']:.0f}", f"{r['Силуэт']:.3f}", "—")
            for k, r in scores.loc[:8].iterrows()
        ],
        columns=["Метод", "Кластеров", "Инерция", "Силуэт", "Доля шума"],
    )
    table8.loc[len(table8)] = [
        f"DBSCAN, eps={eps:.3f}",
        groups,
        "—",
        f"{score:.3f}" if np.isfinite(score) else "—",
        f"{noise:.1%}",
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), layout="constrained")
    for ax, metric in zip(axes, ["Инерция", "Силуэт"]):
        ax.plot(scores.index, scores[metric], color="#356b91", marker="o")
        ax.axvline(chosen, color="#cb6930", ls="--", label=f"Выбор k={chosen}")
        ax.set(xlabel="Число кластеров k", ylabel=metric, xticks=list(scores.index))
        ax.legend()
    picture = save_figure(
        fig,
        "10_elbow",
        "Инерция и силуэт для KMeans",
        f"Локоть по расстоянию до хорды соответствует k={elbow}. "
        f"В диапазоне k={max(2, elbow - 1)}–{min(10, elbow + 1)} "
        f"наибольший силуэт при k={chosen} ({scores.loc[chosen, 'Силуэт']:.3f}).",
    )
    return {
        "tables": {8: table8, 9: profiles},
        "extras": {
            "Кластеры и самооценка здоровья": cross,
            "Все k": scores,
            "Подбор DBSCAN": trials,
        },
        "notes": [
            (
                "Для сегментации взял 20 000 случайных анкет, random_state=42. "
                "Использовал возраст, две шкалы дней плохого здоровья, порядковый код образования, "
                "активность и ответ об артрите. Пропуски заполнил медианами, признаки стандартизировал."
            ),
            (
                f"У DBSCAN {groups} кластеров при доле шума {noise:.1%}. "
                f"Паспорта составлены для k={chosen} по KMeans."
            ),
        ],
        "figures": [picture, pca],
    }
