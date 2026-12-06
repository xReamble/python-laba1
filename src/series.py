"""Дневной ряд и прогноз количества интервью BRFSS."""

import matplotlib.pyplot as plt
import pandas as pd
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.seasonal import seasonal_decompose

from src.eda import DATE, GROUP_LABEL, GROUP_NAMES, load_data
from src.stats import CLEAN, save_figure

SEASON = 7
HORIZON = 7
WINDOW = 7
ALPHA = 0.30
INDEX_BASE = 4
CALENDAR = pd.date_range("2011-01-01", "2011-12-31", freq="D", name=DATE)


def daily_counts(frame):
    return frame.groupby(DATE).size().reindex(CALENDAR, fill_value=0).rename("Интервью")


def smoothing(series):
    moving = series.rolling(WINDOW, center=True).mean()
    ewm = series.ewm(alpha=ALPHA, adjust=False).mean()
    fig, ax = plt.subplots(figsize=(11, 3.3), layout="constrained")
    ax.plot(series, color="0.62", lw=0.8, label="Дневные значения")
    ax.plot(moving, color="#356b91", label=f"Скользящее среднее, {WINDOW} дней")
    ax.plot(ewm, color="#cb6930", lw=1.1, label=f"Экспоненциальное, α={ALPHA}")
    ax.set(ylabel="Интервью за день")
    ax.legend(ncols=3, loc="upper right", fontsize=9)
    return save_figure(
        fig,
        "04_smoothing",
        "Дневной ряд и сглаживание",
        f"Дневной максимум {series.max():,} интервью, максимум 7-дневного среднего "
        f"{moving.max():,.0f}. Сглаживание уменьшает видимый разброс между днями.".replace(
            ",", " "
        ),
    )


def decomposition(series):
    decomposition = seasonal_decompose(series, period=SEASON, model="additive")
    residual = decomposition.resid.dropna()
    center = residual.median()
    spread = 1.4826 * residual.sub(center).abs().median()
    outliers = residual[residual.sub(center).abs().gt(3 * spread)]
    fig, axes = plt.subplots(4, 1, figsize=(10, 5.2), sharex=True, layout="constrained")
    for ax, values, label in zip(
        axes,
        [series, decomposition.trend, decomposition.seasonal, residual],
        ["Исходный", "Тренд", "Сезонность", "Остаток"],
    ):
        ax.plot(values, color="#356b91", lw=1)
        ax.set_ylabel(label)
    axes[-1].scatter(outliers.index, outliers, color="#cb6930", s=13, zorder=3)
    amplit = decomposition.seasonal.max() - decomposition.seasonal.min()
    observation = (
        f"Размах недельной сезонной компоненты {amplit:.0f} интервью. "
        f"По остатку выделено {len(outliers)} дат за пределами трёх робастных отклонений."
    )
    return (
        decomposition,
        outliers,
        save_figure(
            fig,
            "05_decomposition",
            "Аддитивная декомпозиция, период 7 дней",
            observation,
        ),
    )


def autocorrelation(series, trend):
    detrended = series.sub(trend).dropna()
    acf = pd.Series({lag: detrended.autocorr(lag) for lag in range(1, 2 * SEASON + 1)})
    lag = int(acf.abs().idxmax())
    fig, ax = plt.subplots(figsize=(7.8, 3.2), layout="constrained")
    plot_acf(detrended, lags=2 * SEASON, zero=False, ax=ax, title="")
    ax.set(xlabel="Лаг, дней", ylabel="Автокорреляция", xticks=list(acf.index))
    return (
        lag,
        acf,
        save_figure(
            fig,
            "06_autocorrelation",
            "Автокорреляция дневного ряда после вычитания тренда",
            f"Наибольшая по модулю корреляция {acf[lag]:+.3f} на лаге {lag} дней. "
            f"На лагах 7 и 14 дней значения равны {acf[7]:+.3f} и {acf[14]:+.3f}.",
        ),
    )


def group_indices(frame):
    counts = (
        frame.groupby([DATE, GROUP_LABEL], observed=True).size().unstack(fill_value=0)
    )
    counts = counts.reindex(
        index=CALENDAR, columns=list(GROUP_NAMES.values()), fill_value=0
    )
    index = counts.div(counts.head(INDEX_BASE).mean()).mul(100)
    fig, ax = plt.subplots(figsize=(11, 3.4), layout="constrained")
    ax.plot(index, lw=0.8)
    ax.legend(index.columns, ncols=5, fontsize=8)
    ax.axhline(100, color="0.4", lw=0.75, ls="--")
    ax.set(ylabel="Индекс, первые 4 дня = 100")
    medians = index.median()
    return save_figure(
        fig,
        "07_groups",
        "Динамика пяти групп самооценки здоровья",
        f"Наибольший медианный индекс у группы «{medians.idxmax()}» "
        f"({medians.max():.0f}), наименьший у группы «{medians.idxmin()}» "
        f"({medians.min():.0f}). База каждой группы рассчитана по её первым четырём дням.",
    )


def naive_forecasts(series, h=HORIZON, season=SEASON, k=WINDOW):
    if not 0 < h <= season or len(series) - h < max(season, k):
        raise ValueError("Нужны достаточная история и горизонт не длиннее сезона.")
    train, tail = series.iloc[:-h], series.iloc[-h:]
    forecasts = pd.DataFrame(
        {
            "Последнее значение": train.iloc[-1],
            "Сезонный наивный": train.iloc[-season:].to_numpy()[:h],
            f"Среднее за {k} дней": train.iloc[-k:].mean(),
        },
        index=tail.index,
    )
    return train, tail, forecasts


def evaluate_forecasts(series):
    train, tail, forecasts = naive_forecasts(series)
    absolute = forecasts.sub(tail, axis=0).abs()
    mae = absolute.mean()
    mape = None if tail.eq(0).any() else 100 * absolute.div(tail, axis=0).mean()
    explanations = [
        f"Повтор значения на {train.index[-1]:%d.%m.%Y}",
        "Тот же день недели из предыдущей недели",
        f"Среднее последних {WINDOW} дней до границы",
    ]
    table = pd.DataFrame(
        [
            (
                rule,
                f"{mae[rule]:.2f}",
                "—" if mape is None else f"{mape[rule]:.2f}",
                note,
            )
            for rule, note in zip(forecasts, explanations)
        ],
        columns=["Правило", "MAE, интервью", "MAPE, %", "Комментарий"],
    )
    table.loc[len(table)] = [
        f"Хвост, {len(tail)} дней",
        "—",
        "—",
        f"{tail.index[0]:%d.%m}–{tail.index[-1]:%d.%m.%Y}",
    ]
    fig, ax = plt.subplots(figsize=(9, 3.5), layout="constrained")
    ax.plot(train.tail(21), color="0.45", label="История, последние 21 день")
    ax.plot(tail, color="#151515", lw=2, marker="o", label="Факт")
    for name in forecasts:
        ax.plot(forecasts[name], ls="--", marker=".", label=name)
    ax.axvspan(tail.index[0], tail.index[-1], color="#dce8f1", alpha=0.6)
    ax.tick_params(axis="x", rotation=20)
    ax.set(ylabel="Интервью за день")
    ax.legend(fontsize=8, ncols=2)
    mape_note = (
        "В хвосте есть ноль, поэтому MAPE не определена."
        if mape is None
        else f"MAPE этого прогноза составила {mape[mae.idxmin()]:.2f}%."
    )
    picture = save_figure(
        fig,
        "08_forecast",
        "Наивные прогнозы на отложенной неделе",
        f"Наименьшая MAE у правила «{mae.idxmin()}»: {mae.min():.2f} интервью. "
        + mape_note,
    )
    return table, picture


def analyze():
    frame = load_data(CLEAN)
    counts = daily_counts(frame)
    smooth = smoothing(counts)
    parts, outliers, decomposed = decomposition(counts)
    lag, acf, autocorr = autocorrelation(counts, parts.trend)
    after = counts.rolling(WINDOW).mean().shift(-(WINDOW - 1))
    before = counts.rolling(WINDOW).mean().shift(1)
    change = after - before
    candidate = change.abs().idxmax()
    outlier_dates = ", ".join(outliers.index.strftime("%d.%m"))
    table4 = pd.DataFrame(
        [
            ("Величина и агрегация", "Количество интервью за календарный день"),
            (
                "Периодов, из них пустых",
                f"{len(counts)}, из них {counts.eq(0).sum()} пустых",
            ),
            ("Окно скользящего среднего", f"{WINDOW} дней"),
            ("Период сезонности", f"{SEASON} дней"),
            ("Лаг с наибольшей |ACF|", f"{lag} дней, {acf[lag]:+.3f}"),
            ("Выбросы по остатку", f"{len(outliers)} дат. {outlier_dates}"),
            (
                "Кандидат в точку перелома",
                (
                    f"{candidate:%d.%m.%Y}, сдвиг {change[candidate]:+.0f} интервью/день. "
                    "Сопоставление соседних 7-дневных окон. Причина по анкетам неизвестна."
                ),
            ),
        ],
        columns=["Показатель", "Значение"],
    )
    table5, forecast = evaluate_forecasts(counts)
    return {
        "tables": {4: table4, 5: table5},
        "notes": [
            (
                "Использую календарные даты 2011 года. Анкеты 2012 года относятся "
                "к завершающему хвосту выгрузки и исключены из эксперимента на полном календаре. "
                "Пустые дни сохраняю как нулевое число интервью."
            )
        ],
        "figures": [smooth, decomposed, autocorr, group_indices(frame), forecast],
    }
