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

## Лабораторная работа № 4

Сервис FastAPI показывает статистику ИМТ по группам самооценки здоровья,
выводит самые важные признаки и по восьми ответам анкеты BRFSS 2011
предсказывает категорию самооценки здоровья. Окно Tkinter отправляет запросы
к локальному сервису и показывает класс и вероятности.

![Окно Tkinter с результатом предсказания](docs/lab4-desktop.png)

### Установка

Нужны Git, Poetry 2 и Python 3.12.14 с Tkinter. Подходят и более поздние
выпуски Python 3.12, например 3.12.16. Для Linux установите Tkinter для
выбранного интерпретатора. В Ubuntu с системным Python это пакет `python3-tk`.

```bash
git clone --branch lab4 https://github.com/xReamble/python-laba1.git brfss-lab
cd brfss-lab
poetry env use python3.12
poetry install
poetry run python -m tkinter
```

В Windows вместо `poetry env use python3.12` можно выполнить
`poetry env use python`, если `python --version` показывает подходящий
Python 3.12. Закройте тестовое окно Tkinter, когда оно откроется.

### Данные

Скопируйте индивидуальный файл варианта 3 `2011.csv` в папку `data/raw`.
Он выдан для ЛР1. На [странице CDC](https://www.cdc.gov/brfss/annual_data/2011/annual_2011.htm)
есть исходный опрос в форматах ASCII и SAS XPT, а учебный CSV описан в
[DATASET.md](DATASET.md). При наличии готовых результатов ЛР1 или ЛР3
можно пропустить команды, которые уже выполнили.

```bash
poetry run python -m src.pipeline
poetry run python -m src.features
poetry run python -m src.models
poetry run python -m src.api.train
```

Получатся `data/processed/clean.parquet`, `data/processed/features.parquet`
и модель окна `models/desktop_classifier.joblib`. Её метрики и перестановочная
важность записываются в `models/desktop_metrics.json` и
`models/desktop_importance.json`. Рассчитанные файлы хранятся локально.

На тесте ЛР3 из 4 800 анкет F1 macro логистической регрессии составила 0,421
против 0,098 у базового классификатора. Прирост устранил 35,8% отставания
базовой F1 macro от максимума 1. Для сравнения, регрессия уменьшила базовую MAE
на 10,3% (с 4,428 до 3,972 кг/м²). Для оконной формы обучена логистическая
регрессия на восьми полях и полученных по коду территории агрегатах.
На тех же 4 800 анкетах F1 macro составила 0,372.

### Запуск

В первом терминале в корне проекта:

```bash
poetry run uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

Откройте [Swagger UI](http://127.0.0.1:8000/docs). Для ручной проверки
раскройте метод, нажмите **Try it out**, задайте параметры и нажмите **Execute**.
Для `POST /predict` пример запроса уже подставлен на странице.

Во втором терминале в корне проекта:

```bash
poetry run python -m src.desktop.app
```

Кнопка «Предсказать» отправит показанный в форме пример. Для кнопки
«Статистика группы» введите, например, «Хорошее». Среднее и медиана в ответе
относятся к ИМТ в кг/м², а `missing_share` — это доля анкет с пропуском ИМТ
от 0 до 1. Для ТОП-5 признаки ранжируются по падению F1 macro при перестановке.

### Тесты

```bash
poetry run pytest -q
```

Фикстура сама создаёт небольшую витрину и модель. Тесты работают из чистого
клона без исходного CSV и без запущенного сервера.

### Частые ошибки

- **Порт 8000 занят.** Запустите сервис на другом порту и укажите его в
  `API_URL`. Например, в PowerShell в первом терминале выполните
  `poetry run uvicorn src.api.main:app --port 8001`, во втором
  `$env:API_URL = "http://127.0.0.1:8001"` и
  `poetry run python -m src.desktop.app`.
- **Модель не загружена.** Выполните команды раздела «Данные» и перезапустите
  сервис. Если файлы лежат в другом каталоге, задайте `API_FEATURES_PATH`,
  `API_MODEL_PATH` и `API_IMPORTANCE_PATH` в терминале сервера до запуска.
- **Окно не открывается.** Проверьте `poetry run python -m tkinter`.
  В Windows переустановите компоненты Tcl/Tk для выбранной сборки Python.
  В Linux проверьте наличие пакета Tkinter и запустите клиент из графической сессии.
