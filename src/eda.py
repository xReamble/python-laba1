"""Разведочный анализ набора BRFSS 2011."""

from __future__ import annotations

import logging
from pathlib import Path
from statistics import median
from time import perf_counter

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

TARGET = "bmi5"
DATE = "idate"
GROUP = "genhlth"
GROUP_LABEL = "health_group"
GROUP_NAMES = {
    "1": "Отличное",
    "2": "Очень хорошее",
    "3": "Хорошее",
    "4": "Удовлетворительное",
    "5": "Плохое",
}
NO_ANSWER = "Нет ответа"
BMI_LABEL = "ИМТ, кг/м²"
RARE_THRESHOLD = 0.01
LOGGER = logging.getLogger(__name__)


def load_data(path: Path) -> pd.DataFrame:
    """Прочитать нужные поля и добавить подписи к кодам ответов."""
    frame = pd.read_parquet(path, columns=[TARGET, DATE, GROUP])
    names = frame[GROUP].astype("string").map(GROUP_NAMES).fillna(NO_ANSWER)
    frame[GROUP_LABEL] = pd.Categorical(
        names, categories=[*GROUP_NAMES.values(), NO_ANSWER], ordered=True
    )
    return frame


def target_summary(series: pd.Series) -> pd.Series:
    """Посчитать показатели целевой переменной для таблицы 1."""
    q1, median_value, q3 = series.quantile([0.25, 0.5, 0.75])
    return pd.Series(
        {
            "Строк в наборе": len(series),
            "Наблюдений с ИМТ": series.count(),
            "Пропусков": series.isna().sum(),
            "Минимум": series.min(),
            "Первый квартиль": q1,
            "Медиана": median_value,
            "Среднее": series.mean(),
            "Третий квартиль": q3,
            "Максимум": series.max(),
        },
        dtype=object,
        name="Значение",
    )


def daily_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Сохранить полный календарь и оставить NaN для ИМТ в пустые дни."""
    dated = frame.dropna(subset=[DATE]).set_index(DATE)
    summary = dated[TARGET].resample("D").agg(["size", "median", "mean"])
    return summary.rename(columns={"size": "count"})


def group_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Посчитать агрегаты по всем группам, включая группу без ответа."""
    grouped = frame.groupby(GROUP_LABEL, observed=True)[TARGET]
    summary = grouped.agg(["size", "count", "median", "mean"])
    summary["missing_share"] = 1 - summary["count"] / summary["size"]
    return summary.drop(columns="count").rename(columns={"size": "count"})


def group_chart_data(
    frame: pd.DataFrame, per_group: pd.DataFrame
) -> tuple[pd.DataFrame, list[str]]:
    """Объединить редкие категории для столбчатой диаграммы."""
    shares = per_group["count"] / len(frame)
    rare = shares.index[shares.lt(RARE_THRESHOLD)].tolist()
    labels = frame[GROUP_LABEL].astype("string")
    plot_data = pd.DataFrame(
        {GROUP_LABEL: labels.mask(labels.isin(rare), "Прочие"), TARGET: frame[TARGET]}
    )
    order = [label for label in per_group.index if label not in rare]
    if rare:
        order.append("Прочие")
    return group_summary(plot_data).reindex(order), rare


def monthly_pivot(frame: pd.DataFrame) -> pd.DataFrame:
    """Построить сводную таблицу медиан ИМТ по группам и месяцам."""
    dated = frame.dropna(subset=[DATE]).copy()
    dated["month"] = dated[DATE].dt.to_period("M")
    months = pd.period_range(dated["month"].min(), dated["month"].max(), freq="M")
    pivot = dated.pivot_table(
        index=GROUP_LABEL,
        columns="month",
        values=TARGET,
        aggfunc="median",
        observed=True,
        dropna=False,
    )
    return pivot.reindex(columns=months).rename_axis(columns="month")


def anomaly_masks(
    series: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame, tuple[float, float], tuple[float, float]]:
    """Вернуть маски двух правил, сводку по ним и границы обоих интервалов."""
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    iqr_limits = (q1 - 1.5 * iqr, q3 + 1.5 * iqr)
    mean, std = series.mean(), series.std(ddof=0)
    z_limits = (mean - 3 * std, mean + 3 * std)

    iqr_mask = (series.lt(iqr_limits[0]) | series.gt(iqr_limits[1])).fillna(False)
    z_mask = (series.lt(z_limits[0]) | series.gt(z_limits[1])).fillna(False)
    masks = pd.DataFrame({"iqr": iqr_mask, "z": z_mask, "both": iqr_mask & z_mask})
    counts = masks.sum()
    summary = pd.DataFrame(
        {"count": counts, "share": counts / series.count(), "overlap": counts["both"]}
    )
    LOGGER.info(
        "IQR: %d; |z| > 3: %d; пересечение: %d",
        counts["iqr"], counts["z"], counts["both"],
    )
    return masks, summary, iqr_limits, z_limits


def mean_loop(values: np.ndarray) -> float:
    total = 0.0
    count = 0
    for value in values:
        if value == value:
            total += float(value)
            count += 1
    return total / count


def mean_numpy(values: np.ndarray) -> float:
    return float(np.nanmean(values))


def benchmark_mean(series: pd.Series) -> pd.DataFrame:
    """Сверить средние и замерить медиану трёх повторов после разогрева."""
    values = series.to_numpy(dtype=np.float64, na_value=np.nan)
    methods = {"Цикл Python": mean_loop, "NumPy": mean_numpy}
    results = {name: func(values) for name, func in methods.items()}
    if not np.isclose(*results.values(), rtol=0, atol=1e-10):
        raise ValueError(f"Средние не совпали: {results}")

    rows = []
    for name, func in methods.items():
        func(values)
        durations = []
        for _ in range(3):
            start = perf_counter()
            func(values)
            durations.append(perf_counter() - start)
        rows.append((name, median(durations), results[name]))
    return pd.DataFrame(rows, columns=["method", "seconds", "mean"]).set_index("method")


def plot_histogram(series: pd.Series, stats: pd.Series) -> Figure:
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    ax.hist(series.dropna(), bins=55, color="#4575a5", edgecolor="white", linewidth=0.4)
    ax.axvline(stats["Медиана"], color="#173a5e", linestyle="--", label="Медиана")
    ax.axvline(stats["Среднее"], color="#b65324", label="Среднее")
    ax.set(title="Распределение индекса массы тела", xlabel=BMI_LABEL, ylabel="Число анкет")
    ax.legend()
    return fig


def plot_group_distribution(frame: pd.DataFrame) -> Figure:
    samples = frame.groupby(GROUP_LABEL, observed=True)[TARGET]
    labels, values = zip(*[(label, series.dropna()) for label, series in samples])
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    ax.boxplot(
        values,
        showfliers=False,
        patch_artist=True,
        boxprops={"facecolor": "#c6daee", "edgecolor": "#4575a5"},
        medianprops={"color": "#173a5e", "linewidth": 1.7},
    )
    tick_labels = [label.replace(" ", "\n") for label in labels]
    ax.set_xticks(np.arange(1, len(labels) + 1), labels=tick_labels)
    ax.set(title="Распределение ИМТ по самооценке здоровья", ylabel=BMI_LABEL)
    ax.grid(axis="y", alpha=0.2)
    return fig


def plot_daily(summary: pd.DataFrame) -> Figure:
    fig, (counts, bmi) = plt.subplots(
        2, 1, figsize=(8, 4.4), sharex=True, layout="constrained"
    )
    counts.plot(summary.index, summary["count"], color="#4575a5", linewidth=1)
    empty = summary.index[summary["count"].eq(0)]
    counts.scatter(empty, np.zeros(len(empty)), color="#b65324", zorder=3, label="Нет анкет")
    counts.set(title="Динамика опроса по дням", ylabel="Число анкет")
    if len(empty):
        counts.legend(loc="upper right")
    bmi.plot(summary.index, summary["median"], color="#356852", linewidth=1)
    bmi.set(xlabel="Дата интервью", ylabel="Медиана ИМТ, кг/м²")
    locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
    bmi.xaxis.set_major_locator(locator)
    bmi.xaxis.set_major_formatter(mdates.DateFormatter("%m.%Y"))
    for ax in (counts, bmi):
        ax.grid(axis="y", alpha=0.2)
    return fig


def plot_group_mean(summary: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(8, 3.7), layout="constrained")
    bars = ax.barh(summary.index, summary["mean"], color="#4575a5")
    ax.bar_label(bars, labels=[f"{value:.2f}" for value in summary["mean"]], padding=4)
    ax.invert_yaxis()
    ax.set_xlim(0, summary["mean"].max() * 1.14)
    ax.set(title="Средний ИМТ по самооценке здоровья", xlabel="Средний ИМТ, кг/м²")
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    return fig


def plot_heatmap(pivot: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(9.4, 3.7), layout="constrained")
    palette = plt.get_cmap("YlGnBu").copy()
    palette.set_bad("#eeeeee")
    values = pivot.to_numpy(dtype=float)
    heatmap = ax.imshow(values, aspect="auto", cmap=palette)
    ax.set_xticks(
        range(len(pivot.columns)), [period.strftime("%m.%y") for period in pivot.columns]
    )
    ax.set_yticks(range(len(pivot.index)), pivot.index)
    cutoff = (np.nanmin(values) + np.nanmax(values)) / 2
    for (row, column), value in np.ndenumerate(values):
        if pd.notna(value):
            ax.text(
                column, row, f"{value:.1f}", va="center", ha="center",
                color="white" if value > cutoff else "#17324b", fontsize=8,
            )
    ax.set(title="Медиана ИМТ по группам и месяцам", xlabel="Месяц интервью")
    fig.colorbar(heatmap, ax=ax, label="Медиана ИМТ, кг/м²")
    return fig


def plot_anomalies(
    series: pd.Series, masks: pd.DataFrame, iqr_upper: float, z_upper: float
) -> Figure:
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    edges = np.linspace(series.min(), series.max() + 0.01, 70)
    samples = [
        series[masks["iqr"] & ~masks["z"]],
        series[masks["z"] & ~masks["iqr"]],
        series[masks["both"]],
    ]
    ax.hist(
        samples, bins=edges, stacked=True,
        color=["#487aac", "#557456", "#b65324"],
        label=["Только IQR", "Только |z| > 3", "Оба правила"],
    )
    ax.axvline(iqr_upper, color="#173a5e", linestyle="--", label="Верхняя граница IQR")
    ax.axvline(z_upper, color="#813b1a", linestyle=":", label="Верхняя граница |z|")
    ax.set(title="Распределение отмеченных аномалий", xlabel=BMI_LABEL, ylabel="Число анкет")
    ax.legend(fontsize=8, loc="upper right")
    return fig
