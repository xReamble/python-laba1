"""Статистический анализ анкет BRFSS 2011."""

from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportions_ztest

from src.eda import BMI_LABEL, DATE, GROUP, TARGET

SEED = 42
N_BOOT = 2000
ALPHA = 0.05
CLEAN = Path("data/processed/clean.parquet")
PLOTS = Path("plots/lab3")
EDUCATION = {
    "1": "Ниже полной средней",
    "2": "Ниже полной средней",
    "3": "Ниже полной средней",
    "4": "Полная средняя",
    "5": "Колледж (1–3 года)",
    "6": "Колледж (4+ года)",
}
NUMERIC = {
    TARGET: "ИМТ",
    "age": "Возраст",
    "physhlth": "Дни плохого физ. здоровья",
    "menthlth": "Дни плохого псих. здоровья",
    "poorhlth": "Дни ограничений",
    "nattmpts": "Попытки контакта",
}


def bootstrap_medians(values, rng, n_boot=N_BOOT):
    """Выборка кратностей равносильна выборке с возвращением из исходных строк."""
    levels, counts = np.unique(np.asarray(values, dtype=float), return_counts=True)
    total = int(counts.sum())
    samples = np.empty(n_boot)
    positions = ((total - 1) // 2, total // 2)
    for start in range(0, n_boot, 50):
        size = min(50, n_boot - start)
        running = rng.multinomial(total, counts / total, size=size).cumsum(axis=1)
        low, high = (levels[(running > pos).argmax(axis=1)] for pos in positions)
        samples[start : start + size] = (low + high) / 2
    return samples


def interval(samples):
    return np.percentile(samples, [2.5, 97.5])


def p_label(value):
    return "< 1e-300" if value == 0 else f"{value:.3g}"


def save_figure(fig, name, caption, observation):
    PLOTS.mkdir(parents=True, exist_ok=True)
    path = PLOTS / f"{name}.png"
    fig.savefig(path, dpi=145, bbox_inches="tight")
    plt.close(fig)
    return path, caption, observation


def distribution(frame):
    values = frame[TARGET].dropna()
    logged = np.log1p(values)
    low, high = interval(bootstrap_medians(values, np.random.default_rng(SEED)))
    table = pd.DataFrame(
        [
            ("Среднее", f"{values.mean():.2f}"),
            ("Медиана", f"{values.median():.2f}"),
            ("Асимметрия в исходной шкале", f"{values.skew():.3f}"),
            ("Асимметрия после log1p", f"{logged.skew():.3f}"),
            ("95%-й бутстрап-интервал медианы", f"{low:.2f}–{high:.2f} кг/м²"),
            ("Число повторов бутстрапа", N_BOOT),
        ],
        columns=["Показатель", "Значение"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), layout="constrained")
    for ax, series, label in zip(axes, [values, logged], [BMI_LABEL, "log(1 + ИМТ)"]):
        ax.hist(series, bins=55, color="#356b91")
        ax.axvline(series.median(), color="#cb6930", label="Медиана")
        ax.set(xlabel=label, ylabel="Анкет", title=f"Асимметрия {series.skew():.2f}")
        ax.legend()
    picture = save_figure(
        fig,
        "01_distribution",
        "Распределение ИМТ в исходной и логарифмической шкалах",
        f"Среднее {values.mean():.2f} выше медианы {values.median():.2f} кг/м². "
        f"После log1p коэффициент асимметрии составил {logged.skew():.2f} "
        f"при исходном значении {values.skew():.2f}.",
    )
    return table, picture


def hypotheses(frame):
    data = frame.dropna(subset=[TARGET])
    health = data[GROUP].astype("string")
    fair = data.loc[health.eq("4"), TARGET]
    excellent = data.loc[health.eq("1"), TARGET]
    first_p = mannwhitneyu(fair, excellent, alternative="two-sided").pvalue
    rng = np.random.default_rng(SEED)
    diff = fair.median() - excellent.median()
    lower, upper = interval(
        bootstrap_medians(fair, rng) - bootstrap_medians(excellent, rng)
    )

    education = data["educa"].astype("string").map(EDUCATION)
    samples = {
        name: data.loc[education.eq(name), TARGET]
        for name in dict.fromkeys(EDUCATION.values())
    }
    second_p = kruskal(*samples.values()).pvalue
    raw_pairs = []
    if second_p < ALPHA:
        for (a, x), (b, y) in combinations(samples.items(), 2):
            raw_pairs.append((a, b, x.median() - y.median(), mannwhitneyu(x, y).pvalue))
    pairs = pd.DataFrame(
        raw_pairs, columns=["Группа A", "Группа B", "Медиана A − B", "p"]
    )
    if not pairs.empty:
        pairs["Значимо"], pairs["p Холма"], _, _ = multipletests(
            pairs["p"], method="holm"
        )
    significant = int(pairs.get("Значимо", pd.Series(dtype=bool)).sum())
    medians = pd.Series({name: values.median() for name, values in samples.items()})
    spread = medians.max() - medians.min()

    active = frame["exerany2"].astype("string")
    valid = active.isin(["1", "2"]) & frame[DATE].dt.year.eq(2011)
    first_half = valid & frame[DATE].lt("2011-07-01")
    second_half = valid & frame[DATE].ge("2011-07-01")
    totals = np.array([first_half.sum(), second_half.sum()])
    successes = np.array(
        [(flag & active.eq("1")).sum() for flag in (first_half, second_half)]
    )
    shares = successes / totals
    _, third_p = proportions_ztest(successes, totals)
    share_diff = 100 * (shares[1] - shares[0])
    table = pd.DataFrame(
        [
            (
                1,
                "ИМТ и самооценка здоровья",
                "Манна–Уитни",
                p_label(first_p),
                f"{diff:+.2f} кг/м² (95% ДИ {lower:+.2f}…{upper:+.2f})",
                (
                    f"{'H₀ отклонена' if first_p < ALPHA else 'H₀ сохраняется'}. Порог 2: "
                    f"{'достигнут' if abs(diff) >= 2 else 'не достигнут'}."
                ),
            ),
            (
                2,
                "ИМТ и образование",
                "Краскела–Уоллиса",
                p_label(second_p),
                f"Размах медиан {spread:.2f} кг/м²",
                (
                    f"Значимых пар после Холма: {significant} из {len(pairs)}. Порог 1: "
                    f"{'достигнут' if spread >= 1 else 'не достигнут'}."
                ),
            ),
            (
                3,
                "Активность по полугодиям",
                "z-тест долей",
                p_label(third_p),
                f"{share_diff:+.2f} п.п.",
                (
                    f"{'H₀ отклонена' if third_p < ALPHA else 'H₀ сохраняется'}. Порог 2: "
                    f"{'достигнут' if abs(share_diff) >= 2 else 'не достигнут'}."
                ),
            ),
        ],
        columns=["№", "Гипотеза", "Тест", "p-значение", "Размер эффекта", "Вывод"],
    )
    details = (
        f"В первой гипотезе сравнивались {len(fair):,} и {len(excellent):,} анкет. "
        f"Во второй медиана была выше всего в группе «{medians.idxmax()}» "
        f"({medians.max():.2f}) и ниже всего в группе «{medians.idxmin()}» ({medians.min():.2f}). "
        f"В первом и втором полугодиях доли активности составили {shares[0]:.2%} "
        f"и {shares[1]:.2%} по {totals[0]:,} и {totals[1]:,} ответам соответственно."
    ).replace(",", " ")
    return table, pairs, details, diff


def correlations(frame):
    numeric_data = frame[list(NUMERIC)].rename(columns=NUMERIC)
    pearson = numeric_data.corr(method="pearson")
    spearman = numeric_data.corr(method="spearman")
    delta = pearson - spearman
    chosen = delta.abs().where(np.triu(np.ones(delta.shape, dtype=bool), k=1)).stack()
    a, b = chosen.idxmax()
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    limit = max(abs(delta.to_numpy()).max(), 0.01)
    image = ax.imshow(delta, cmap="RdBu_r", vmin=-limit, vmax=limit)
    ax.set_xticks(range(len(delta)), delta.columns, rotation=40, ha="right")
    ax.set_yticks(range(len(delta)), delta.index)
    for i, row in enumerate(delta.to_numpy()):
        for j, value in enumerate(row):
            ax.text(
                j,
                i,
                f"{value:.2f}",
                ha="center",
                va="center",
                color="white" if abs(value) > limit * 0.66 else "black",
            )
    fig.colorbar(image, ax=ax, label="Пирсон − Спирмен")
    picture = save_figure(
        fig,
        "02_correlations",
        "Разность корреляций Пирсона и Спирмена",
        f"Самое большое расхождение у пары «{a}» и «{b}». "
        f"Коэффициент Пирсона {pearson.loc[a, b]:.3f}, Спирмена {spearman.loc[a, b]:.3f}.",
    )
    return pearson, spearman, picture


def simpson(frame, overall):
    health = frame[GROUP].astype("string")
    data = frame.loc[health.isin(["1", "4"]), [TARGET, "age", GROUP]].copy()
    data["Возраст"] = pd.cut(
        data["age"],
        [18, 35, 50, 65, np.inf],
        right=False,
        labels=["18–34", "35–49", "50–64", "65+"],
    )
    medians = data.groupby(["Возраст", GROUP], observed=True)[TARGET].median().unstack()
    differences = (medians["4"] - medians["1"]).dropna()
    values = pd.concat([pd.Series({"Все возраста": overall}), differences])
    fig, ax = plt.subplots(figsize=(8, 3.3), layout="constrained")
    bars = ax.barh(
        values.index, values, color=["#cb6930", *["#356b91"] * len(differences)]
    )
    ax.bar_label(bars, fmt="%+.2f", padding=4)
    ax.set(xlabel="Разность медиан, кг/м²")
    ax.margins(x=0.17)
    ax.axvline(0, color="0.35", lw=1)
    ax.invert_yaxis()
    same = bool((np.sign(differences) == np.sign(overall)).all())
    return save_figure(
        fig,
        "03_simpson",
        "Разность медиан ИМТ при удовлетворительной и отличной самооценке",
        f"Общая разность {overall:+.2f} кг/м². По возрастам она лежит в диапазоне "
        f"{differences.min():+.2f}…{differences.max():+.2f} кг/м². "
        + (
            "Знак совпадает во всех группах, парадокс Симпсона не наблюдается."
            if same
            else "В отдельных группах направление меняется, полной смены знака по всем группам нет."
        ),
    )


def analyze():
    columns = list(dict.fromkeys([*NUMERIC, DATE, GROUP, "educa", "exerany2"]))
    frame = pd.read_parquet(CLEAN, columns=columns)
    table2, hist = distribution(frame)
    table3, pairs, details, difference = hypotheses(frame)
    pearson, spearman, corr = correlations(frame)
    return {
        "tables": {2: table2, 3: table3},
        "extras": {"Попарные тесты": pairs, "Пирсон": pearson, "Спирмен": spearman},
        "notes": [details],
        "figures": [hist, corr, simpson(frame, difference)],
    }
