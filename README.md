# Python и базы данных

Лабораторная работа № 1, вариант 3. Подготовка данных телефонного опроса BRFSS за 2011 год. Исходный CSV содержит 506 467 анкет и 454 столбца. Назначение, типы и пригодность каждого столбца описаны в [паспорте](DATASET.md).

## Запуск в Visual Studio Code

Откройте каталог лабораторной и выберите `.venv/Scripts/python.exe` командой **Python: Select Interpreter**. Конфигурации F5 запускают срез или полный набор. Для блокнотов укажите то же ядро. Требуемая версия курса — Python 3.12.14. Python.org публикует этот выпуск в исходниках. Для Windows можно использовать сборку conda-forge, например `conda create -n brfss312 -c conda-forge python=3.12.14` и затем `conda activate brfss312`.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -c "import sys; print(sys.executable); print(sys.prefix != sys.base_prefix)"
python -m pip install -r requirements.txt
```

Альтернативный вариант развёртывания через Poetry 2 из отдельно установленной утилиты — `poetry env use <путь к Python 3.12.14>`, `poetry lock`, `poetry install`. `requirements.txt` содержит список прямых требований pip. Полный фактический состав установленного окружения показывает `python -m pip freeze`. Poetry хранит прямые требования в `pyproject.toml`, а разрешённое дерево с хешами — в сгенерированном `poetry.lock`.

Поместите `2011.csv` в `data/raw`. Этот файл поступает с индивидуальным вариантом. На сайте CDC исходная выгрузка предоставляется в ASCII и SAS XPT.

```powershell
python -m src.pipeline --sample
python -m src.pipeline
python -m src.benchmark
python -m src.db --engine sqlite
```

Сценарий по умолчанию формирует `source.parquet`, `source_typed.parquet`, `clean.parquet` и журнал `logs/cleaning.log`. Вариант `--output data/processed/clean.pkl` использует локальный Pickle, если PyArrow пока недоступен. Pickle открывайте только из своего доверенного прогона. Для этого формата SQLite запускается с `--input data/processed/clean.pkl`.

## Блокноты

- [01_overview.ipynb](notebooks/01_overview.ipynb) — исходный файл и первичное профилирование.
- [02_cleaning.ipynb](notebooks/02_cleaning.ipynb) — одна ячейка на этап, итоговая таблица и проверка равенства с CLI.
- [03_colab.ipynb](notebooks/03_colab.ipynb) — версия облачного Python, установка pandas и Polars, пропуски и распределение возраста.

Для Colab запустите `python -m src.pipeline --stage sample`. В Colab загрузите `03_colab.ipynb` через меню **File → Upload notebook**. В ячейке загрузки укажите `data/interim/sample_200k.csv` или его ZIP. Выполните **Runtime → Run all**, задайте доступ **Anyone with the link** и сохраните копию через **File → Save a copy in GitHub**. Данные не должны входить в публичный репозиторий.

## PostgreSQL и DBeaver

Создайте роль и отдельную учебную базу `brfss`, перенесите параметры из `.env.example` в локальный `.env`. В DBeaver подключите `data/processed/brfss.sqlite` и PostgreSQL. SQL определения находятся в `sql/schema_sqlite.sql` и `sql/schema_postgres.sql`. В `sql/checks.sql` содержатся запросы для проверки. При создании схемы отдельными командами можно получить её обратный экспорт в DBeaver через **Generate SQL → DDL**.

```powershell
python -m src.db --engine postgres --mode both
```

Команда заново заполняет таблицы `interviews`, `states`, `sex_codes` и `health_codes` учебной базы. Она запускает пакетную вставку и COPY, повторяет одинаковые запросы и записывает замеры в JSON. Вкладка **ER Diagram** в DBeaver показывает связи по внешним ключам.

## Публикация

В проекте есть локальная история Git. Создайте пустой публичный репозиторий на GitHub, привяжите его через `git remote add origin <URL>` и отправьте историю командой `git push -u origin main`. Ссылка Colab на блокнот из опубликованного GitHub имеет форму `https://colab.research.google.com/github/<владелец>/<репозиторий>/blob/main/notebooks/03_colab.ipynb`. В отчёт также требуется ссылка на сохранённую и открытую для просмотра копию Google Drive.

Учётные данные, исходный CSV, срез, сгенерированные базы, журналы и окружение игнорируются Git.

## Лабораторная работа № 3

После очистки данных в Python 3.12.14 установите зависимости через Poetry и из корня проекта выполните:

```powershell
poetry install
poetry run python -m src.features
poetry run python -m src.models
```

Первая команда расчёта читает `data/processed/clean.parquet` и записывает `features.parquet` в тот же каталог. Вторая сохраняет `regressor.joblib`, `classifier.joblib` и `importance.json` в `models/`. Запускайте блокноты [04](notebooks/04_stats.ipynb), [05](notebooks/05_series.ipynb), [06](notebooks/06_features.ipynb), [07](notebooks/07_clusters.ipynb) и [08](notebooks/08_models.ipynb) в том же окружении. Колонки и правила отбора описаны в [FEATURES.md](FEATURES.md).
