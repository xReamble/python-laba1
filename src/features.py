"""Витрина признаков и текстовые расшифровки ответов BRFSS."""

import argparse
import itertools
import re
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.eda import DATE, GROUP, GROUP_NAMES, TARGET
from src.stats import CLEAN, SEED, save_figure

FEATURES = Path("data/processed/features.parquet")
CODEBOOK = "https://www.cdc.gov/brfss/annual_data/2011/pdf/CODEBOOK11_LLCP.pdf"
RECORD, REFERENCE, STATE = "record_id", "is_reference", "state"
MISSING = "нет ответа"
CATEGORY_SPECS = {
    "sex": ("12", "Пол по анкете"),
    "educa": ("123456", "Образование, шесть уровней"),
    "employ": ("12345678", "Занятость"),
    "income2": ("12345678", "Интервал дохода домохозяйства"),
    "marital": ("123456", "Семейное положение"),
    "exerany2": ("12", "Активность в свободное время за последние 30 дней"),
    "smoke100": ("12", "Не менее 100 сигарет за жизнь"),
    "hlthpln1": ("12", "Медицинское покрытие"),
    "medcost": ("12", "Отказ от обращения к врачу из-за стоимости"),
    "persdoc2": ("123", "Наличие личного врача"),
    "checkup1": ("12348", "Давность профосмотра, код 8 — никогда"),
    "drnkany5": ("12", "Употребление алкоголя за последние 30 дней"),
    "veteran3": ("12", "Служба в вооружённых силах"),
    "bphigh4": ("1234", "Ответ о повышенном давлении"),
    "diabete3": ("1234", "Ответ о диагнозе диабета"),
    "asthma3": ("12", "Ответ о диагнозе астмы"),
    "havarth3": ("12", "Ответ о диагнозе артрита или связанного заболевания"),
}
NUMERIC_SPECS = {
    "age": (18, 99, "Возраст в полных годах"),
    "physhlth": (0, 30, "Дни плохого физического здоровья за 30 дней"),
    "menthlth": (0, 30, "Дни плохого психического здоровья за 30 дней"),
    "poorhlth": (0, 30, "Дни ограничения обычной активности за 30 дней"),
}
PHRASES = {
    "exerany2": {
        "1": "физическая активность присутствует",
        "2": "без физической нагрузки на досуге",
    },
    "smoke100": {
        "1": "табачный стаж от 100 сигарет",
        "2": "табачный стаж менее порога",
    },
    "hlthpln1": {
        "1": "медицинское покрытие есть",
        "2": "медицинская страховка отсутствует",
    },
    "medcost": {
        "1": "стоимость помешала обратиться к врачу",
        "2": "без отказа от визита по стоимости",
    },
    "persdoc2": {
        "1": "один личный врач",
        "2": "несколько личных врачей",
        "3": "личный врач отсутствует",
    },
    "checkup1": {
        "1": "профилактический осмотр в течение 1 года",
        "2": "профилактический осмотр от 1 года",
        "3": "профилактический осмотр от 2 лет",
        "4": "профилактический осмотр от 5 лет",
        "8": "профилактический осмотр никогда",
    },
    "asthma3": {"1": "сообщался диагноз астмы", "2": "диагноз астмы не сообщался"},
    "havarth3": {"1": "сообщался диагноз артрита", "2": "диагноз артрита не сообщался"},
}
TOKEN = re.compile(r"[а-яa-z]+")
STOP = {"и", "в", "на", "с", "по", "для", "от", "до", "к", "за"}
ENTITIES = {
    "text_day_refs": re.compile(r"\b\d+\s+(?:день|дня|дней)\b"),
    "text_year_refs": re.compile(r"\b\d+\s+(?:год|года|лет)\b"),
    "text_cigarette_refs": re.compile(r"\b\d+\s+сигарет\b"),
}
REQUIRED = [DATE, STATE, GROUP, TARGET, *CATEGORY_SPECS, *NUMERIC_SPECS]
METADATA = [RECORD, DATE, STATE, REFERENCE, TARGET, GROUP]
SOURCES = ["Категории", "Дата", "Агрегаты по группе", "Текст", "Исходные числовые"]
TEXT_WORDS = ["активность", "осмотр", "страховка", "астмы", "артрита"]


def category_codes(series, allowed):
    values = series.astype("string")
    return values.where(values.isin(list(allowed)), MISSING)


def reference_mask(index):
    rng = np.random.default_rng(SEED)
    return pd.Series(rng.random(len(index)) < 0.1, index=index)


def group_reference(raw):
    age = pd.to_numeric(raw["age"], errors="coerce").astype(float)
    age = age.where(age.between(18, 99))
    state = raw[STATE].astype("string").fillna(MISSING)
    return age.groupby(state).agg(state_count="size", state_age_median="median")


def questionnaire_text(raw):
    """Фразы воспроизводят варианты ответа и числовые поля анкеты."""
    text = pd.Series("", index=raw.index, dtype="string")
    for field, labels in PHRASES.items():
        phrases = raw[field].astype("string").map(labels).fillna("")
        text = text + " | " + phrases
    for field, label in [
        ("physhlth", "дней плохого физического самочувствия"),
        ("menthlth", "дней плохого психического самочувствия"),
    ]:
        values = pd.to_numeric(raw[field], errors="coerce")
        valid = values.between(0, 30)
        phrase = values.where(valid).astype("Int64").astype("string") + " " + label
        text = text + " | " + phrase.fillna("")
    return text.str.strip(" |")


def tokenize(text):
    return [
        word
        for word in TOKEN.findall(text.lower().replace("ё", "е"))
        if len(word) > 2 and word not in STOP
    ]


def text_flags(normalized):
    flags = {}
    for word in TEXT_WORDS:
        pattern = re.compile(rf"\b{word}\b")
        flags[word] = normalized.map(
            lambda value, regex=pattern: bool(regex.search(value))
        )
    return flags


def encode_records(raw, reference):
    """Применить одинаковые преобразования к обучающим и новым анкетам."""
    raw = raw.reindex(columns=REQUIRED)
    date = pd.to_datetime(raw[DATE])
    categories = {
        name: category_codes(raw[name], allowed).astype("category")
        for name, (allowed, _) in CATEGORY_SPECS.items()
    }
    numeric = {}
    for name, (low, high, _) in NUMERIC_SPECS.items():
        values = pd.to_numeric(raw[name], errors="coerce").astype(float)
        numeric[name] = values.where(values.between(low, high)).astype("float32")
    state = raw[STATE].astype("string").fillna(MISSING)
    count = state.map(reference["state_count"]).astype("float32")
    median_age = state.map(reference["state_age_median"]).astype("float32")
    dates = {
        "year": date.dt.year.astype("float32"),
        "month": date.dt.month.astype("float32"),
        "weekday": date.dt.dayofweek.astype("float32"),
        "weekend": date.dt.dayofweek.ge(5).where(date.notna()).astype("float32"),
        "day_from_start": (date - pd.Timestamp("2011-01-01")).dt.days.astype("float32"),
    }
    text = questionnaire_text(raw)
    normalized = text.str.lower().str.replace("ё", "е")
    text_features = {
        "text_chars": text.str.len().astype("float32"),
        "text_words": normalized.str.count(TOKEN).astype("float32"),
    }
    for name, pattern in ENTITIES.items():
        text_features[name] = normalized.map(
            lambda value, regex=pattern: len(regex.findall(value))
        ).astype("float32")
    for word, present in text_flags(normalized).items():
        text_features[f"text_has_{word}"] = present.astype("float32")
    return pd.DataFrame(
        {
            **categories,
            **dates,
            **numeric,
            "state_count": count,
            "state_age_median": median_age,
            "age_from_state_median": numeric["age"] - median_age,
            **text_features,
        },
        index=raw.index,
    )


def selection(reference):
    frequent = {}
    for name in reference:
        share = reference[name].value_counts(normalize=True, dropna=False).max()
        if share > 0.95:
            frequent[name] = f"Мода занимает {share:.1%} строк"
    numeric = reference.drop(columns=list(frequent)).select_dtypes(include="number")
    correlation = numeric.corr().abs()
    redundant = {}
    retained = []
    for name in numeric.columns:
        others = correlation.loc[name, retained]
        if others.gt(0.90).any():
            duplicate = others.idxmax()
            redundant[name] = f"Модуль r={others[duplicate]:.3f} с {duplicate}"
        else:
            retained.append(name)
    return frequent | redundant


def definitions():
    records = {
        name: ("Категории", info[1] + ". Невалидный код или пропуск — «нет ответа»")
        for name, info in CATEGORY_SPECS.items()
    }
    for name, description in {
        "year": "Календарный год",
        "month": "Номер месяца 1–12",
        "weekday": "День недели от 0 (понедельник) до 6",
        "weekend": "Флаг субботы и воскресенья",
        "day_from_start": "Разность в днях с 01.01.2011",
    }.items():
        records[name] = ("Дата", description)
    records.update(
        {
            "state_count": (
                "Агрегаты по группе",
                "Число анкет штата в опорной выборке",
            ),
            "state_age_median": (
                "Агрегаты по группе",
                "Медиана возраста штата в опорной выборке",
            ),
            "age_from_state_median": (
                "Агрегаты по группе",
                "Возраст за вычетом опорной медианы штата",
            ),
            "text_chars": ("Текст", "Число символов в расшифровке"),
            "text_words": (
                "Текст",
                "Число буквенных последовательностей в расшифровке",
            ),
            "text_day_refs": ("Текст", "Количество упоминаний числа с единицей «дней»"),
            "text_year_refs": (
                "Текст",
                "Количество упоминаний числа с единицей «лет» или «года»",
            ),
            "text_cigarette_refs": (
                "Текст",
                "Количество упоминаний числа с единицей «сигарет»",
            ),
        }
    )
    for word in TEXT_WORDS:
        records[f"text_has_{word}"] = ("Текст", f"Флаг присутствия слова «{word}»")
    records.update(
        {name: ("Исходные числовые", info[2]) for name, info in NUMERIC_SPECS.items()}
    )
    return records


def build_vitrine(raw):
    mask = reference_mask(raw.index)
    grouped = group_reference(raw.loc[mask])
    features = encode_records(raw, grouped)
    removed = selection(features.loc[mask])
    features = features.drop(columns=list(removed))
    metadata = pd.DataFrame(
        {
            RECORD: np.arange(1, len(raw) + 1, dtype="int32"),
            DATE: raw[DATE],
            STATE: raw[STATE].astype("category"),
            REFERENCE: mask,
            TARGET: raw[TARGET],
            GROUP: category_codes(raw[GROUP], GROUP_NAMES).astype("category"),
        },
        index=raw.index,
    )
    return pd.concat([metadata, features], axis=1), removed


def describe_features(vitrine, removed, path):
    specs = definitions()
    meta = {
        RECORD: "Порядковый номер строки в clean.parquet",
        DATE: "Дата интервью для временных срезов",
        STATE: "Код штата для группировки, связи с опорными агрегатами и API",
        REFERENCE: "Флаг опорной выборки, около 10% анкет",
        TARGET: "ИМТ в кг/м², цель регрессии",
        GROUP: "Код самооценки здоровья, цель классификации и группа для сводок",
    }
    rows = [
        "# Витрина признаков BRFSS 2011",
        "",
        "Набор features.parquet строится командой python -m src.features.",
        (
            "Опорную выборку использую для отбора колонок и расчёта агрегатов по штату. "
            "Анкеты из неё исключаются при обучении и проверке моделей."
        ),
        "Текст представляет расшифрованные ответы анкеты. Пропуски не превращаются в ответы «нет».",
        f"Источник кодировки — [справочник BRFSS 2011]({CODEBOOK}).",
        "",
        "| Колонка | Тип | Источник | Расчёт | Вход модели |",
        "|---|---|---|---|---|",
    ]
    for name, description in meta.items():
        rows.append(
            f"| {name} | {vitrine[name].dtype} | Служебные поля и цели | {description} | Нет |"
        )
    for name, (source, description) in specs.items():
        if name in vitrine:
            rows.append(
                f"| {name} | {vitrine[name].dtype} | {source} | {description} | Да |"
            )
    rows += ["", "## Исключено при отборе", "", "| Колонка | Причина |", "|---|---|"]
    for name, reason in removed.items():
        rows.append(f"| {name} | {reason} |")
    Path(path).write_text("\n".join(rows) + "\n", encoding="utf-8")


def word_statistics(raw):
    text = questionnaire_text(raw)
    occurrences = text.value_counts(sort=False)
    frequency, pairs = Counter(), Counter()
    for document, count in occurrences.items():
        words = tokenize(document)
        frequency.update(
            {word: total * count for word, total in Counter(words).items()}
        )
        bigrams = Counter(itertools.pairwise(words))
        pairs.update({pair: total * count for pair, total in bigrams.items()})
    rows = [
        (rank, word, freq, " ".join(pair), amount)
        for rank, ((word, freq), (pair, amount)) in enumerate(
            zip(frequency.most_common(30), pairs.most_common(30)), start=1
        )
    ]
    vocabulary = pd.DataFrame(
        rows, columns=["Ранг", "Слово", "Частота", "Биграмма", "Частота пары"]
    )
    months = raw[DATE].dt.to_period("M")
    use = raw[DATE].dt.year.eq(2011)
    presence = pd.DataFrame(text_flags(text.str.lower().str.replace("ё", "е")))
    shares = 100 * presence.loc[use].groupby(months[use]).mean()
    fig, ax = plt.subplots(figsize=(9, 3.45), layout="constrained")
    shares.plot(ax=ax, marker=".", linewidth=1.5)
    ax.set(ylabel="Доля анкет, %", xlabel="Месяц интервью")
    ax.legend(ncols=3, fontsize=9)
    swing = shares.max() - shares.min()
    observation = (
        f"Сильнее всего менялась доля слова «{swing.idxmax()}» "
        f"({swing.max():.2f} п.п. между минимумом и максимумом). "
        "График отражает частоту ответов, за которыми закреплены эти слова."
    )

    vectorizer = TfidfVectorizer(
        tokenizer=tokenize, token_pattern=None, lowercase=False
    )
    matrix = vectorizer.fit_transform(text)
    global_mean = np.asarray(matrix.mean(axis=0)).ravel()
    words = vectorizer.get_feature_names_out()
    tfidf = []
    group = raw[GROUP].astype("string")
    for code in ("1", "3", "4"):
        mask = group.eq(code).fillna(False).to_numpy()
        delta = np.asarray(matrix[mask].mean(axis=0)).ravel() - global_mean
        for index in delta.argsort()[-5:][::-1]:
            tfidf.append((GROUP_NAMES[code], words[index], delta[index]))
    labels = pd.DataFrame(tfidf, columns=["Группа", "Слово", "Δ среднего TF-IDF"])
    picture = save_figure(
        fig, "09_words", "Доли анкет с выбранными словами", observation
    )
    return vocabulary, labels, picture


def feature_table(vitrine, removed):
    specs = definitions()
    rows = []
    for source in SOURCES:
        keep = [
            name
            for name, (kind, _) in specs.items()
            if kind == source and name in vitrine
        ]
        drop = [
            name
            for name, (kind, _) in specs.items()
            if kind == source and name in removed
        ]
        rows.append(
            (source, len(keep), ", ".join(keep[:3]) or "—", ", ".join(drop) or "—")
        )
    rows.append(
        (
            "Итого",
            len(vitrine.columns) - len(METADATA),
            "Без ключа, целей и служебных полей",
            f"{len(removed)} столбцов",
        )
    )
    return pd.DataFrame(rows, columns=["Источник", "Колонок", "Примеры", "Отброшено"])


def analyze():
    raw = pd.read_parquet(CLEAN, columns=REQUIRED)
    vitrine, removed = build_vitrine(raw)
    vocab, labels, picture = word_statistics(raw)
    return {
        "tables": {6: vocab.head(5), 7: feature_table(vitrine, removed)},
        "extras": {"30 частых слов и биграмм": vocab, "TF-IDF": labels},
        "notes": [
            (
                "В BRFSS ответы структурированы. Для анализа текста я восстановил короткие "
                "русские описания ответов по справочнику. Слова и биграммы характеризуют "
                "формулировки расшифровки и частоту соответствующих ответов."
            ),
            (
                f"Витрина содержит {len(vitrine):,} анкет, из них {vitrine[REFERENCE].sum():,} "
                f"составляют опорную выборку. После отбора осталось "
                f"{len(vitrine.columns) - len(METADATA)} признаков."
            ).replace(",", " "),
        ],
        "figures": [picture],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=CLEAN)
    parser.add_argument("--output", type=Path, default=FEATURES)
    parser.add_argument("--describe", type=Path, help="Сохранить паспорт витрины")
    args = parser.parse_args()
    raw = pd.read_parquet(args.input, columns=REQUIRED)
    vitrine, removed = build_vitrine(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    vitrine.to_parquet(args.output, index=False)
    if args.describe:
        describe_features(vitrine, removed, args.describe)
    print(
        f"{len(vitrine)} строк, {len(vitrine.columns) - len(METADATA)} признаков → {args.output}"
    )


if __name__ == "__main__":
    main()
