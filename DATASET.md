# Паспорт набора BRFSS 2011

Лабораторная работа № 1, вариант 3. Одна строка соответствует одной телефонной анкете CDC. География включает 50 штатов США, округ Колумбия, Пуэрто-Рико и Гуам.

Источник: [CDC BRFSS 2011](https://www.cdc.gov/brfss/annual_data/2011/annual_2011.htm), [справочник переменных](https://www.cdc.gov/brfss/annual_data/2011/pdf/CODEBOOK11_LLCP.pdf) и SASOUT11_LLCP.SAS. Индивидуальный CSV содержит 506 467 строк и 454 столбца. Страница CDC указывает 450 переменных для одного из вариантов экспорта. Паспорт соответствует поставленному CSV.

Размер 748 510 526 байт. UTF-8 без BOM, разделитель — запятая, первая строка содержит имена. Ключ анкеты — пара `state, seqno`. В статистике столбцов «уникальных» не включает пустые значения. Проценты указаны для всего файла.

Код категории сам по себе не является числовой шкалой. Для опубликованных оценок населения учитываются дизайн опроса и итоговый вес `_LLCPWT`. Поля с высокой долей пропусков следует анализировать в пределах применимого модуля и географии.

| CSV | Очищенное поле | Смысл переменной | Исходный → итоговый тип | Уникальных | Пропуски до → после, % | Применение |
|---|---|---|---|---:|---:|---|
| _STATE | state | Код штата или территории по fips | float64 → category | 53 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _GEOSTR | geostr | Geographic stratum code | float64 → Int32 | 68 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| _DENSTR2 | denstr2 | Household density stratum code | float64 → Int32 | 3 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| PRECALL | precall | Pre-call status code | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| REPNUM | repnum | Replicate number | float64 → Int32 | 16146 | 0.00 → 0.00 | Целое в 32-битном диапазоне; сохраняются пропуски |
| REPDEPTH | repdepth | Replicate depth | float64 → category | 30 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| FMONTH | fmonth | File month | float64 → category | 12 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| IDATE | idate | Дата телефонного интервью | str → datetime64[ns] | 398 | 0.00 → 0.01 | Календарная дата, фильтры по периоду |
| IMONTH | imonth | Месяц интервью | str → Int16 | 14 | 0.00 → 0.01 | Компактное целое; сохраняются пропуски |
| IDAY | iday | День интервью | str → Int16 | 31 | 0.00 → 0.01 | Компактное целое; сохраняются пропуски |
| IYEAR | iyear | Год интервью | str → Int16 | 2 | 0.00 → 0.01 | Компактное целое; сохраняются пропуски |
| INTVID | intvid | Interviewer identification | str → string | 5527 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| DISPCODE | dispcode | Final disposition | float64 → category | 2 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| SEQNO | seqno | Годовой порядковый номер анкеты | float64 → Int64 | 25416 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| _PSU | psu | Primary sampling unit | float64 → Int32 | 25416 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| NATTMPTS | nattmpts | Number of attempts | float64 → Int16 | 44 | 0.00 → 0.00 | Компактное целое; сохраняются пропуски |
| NRECSEL | nrecsel | Number of sample records selected from stratum | float64 → Int32 | 1110 | 0.00 → 0.00 | Целое в 32-битном диапазоне; сохраняются пропуски |
| NRECSTR | nrecstr | Number of telephone numbers in stratum from which sample was selected | float64 → float64 | 4636 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| CTELENUM | ctelenum | Correct telephone number? | float64 → Int32 | 1 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| CELLFON | cellfon | Cellular telephone | float64 → category | 2 | 14.07 → 14.07 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PVTRESID | pvtresid | Private residence? | float64 → category | 1 | 14.07 → 14.07 | Повторяющиеся коды, группировка после сверки кодов CDC |
| NUMADULT | numadult | Number of adults in household | float64 → category | 14 | 14.07 → 14.07 | Повторяющиеся коды, группировка после сверки кодов CDC |
| NUMMEN | nummen | Number of adult men in household | float64 → float64 | 14 | 14.07 → 14.07 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| NUMWOMEN | numwomen | Number of adult women in household | float64 → float64 | 10 | 14.07 → 14.07 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| GENHLTH | genhlth | Самооценка общего здоровья, 1–5 | float64 → category | 7 | 0.00 → 0.40 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PHYSHLTH | physhlth | Число дней с плохим физическим самочувствием за последние 30 дней | float64 → Int16 | 33 | 0.00 → 2.41 | Компактное целое; сохраняются пропуски |
| MENTHLTH | menthlth | Число дней с плохим психическим самочувствием за последние 30 дней | float64 → Int16 | 33 | 0.00 → 1.93 | Компактное целое; сохраняются пропуски |
| POORHLTH | poorhlth | Дни с ограничением активности из-за самочувствия за последние 30 дней | float64 → Int16 | 33 | 47.78 → 49.15 | Компактное целое; сохраняются пропуски |
| HLTHPLN1 | hlthpln1 | Have any health care coverage | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PERSDOC2 | persdoc2 | Multiple health care professionals | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| MEDCOST | medcost | Could not see dr. because of cost | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHECKUP1 | checkup1 | Length of time since last routine checkup | float64 → category | 7 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| BPHIGH4 | bphigh4 | Ever told blood pressure high | float64 → category | 6 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| BPMEDS | bpmeds | Currently taking blood pressure medication | float64 → category | 4 | 60.23 → 60.23 | Повторяющиеся коды, группировка после сверки кодов CDC |
| BLOODCHO | bloodcho | Ever had blood cholesterol checked | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHOLCHK | cholchk | How long since cholesterol checked | float64 → category | 6 | 13.96 → 13.96 | Повторяющиеся коды, группировка после сверки кодов CDC |
| TOLDHI2 | toldhi2 | Ever told blood cholesterol high | float64 → category | 4 | 13.96 → 13.96 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CVDINFR4 | cvdinfr4 | Ever diagnosed with heart attack | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CVDCRHD4 | cvdcrhd4 | Ever diagnosed with angina or coronary heart disease | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CVDSTRK3 | cvdstrk3 | Ever diagnosed with a stroke | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ASTHMA3 | asthma3 | Ever told had asthma | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ASTHNOW | asthnow | Still have asthma | float64 → category | 4 | 87.15 → 87.15 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CHCSCNCR | chcscncr | (ever told) you had skin cancer? | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHCOCNCR | chcocncr | (ever told) you had any other types of cancer? | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHCCOPD | chccopd | (ever told) you have (copd) chronic obstructive pulmonary disease, emphysema or chronic bronchitis? | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| HAVARTH3 | havarth3 | Told have arthritis | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ADDEPEV2 | addepev2 | Ever told you had a depressive disorder | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHCKIDNY | chckidny | (ever told) you have kidney disease? | float64 → category | 4 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHCVISON | chcvison | Ever told you have vision or eye problems? | float64 → category | 5 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| DIABETE3 | diabete3 | (ever told) you have diabetes | float64 → category | 6 | 0.22 → 0.22 | Повторяющиеся коды, группировка после сверки кодов CDC |
| SMOKE100 | smoke100 | Smoked at least 100 cigarettes | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| SMOKDAY2 | smokday2 | Frequency of days now smoking | float64 → category | 5 | 54.02 → 54.02 | Повторяющиеся коды, группировка после сверки кодов CDC |
| STOPSMK2 | stopsmk2 | Stopped smoking in past 12 months | float64 → category | 4 | 83.27 → 83.27 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| LASTSMK2 | lastsmk2 | Interval since last smoked | float64 → category | 10 | 70.81 → 70.81 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| USENOW3 | usenow3 | Use of smokeless tobacco products | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| AGE | age | Возраст участника, лет | float64 → Int16 | 84 | 0.00 → 0.98 | Компактное целое; сохраняются пропуски |
| HISPANC2 | hispanc2 | Hispanic/latino | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| MRACE | mrace | Multiple race | str → string | 234 | 0.00 → 0.00 | Сохраняет лексическую запись и ведущие нули |
| ORACE2 | orace2 | Respondent race choice | float64 → category | 9 | 98.01 → 98.01 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VETERAN3 | veteran3 | Are you a veteran | float64 → category | 4 | 0.02 → 0.02 | Повторяющиеся коды, группировка после сверки кодов CDC |
| MARITAL | marital | Marital status | float64 → category | 7 | 0.04 → 0.04 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CHILDREN | children | Number of children in household | float64 → category | 26 | 0.12 → 0.12 | Повторяющиеся коды, группировка после сверки кодов CDC |
| EDUCA | educa | Education level | float64 → category | 7 | 0.07 → 0.07 | Повторяющиеся коды, группировка после сверки кодов CDC |
| EMPLOY | employ | Employment status | float64 → category | 9 | 0.09 → 0.09 | Повторяющиеся коды, группировка после сверки кодов CDC |
| INCOME2 | income2 | Income level | float64 → category | 10 | 0.20 → 0.20 | Повторяющиеся коды, группировка после сверки кодов CDC |
| WEIGHT2 | weight2 | Reported weight in pounds | float64 → Int16 | 529 | 0.17 → 4.24 | Компактное целое; сохраняются пропуски |
| HEIGHT3 | height3 | Reported height in feet and inches | float64 → Int16 | 147 | 0.19 → 1.39 | Компактное целое; сохраняются пропуски |
| CTYCODE1 | ctycode1 | County code | float64 → Int32 | 248 | 7.34 → 7.34 | Идентификатор или служебный код; нужен для ключей и трассировки |
| NUMHHOL2 | numhhol2 | Household telephones | float64 → category | 4 | 14.36 → 14.36 | Повторяющиеся коды, группировка после сверки кодов CDC |
| NUMPHON2 | numphon2 | Residential phones | float64 → category | 8 | 95.86 → 95.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CPDEMO1 | cpdemo1 | Do you have a cell phone for personal use? | float64 → category | 4 | 14.38 → 14.38 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CPDEMO2 | cpdemo2 | Do you share a cell phone for personal use? | float64 → category | 4 | 82.47 → 82.47 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CPDEMO3 | cpdemo3 | Do you usually share this cell phone? | float64 → category | 4 | 34.84 → 34.84 | Повторяющиеся коды, группировка после сверки кодов CDC |
| CPDEMO4 | cpdemo4 | What percent of all calls are received on your cell phone? | float64 → Int16 | 99 | 33.84 → 33.84 | Компактное целое; сохраняются пропуски |
| RENTHOM1 | renthom1 | Own or rent home | float64 → category | 5 | 0.44 → 0.44 | Повторяющиеся коды, группировка после сверки кодов CDC |
| SEX | sex | Пол по кодам анкеты | float64 → category | 2 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PREGNANT | pregnant | Pregnancy status | float64 → category | 4 | 83.88 → 83.88 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FRUITJU1 | fruitju1 | How many times did you drink 100% pure fruit juices? | float64 → Int16 | 130 | 2.85 → 2.85 | Компактное целое; сохраняются пропуски |
| FRUIT1 | fruit1 | How many times did you eat fruit? | float64 → Int16 | 138 | 3.04 → 3.04 | Компактное целое; сохраняются пропуски |
| FVBEANS | fvbeans | How many times did you eat beans or lentils? | float64 → Int16 | 110 | 3.24 → 3.24 | Компактное целое; сохраняются пропуски |
| FVGREEN | fvgreen | How many times did you eat dark green vegetables? | float64 → Int16 | 123 | 3.41 → 3.41 | Компактное целое; сохраняются пропуски |
| FVORANG | fvorang | How many times did you eat orange-colored vegetables? | float64 → Int16 | 102 | 3.54 → 3.54 | Компактное целое; сохраняются пропуски |
| VEGETAB1 | vegetab1 | How many times did you eat other vegetables? | float64 → Int16 | 140 | 3.71 → 3.71 | Компактное целое; сохраняются пропуски |
| EXERANY2 | exerany2 | Exercise in past 30 days | float64 → category | 4 | 4.09 → 4.09 | Повторяющиеся коды, группировка после сверки кодов CDC |
| EXRACT01 | exract01 | Type of physical activity | float64 → Int16 | 72 | 30.30 → 30.30 | Компактное целое; сохраняются пропуски |
| EXEROFT1 | exeroft1 | How many times walking, running, jogging, or swimming | float64 → Int16 | 128 | 30.75 → 30.75 | Компактное целое; сохраняются пропуски |
| EXERHMM1 | exerhmm1 | Minutes or hours walking, running, jogging, or swimming | float64 → Int16 | 228 | 30.82 → 30.82 | Компактное целое; сохраняются пропуски |
| EXRACT02 | exract02 | Other type of physical activity giving most exercise during past month | float64 → Int16 | 72 | 30.91 → 30.91 | Компактное целое; сохраняются пропуски |
| EXEROFT2 | exeroft2 | How many times walking, running, jogging, or swimming | float64 → Int16 | 117 | 57.33 → 57.33 | Компактное целое; сохраняются пропуски |
| EXERHMM2 | exerhmm2 | Minutes or hours walking, running, jogging, or swimming | float64 → Int16 | 201 | 57.36 → 57.36 | Компактное целое; сохраняются пропуски |
| STRENGTH | strength | How many times did you do physical activities or exercises to strengthen your muscles? | float64 → Int16 | 113 | 4.59 → 4.59 | Компактное целое; сохраняются пропуски |
| QLACTLM2 | qlactlm2 | Activity limitation due to health problems | float64 → category | 4 | 4.85 → 4.85 | Повторяющиеся коды, группировка после сверки кодов CDC |
| USEEQUIP | useequip | Health problems requiring special equipment | float64 → category | 4 | 4.91 → 4.91 | Повторяющиеся коды, группировка после сверки кодов CDC |
| LMTJOIN3 | lmtjoin3 | Limited because of joint symptoms | float64 → category | 4 | 68.24 → 68.24 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ARTHDIS2 | arthdis2 | Does arthritis affect whether you work | float64 → category | 4 | 68.26 → 68.26 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ARTHSOCL | arthsocl | Social activities limited because of joint symptoms | float64 → category | 5 | 68.30 → 68.30 | Повторяющиеся коды, группировка после сверки кодов CDC |
| JOINPAIN | joinpain | How bad was joint pain | float64 → float64 | 13 | 68.36 → 68.36 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| SEATBELT | seatbelt | How often use seatbelts in car? | float64 → category | 8 | 5.15 → 5.15 | Повторяющиеся коды, группировка после сверки кодов CDC |
| FLUSHOT5 | flushot5 | Seasonal flu shot/spray past 12 mos | float64 → category | 4 | 5.34 → 5.34 | Повторяющиеся коды, группировка после сверки кодов CDC |
| FLSHTMY2 | flshtmy2 | When received most recent seasonal flu shot/spray | float64 → Int32 | 28 | 57.41 → 57.41 | Целое в 32-битном диапазоне; сохраняются пропуски |
| IMFVPLAC | imfvplac | Where did you get your last flu shot/vaccine? | float64 → category | 13 | 57.46 → 57.46 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PNEUVAC3 | pneuvac3 | Pneumonia shot ever | float64 → category | 4 | 5.44 → 5.44 | Повторяющиеся коды, группировка после сверки кодов CDC |
| ALCDAY5 | alcday5 | Days in past 30 had alcoholic beverage | float64 → Int16 | 47 | 5.50 → 5.50 | Компактное целое; сохраняются пропуски |
| AVEDRNK2 | avedrnk2 | Avg alcoholic drinks per day in past 30 | float64 → Int16 | 50 | 52.14 → 52.14 | Компактное целое; сохраняются пропуски |
| DRNK3GE5 | drnk3ge5 | Binge drinking | float64 → Int16 | 46 | 52.17 → 52.17 | Компактное целое; сохраняются пропуски |
| MAXDRNKS | maxdrnks | Most drinks on single occasion past 30 days | float64 → Int16 | 67 | 52.21 → 52.21 | Компактное целое; сохраняются пропуски |
| HIVTST6 | hivtst6 | Ever tested hiv | float64 → category | 4 | 6.95 → 6.95 | Повторяющиеся коды, группировка после сверки кодов CDC |
| HIVTSTD3 | hivtstd3 | Month and year of last hiv test | float64 → Int32 | 408 | 73.71 → 73.71 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HIVRISK3 | hivrisk3 | Do any high risk situations apply | float64 → category | 4 | 7.96 → 7.96 | Повторяющиеся коды, группировка после сверки кодов CDC |
| PDIABTST | pdiabtst | Had a test for high blood sugar in past three years | float64 → category | 4 | 75.63 → 75.63 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PREDIAB1 | prediab1 | Ever been told you have pre-diabetes or borderline diabetes | float64 → category | 5 | 75.63 → 75.63 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| DIABAGE2 | diabage2 | Age when told diabetic | float64 → Int16 | 94 | 97.10 → 97.10 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| INSULIN | insulin | Now taking insulin | float64 → category | 3 | 97.10 → 97.10 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BLDSUGAR | bldsugar | How often check blood for glucose | float64 → Int16 | 63 | 97.10 → 97.10 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FEETCHK2 | feetchk2 | How often check feet for sores or irritations | float64 → Int16 | 60 | 97.10 → 97.10 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| DOCTDIAB | doctdiab | Times seen health professional for diabetes | float64 → Int16 | 42 | 97.11 → 97.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CHKHEMO3 | chkhemo3 | Times checked for glycosylated hemoglobin | float64 → category | 34 | 97.11 → 97.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FEETCHK | feetchk | Times feet check for sores/irritations | float64 → category | 36 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| EYEEXAM | eyeexam | Last eye exam where pupils were dilated | float64 → category | 7 | 97.11 → 97.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| DIABEYE | diabeye | Ever told diabetes has affected eyes | float64 → category | 4 | 97.11 → 97.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| DIABEDU | diabedu | Ever taken class in managing diabetes | float64 → category | 4 | 97.11 → 97.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PAINACT2 | painact2 | How many days hard to do usual activities in past 30 days | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| QLMENTL2 | qlmentl2 | How many days depressed in past 30 days | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| QLSTRES2 | qlstres2 | How many days felt anxious in past 30 days | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| QLHLTH2 | qlhlth2 | How many days full of energy in past 30 days | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SSBSUGAR | ssbsugar | How often do you drink regular soda or pop? | float64 → Int16 | 62 | 94.87 → 94.87 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SSBFRUIT | ssbfruit | How often do you drink sweetened fruit drinks? | float64 → Int16 | 61 | 94.87 → 94.87 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SSBCALRI | ssbcalri | How often does calorie information help you decide what to order? | float64 → category | 10 | 94.88 → 94.88 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PFPPREPR | pfpprepr | Talked with you about ways to prepare for a healthy pregnancy/baby? | float64 → category | 4 | 99.33 → 99.33 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PFPPRGNT | pfpprgnt | Have you ever been pregnant? | float64 → category | 4 | 99.33 → 99.33 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PFPPRVNT | pfpprvnt | Did you do anything to keep from getting pregnant? | float64 → category | 6 | 99.33 → 99.33 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| TYPCNTR6 | typcntr6 | What did you do to keep you from getting pregnant? | float64 → category | 20 | 99.69 → 99.69 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| NOBCUSE4 | nobcuse4 | What was main reason for not doing anything to keep you from getting pregnant? | float64 → category | 20 | 99.70 → 99.70 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FPCHLDF2 | fpchldf2 | How do you feel about having a child now or sometime in the future? | float64 → category | 7 | 99.50 → 99.50 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PFPVITMN | pfpvitmn | How often do you take a multivitamin, a prenatal vitamin, or a folic acid vitamin? | float64 → category | 6 | 99.50 → 99.50 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VIDFCLT3 | vidfclt3 | Difficulty recognizing friend across street | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIREDIF3 | viredif3 | Difficulty reading typed text | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIPRFVS3 | viprfvs3 | Last time visited eye care provider | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VINOCRE3 | vinocre3 | Reason did not use eye doc past 12 mos | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIEYEXM3 | vieyexm3 | When last eyexam | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIINSUR3 | viinsur3 | Eye care health insurance | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VICTRCT3 | victrct3 | Hlth care pro said now have cataracts | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIGLUMA3 | vigluma3 | Hlth care pro ever said have glaucoma | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VIMACDG3 | vimacdg3 | Hlth care pro ever said have macular degeneration | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| QLREST2 | qlrest2 | How many days did you get enough sleep in past 30 days | float64 → category | 32 | 95.43 → 95.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SLEPTIME | sleptime | How much time do you sleep | float64 → Int16 | 21 | 95.43 → 95.58 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SLEPSNOR | slepsnor | Do you snore? | float64 → category | 4 | 95.43 → 95.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SLEPDAY | slepday | Number of days in past thirty fell asleep during the day | float64 → category | 32 | 95.44 → 95.44 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SLEPDRIV | slepdriv | Number of days in past thirty fell asleep while driving | float64 → category | 6 | 95.44 → 95.44 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| WRKHCF1 | wrkhcf1 | Do you currently volunteer or work in a hospital, medical clinic, doctor´s office, dentist´s office, nursing home or some other health-care facility? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| DIRCONT1 | dircont1 | Do you provide direct patient care as part of your routine work? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| DRHPAD1 | drhpad1 | Has a doctor, nurse, or other health professional ever said that you have…problem caused by a chronic illness or by medicines; taken for a chronic illness? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HAREHAB1 | harehab1 | Outpatient rehab after heart attack hosp stay | float64 → category | 4 | 99.50 → 99.50 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STREHAB1 | strehab1 | Outpatient rehab after hosp stay for stroke | float64 → category | 4 | 99.63 → 99.63 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CVDASPRN | cvdasprn | Take aspirin daily or every other day | float64 → category | 4 | 91.28 → 91.28 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASPUNSAF | aspunsaf | Health makes taking aspirin unsafe | float64 → category | 5 | 94.27 → 94.27 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPEATHBT | bpeathbt | Change eating habits for bp? | float64 → category | 4 | 93.85 → 93.85 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPSALT | bpsalt | Reduce salt intake to lower bp? | float64 → category | 5 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPALCHOL | bpalchol | Reduce alcohol use for bp? | float64 → category | 5 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPEXER | bpexer | Exercising to lower bp? | float64 → category | 4 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPEATADV | bpeatadv | Hlth care pro ever advised change in eating habits to reduce bp | float64 → category | 4 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPSLTADV | bpsltadv | Hlth care pro ever advised using less salt to reduce bp | float64 → category | 5 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPALCADV | bpalcadv | Hlth care pro ever advised reduced alcohol use to reduce bp | float64 → category | 5 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPEXRADV | bpexradv | Hlth care pro ever advised exercise to reduce bp | float64 → category | 4 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPMEDADV | bpmedadv | Hlth care pro ever advised meds to reduce bp | float64 → category | 4 | 93.86 → 93.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BPHI2MR | bphi2mr | Told had high bp during 2+ visits to hlth care pro? | float64 → category | 6 | 93.87 → 93.87 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP1 | hasymp1 | Heart attack symptoms - jaw/back/neck pain | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP2 | hasymp2 | Heart attack symptoms - weak/light-headed/faint | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP3 | hasymp3 | Heart attack symptoms - chest pain/discomfort | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP4 | hasymp4 | Heart attack symptoms - vision problems | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP5 | hasymp5 | Heart attack symptoms - pain or discomfort in arms/shoulder | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HASYMP6 | hasymp6 | Heart attack symptoms - shortness of breath | float64 → category | 4 | 95.25 → 95.25 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP1 | strsymp1 | Stroke symptoms - confusion/trouble speaking | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP2 | strsymp2 | Stroke symptoms - numbness or weakness of face/arm/leg | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP3 | strsymp3 | Stroke symptoms - vision problems | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP4 | strsymp4 | Stroke symptoms - chest pain/discomfort | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP5 | strsymp5 | Stroke symptoms - trouble walking/dizziness/loss of balance | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| STRSYMP6 | strsymp6 | Stroke symptoms - severe headache | float64 → category | 4 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FIRSTAID | firstaid | First aid for heart attack and stroke | float64 → category | 7 | 95.26 → 95.26 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HADMAM | hadmam | Have you ever had a mammogram | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HOWLONG | howlong | How long since last mammogram | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| PROFEXAM | profexam | Ever had breast physical exam by doctor | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| LENGEXAM | lengexam | How long since last breast physical exam | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HADPAP2 | hadpap2 | Ever had a pap test | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| LASTPAP2 | lastpap2 | How long since last pap test | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HADHYST2 | hadhyst2 | Had hysterectomy | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| PCPSAREC | pcpsarec | Has a doctor ever recommended that you have a psa test? | float64 → category | 4 | 99.51 → 99.51 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PSATEST1 | psatest1 | Ever had psa test | float64 → category | 4 | 99.51 → 99.51 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PSATIME | psatime | Time since last psa test | float64 → category | 7 | 99.73 → 99.73 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PCPSARSN | pcpsarsn | What was the main reason you had this psa test? | float64 → category | 5 | 99.73 → 99.73 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PCPSAADV | pcpsaadv | Did doctor ever talk about the advantages of the psa test? | float64 → category | 4 | 99.73 → 99.73 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PCPSADIS | pcpsadis | Did doctor ever talk about the disadvantages of the psa test? | float64 → category | 4 | 99.73 → 99.73 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PCPSADEC | pcpsadec | Why was psa test done? | float64 → category | 6 | 99.73 → 99.73 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PROSTATE | prostate | Ever told you had prostate cancer | float64 → category | 4 | 99.51 → 99.51 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| BLDSTOOL | bldstool | Ever had blood stool test using home kit | float64 → category | 4 | 99.03 → 99.03 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| LSTBLDS3 | lstblds3 | Time since last blood stool test | float64 → category | 6 | 99.53 → 99.53 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HADSIGM3 | hadsigm3 | Ever had sigmoidoscopy/colonoscopy | float64 → category | 4 | 99.03 → 99.03 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HADSGCO1 | hadsgco1 | Was last test a sigmoidoscopy or colonoscopy | float64 → category | 4 | 99.39 → 99.39 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| LASTSIG3 | lastsig3 | Time since last sigmoidoscopy/colonoscopy | float64 → category | 8 | 99.39 → 99.39 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCQUITL | smcquitl | Are you aware of any telephone quitline services to help you quit smoking? | float64 → category | 4 | 98.85 → 98.85 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCTRYQT | smctryqt | Are trying to quit smoking for good? | float64 → category | 4 | 99.97 → 99.97 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCCALQT | smccalqt | Did you call a telephone quitline to help you quit smoking? | float64 → category | 2 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCPROGQ | smcprogq | Did you use a program to help you quit smoking? | float64 → category | 3 | 99.88 → 99.88 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCCNSLQ | smccnslq | Did you receive one-on-one counseling to help you quit smoking? | float64 → category | 3 | 99.88 → 99.88 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCMEDQT | smcmedqt | Did you use any medications to help you quit smoking? | float64 → category | 3 | 99.88 → 99.88 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCTIMEQ | smctimeq | Time frame for quitting smoking? | float64 → category | 4 | 99.81 → 99.81 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SMCPLANQ | smcplanq | Do you plan to quit smoking cigarettes for good… | float64 → category | 7 | 99.94 → 99.94 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SHSNWRK1 | shsnwrk1 | How many days did you breathe smoke at your workplace? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSNHOM1 | shsnhom1 | How many days did someone else smoke in your home? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSRIDEV | shsridev | How many days did you ride in a vehicle where someone was smoking tobacco? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSINPUB | shsinpub | On how many days did you breathe in an indoor public place? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSHOMES | shshomes | Where is smoking allowed inside your home? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSVHICL | shsvhicl | Is smoking allowed in family vehicles? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| SHSALOW1 | shsalow1 | Should smoking be allowed in workplace? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| ASTHMAGE | asthmage | Age at asthma diagnosis | float64 → Int16 | 67 | 99.89 → 99.89 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASATTACK | asattack | Asthma during past 12 months | float64 → category | 4 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASERVIST | aservist | Emergency asthma care during past 12 months | float64 → category | 9 | 99.97 → 99.97 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASDRVIST | asdrvist | Urgent asthma treatment during past 12 months | float64 → category | 13 | 99.97 → 99.97 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASRCHKUP | asrchkup | Routine asthma care during past 12 months | float64 → category | 15 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASACTLIM | asactlim | Activities limited due to asthma during past 12 months | float64 → category | 23 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASYMPTOM | asymptom | Asthma symptoms during past 30 days | float64 → category | 8 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASNOSLEP | asnoslep | Sleep difficulty due to asthma during past 30 days | float64 → category | 8 | 99.94 → 99.94 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASTHMED3 | asthmed3 | Days used prescribed preventative asthma med in past 30 days | float64 → category | 6 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ASINHALR | asinhalr | Times used asthma inhaler during an attack in past 30 days | float64 → category | 9 | 99.92 → 99.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ARTTODAY | arttoday | What can you do because of arthritis or joint symptoms | float64 → category | 6 | 96.89 → 96.89 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ARTHWGT | arthwgt | Dr. suggest lose weight for arthritis or joint symptoms | float64 → category | 4 | 96.89 → 96.89 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ARTHEXER | arthexer | Dr. suggest use of physical activity or exercise for arthritis or joint symptoms | float64 → category | 4 | 96.89 → 96.89 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ARTHEDU | arthedu | Ever taken class in managing arthritis or joint symptoms | float64 → category | 4 | 96.90 → 96.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| TNSARCV | tnsarcv | Received tetanus shot in the past 10 years? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| TNSARCNT | tnsarcnt | Was most recent tetanus shot in 2005 or later? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| TNSASHT1 | tnsasht1 | Did tetanus shot included the pertussis vaccine? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HPVADVC2 | hpvadvc2 | Ever had the hpv vaccination? | float64 → category | 5 | 98.92 → 98.92 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| HPVADSHT | hpvadsht | Number of hpv shots received | float64 → category | 5 | 99.94 → 99.94 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SHINGLE1 | shingle1 | Have you had shingles vaccine? | float64 → category | 4 | 98.64 → 98.64 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| COPDTEST | copdtest | Ever had a breathing test to diagnose your copd? | float64 → category | 4 | 98.86 → 98.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| COPDQOL | copdqol | Does shortness of breath affect quality of life? | float64 → category | 4 | 98.86 → 98.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| COPDDOC | copddoc | Have you seen doctor about shortness of breath? | float64 → category | 4 | 98.86 → 98.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| COPDHOSP | copdhosp | Been to e.r. or hospital because of copd? | float64 → category | 4 | 98.86 → 98.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| COPDMEDS | copdmeds | How many medications do you take for copd? | float64 → category | 25 | 98.86 → 98.86 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| GPWELPR3 | gpwelpr3 | Household prepared to handle large-scale disaster or emergency | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GP3DYWTR | gp3dywtr | Does your household have a 3-day supply of water for everyone who lives there? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GP3DYFD1 | gp3dyfd1 | Does your household have a 3-day supply of non-perishable food for everyone who lives there? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GP3DYPRS | gp3dyprs | Does your household have a 3-day supply of prescription medication for each person who takes prescribed medicines? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPBATRAD | gpbatrad | Does your household have a working battery operated radio and working batteries for your use if the electricity is out? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPFLSLIT | gpflslit | Does your household have a working flashlight and working batteries for your use if the electricity is out? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPEMRCM1 | gpemrcm1 | In a large-scale disaster or emergency, what would be your main method of communicating with relatives and friends? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPEMRIN1 | gpemrin1 | What would be your main method of getting information from authorities in a large-scale disaster or emergency? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPVACPL1 | gpvacpl1 | Does your household have a disaster evacuation plan? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPMNDEVC | gpmndevc | If public authorities announced mandatory evacuation from your community due to a large-scale disaster or emergency, would you evacuate? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| GPNOTEV1 | gpnotev1 | What would be the main reason why you might not evacuate if asked to do so? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| VHCOMBAT | vhcombat | Ever serve in a combat or war zone? | float64 → category | 4 | 99.57 → 99.57 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VHDRPTSD | vhdrptsd | Doctor diagnosed depression, anxiety, or post traumatic stress disorder (ptsd)? | float64 → category | 4 | 99.57 → 99.57 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VHDRTBI | vhdrtbi | Doctor diagnosed traumatic brain injury (tbi)? | float64 → category | 4 | 99.57 → 99.57 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VHCOUNSL | vhcounsl | Receive psychological or psychiatric counseling or treatment past 12 months? | float64 → category | 6 | 99.57 → 99.57 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VHTAKLIF | vhtaklif | Thought of taking your own life in the past 12 months? | float64 → category | 4 | 99.57 → 99.57 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| VHSUICID | vhsuicid | Attempt to commit suicide in past 12 months? | float64 → category | 5 | 99.98 → 99.98 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RRCLASS2 | rrclass2 | How do other people usually classify you in this country? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| RRCOGNT2 | rrcognt2 | How often do you think about your race? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| RRATWRK2 | rratwrk2 | How do you feel you were treated at work compared to people of other races in past 12 mo
nths? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| RRHCARE3 | rrhcare3 | When seeking health care past 12 months, was experience worse, same, better than people of other races? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| RRPHYSM2 | rrphysm2 | Times past 30 days felt physical symptoms because of treatment due to your race | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| RREMTSM2 | rremtsm2 | Times past 30 days felt emotionally upset because of treatment due to your race | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| ADPLEASR | adpleasr | Days had little pleasure doing things | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADDOWN | addown | Days felt down, depressed or hopeless | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADSLEEP | adsleep | Days had trouble with sleep | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADENERGY | adenergy | Days were tired or had little energy | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADEAT1 | adeat1 | Days ate too little or too much | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADFAIL | adfail | Days felt like failure or let family down | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADTHINK | adthink | Days had trouble concentrating | float64 → category | 17 | 97.13 → 97.13 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADMOVE | admove | Days talked to move slower or faster than usual | float64 → category | 17 | 97.14 → 97.14 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| MISTMNT | mistmnt | Receiving medicine or treatment from health pro for emotional problem | float64 → category | 4 | 97.14 → 97.14 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADANXEV | adanxev | Ever told you had an anxiety disorder | float64 → category | 4 | 97.14 → 97.14 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIMEMLOS | cimemlos | Have you experienced confusion or memory loss that is happening more often or is getting worse? | float64 → category | 4 | 91.03 → 91.03 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CINOADLT | cinoadlt | How many adults in your household experienced confusion or memory loss that is happening more often or is getting worse during the past 12 months? | float64 → category | 9 | 94.17 → 94.17 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIRBIAGE | cirbiage | Of these people, how old is this person? | float64 → category | 10 | 99.60 → 99.60 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIHOWOFT | cihowoft | Given up household activities or chores you/they used to do, because of confusion or memory loss that is happening more often or is getting worse? | float64 → category | 7 | 98.90 → 98.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIASSIST | ciassist | As a result of person’s confusion or memory loss, in which areas do you;” need the most assistance? | float64 → category | 8 | 98.90 → 98.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIINTFER | ciintfer | How often has confusion or memory loss interfered with ability to work, volunteer, or engage in social activities? | float64 → category | 7 | 98.90 → 98.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIFAMCAR | cifamcar | How often has a family member or friend provided any care or assistance because of confusion or memory loss? | float64 → category | 7 | 98.90 → 98.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIHCPROF | cihcprof | Discussed with a health care professional, increases in confusion or memory loss? | float64 → category | 4 | 98.90 → 98.90 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIMEDS | cimeds | Received treatment such as therapy or medications for confusion or memory loss? | float64 → category | 3 | 99.64 → 99.64 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CIDIAGAZ | cidiagaz | Has a health care professional ever said it was alzheimer’s disease or some other form of dementia? | float64 → category | 5 | 99.64 → 99.64 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTMONY | scntmony | Times past 12 months worried/stressed about having enough money to pay your rent/mortgage? | float64 → category | 8 | 92.35 → 92.35 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTMEAL | scntmeal | Times past 12 months worried/stressed about having enough money to buy nutritious meals? | float64 → category | 8 | 92.00 → 92.00 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTPAID | scntpaid | How are you generally paid for the work you do | float64 → category | 6 | 95.77 → 95.77 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTWRK1 | scntwrk1 | How many hours per week do you work | float64 → Int16 | 92 | 95.77 → 95.77 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTLPAD | scntlpad | How were you generally paid for the work you did | float64 → category | 6 | 97.44 → 97.44 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| SCNTLWK1 | scntlwk1 | How many hours per week did you work | float64 → Int16 | 90 | 96.24 → 96.24 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| WHRTST9 | whrtst9 | Location of last hiv test | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| HIVRDTS2 | hivrdts2 | Was your last hiv test a rapid test? | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| EMTSUPRT | emtsuprt | How often get emotional support needed | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| LSATISFY | lsatisfy | Satisfaction with life | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
| ACEDEPRS | acedeprs | Live with anyone depressed, mentally ill, or suicidal? | float64 → category | 4 | 90.42 → 90.42 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEDRINK | acedrink | Live with a problem drinker/alcoholic? | float64 → category | 4 | 90.42 → 90.42 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEDRUGS | acedrugs | Live with anyone who used illegal drugs or abused prescriptions? | float64 → category | 4 | 90.42 → 90.42 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEPRISN | aceprisn | Live with anyone who served time in prison or jail? | float64 → category | 4 | 90.42 → 90.42 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEDIVRC | acedivrc | Were your parents divorced/seperated? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEPUNCH | acepunch | How often did your parents beat each other up? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEHURT | acehurt | How often did a parent physically hurt you in any way? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACESWEAR | aceswear | How often did a parent swear at you? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACETOUCH | acetouch | How often did anyone ever touch you sexually? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACETTHEM | acetthem | How often did anyone make you touch them sexually? | float64 → category | 5 | 90.43 → 90.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ACEHVSEX | acehvsex | How often did anyone ever force you to have sex? | float64 → category | 5 | 90.44 → 90.44 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCSBIRTH | rcsbirth | Birth date of child | str → string | 279 | 0.00 → 92.10 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCSGENDR | rcsgendr | Gender of child | float64 → category | 3 | 92.11 → 92.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCHISLAT | rchislat | Ethnicity of child | float64 → category | 4 | 92.11 → 92.11 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCSRACE | rcsrace | Race of child (multiple possible) | str → string | 163 | 0.00 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCSBRACE | rcsbrace | Race of child | float64 → category | 8 | 99.53 → 99.53 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCSRLTN2 | rcsrltn2 | Relationship to child | float64 → category | 8 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CASTHDX2 | casthdx2 | Hlth pro ever said child has asthma | float64 → category | 4 | 92.43 → 92.43 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CASTHNO2 | casthno2 | Child still have asthma? | float64 → category | 4 | 98.96 → 98.96 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| FLUSHCH2 | flushch2 | Had seasonal flu shot past 12 mos | float64 → category | 4 | 98.51 → 98.51 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RCVFVCH4 | rcvfvch4 | Date child rcvd most recent seasonal flu vaccine(mmyyyy) | str → string | 33 | 0.00 → 99.35 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CHIMRCVE | chimrcve | At what did [he/she] get [his/her] last seasonal flu vaccine? | float64 → category | 13 | 99.35 → 99.35 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CALLBACK | callback | Asthma follow-up call back request | float64 → category | 4 | 90.94 → 90.94 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| ADLTCHLD | adltchld | Which household member was selected to be the focus of the callback. | float64 → float64 | 5 | 61.58 → 61.58 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| CTELNUM1 | ctelnum1 | Correct phone number? | float64 → Int32 | 3 | 85.93 → 85.93 | Идентификатор или служебный код; нужен для ключей и трассировки |
| CELLFON2 | cellfon2 | Is this a cellular telephone? | float64 → category | 1 | 85.93 → 85.93 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CADULT | cadult | Are you 18 years of age or older? | float64 → category | 2 | 85.93 → 85.93 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PVTRESD2 | pvtresd2 | Do you live in a private residence? | float64 → category | 3 | 85.93 → 85.93 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CSTATE | cstate | Are you a resident of [state]? | float64 → float64 | 3 | 85.93 → 85.93 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| RSPSTATE | rspstate | In what state do you live? | float64 → Int16 | 54 | 98.96 → 98.96 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| LANDLINE | landline | Do you also have a landline telephone? | float64 → category | 2 | 85.93 → 85.93 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| PCTCELL | pctcell | What percent of your calls are received on your cell phone? | float64 → Int16 | 49 | 99.49 → 99.49 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| QSTVER | qstver | Questionnaire version identifier | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| QSTLANG | qstlang | Language identifier | float64 → category | 4 | 0.04 → 0.04 | Повторяющиеся коды, группировка после сверки кодов CDC |
| MSCODE | mscode | Metropolitan status code | float64 → Int32 | 5 | 15.28 → 15.28 | Идентификатор или служебный код; нужен для ключей и трассировки |
| _STSTR | ststr | Sample design stratification variable | float64 → Int32 | 1220 | 0.00 → 0.00 | Идентификатор или служебный код; нужен для ключей и трассировки |
| _STRWT | strwt | Stratum weight | float64 → float64 | 1219 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _RAW | raw | Raw weighting factor | float64 → float64 | 33 | 14.07 → 14.07 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _WT2 | wt2 | Design weight | float64 → float64 | 7693 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _RAWRAKE | rawrake | Raw weighting factor used in raking | float64 → float64 | 12 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _WT2RAKE | wt2rake | Design weight used in raking | float64 → float64 | 7275 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _REGION | region | Region | float64 → category | 20 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _IMPAGE | impage | Age value used to determine age groups | float64 → Int16 | 82 | 0.00 → 0.00 | Компактное целое; сохраняются пропуски |
| _IMPRACE | imprace | Imputed race/ethnicity value | float64 → category | 6 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _IMPNPH | impnph | Imputed number of phones | float64 → category | 6 | 14.07 → 14.07 | Повторяющиеся коды, группировка после сверки кодов CDC |
| O_STATE | o_state | Original state that collected the cell phone data | float64 → Int16 | 53 | 0.00 → 0.00 | Компактное целое; сохраняются пропуски |
| CRACEASC | craceasc | Коды расовой принадлежности ребёнка в отсортированном порядке | float64 → Int16 | 61 | 83.68 → 83.68 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CRACE | crace | Расовая группа ребёнка, расчётный код | float64 → category | 9 | 83.68 → 83.68 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _RAWCH | rawch | Исходный выборочный вес детской анкеты | float64 → float64 | 7 | 83.68 → 83.68 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _WT2CH | wt2ch | Вес детской анкеты с поправкой на схему выборки | float64 → float64 | 3036 | 83.68 → 83.68 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| CHILDAGE | childage | Child age | float64 → float64 | 253 | 83.48 → 83.48 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLCPM01 | clcpm01 | Child combined land-line and cell-phone first margin (age-gender) | float64 → category | 8 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLCPM02 | clcpm02 | Child combined land-line and cell-phone second margin (race/ethnicity) | float64 → category | 5 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLCPM03 | clcpm03 | Child combined land-line and cell-phone third margin (gender-race/ethnicity) | float64 → category | 6 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLCPM04 | clcpm04 | Child combined land-line and cell-phone fourth margin (age-race/ethnicity) | float64 → category | 7 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLCPM05 | clcpm05 | Child combined land-line and cell-phone fifth margin (telephone source) | float64 → category | 3 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _CLLCPWT | cllcpwt | Final child weight: land-line and cell-phone data | float64 → float64 | 11643 | 92.12 → 92.12 | Высокая доля пропусков; анализировать в охваченной подвыборке |
| _LLCPM01 | llcpm01 | Combined land-line and cell-phone first margin (age-gender) | float64 → category | 14 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM02 | llcpm02 | Combined land-line and cell-phone second margin (race/ethnicity) | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM03 | llcpm03 | Combined land-line and cell-phone third margin (education) | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM04 | llcpm04 | Combined land-line and cell-phone fourth margin (marital status) | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM05 | llcpm05 | Combined land-line and cell-phone fifth margin (home ownership) | float64 → category | 2 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM06 | llcpm06 | Combined land-line and cell-phone sixth margin (gender-race/ethnicity) | float64 → category | 10 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM07 | llcpm07 | Combined land-line and cell-phone seventh margin (age-race/ethnicity) | float64 → category | 14 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM08 | llcpm08 | Combined land-line and cell-phone eighth margin (telephone source) | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM09 | llcpm09 | Combined land-line and cell-phone ninth margin (regions) | float64 → category | 20 | 40.26 → 40.26 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM10 | llcpm10 | Combined land-line and cell-phone tenth margin (regions-age) | float64 → Int16 | 120 | 40.26 → 40.26 | Компактное целое; сохраняются пропуски |
| _LLCPM11 | llcpm11 | Combined land-line and cell-phone eleventh margin (regions-gender) | float64 → category | 40 | 40.26 → 40.26 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LLCPM12 | llcpm12 | Combined land-line and cell-phone twelfth margin (regions-race/ethnicity) | float64 → Int16 | 60 | 40.26 → 40.26 | Компактное целое; сохраняются пропуски |
| _LLCPWT | llcpwt | Итоговый выборочный вес взрослой анкеты | float64 → float64 | 263325 | 0.00 → 0.00 | Измеренная или весовая величина; сохраняется точность |
| _RFHLTH | rfhlth | Adults with good or better health | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _HCVU651 | hcvu651 | Respondents aged 18-64 with health care coverage | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFHYPE5 | rfhype5 | High blood pressure calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _CHOLCHK | calc_cholchk | Cholesterol checked calculated variable | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFCHOL | rfchol | High cholesterol calculated variable | float64 → category | 3 | 13.96 → 13.96 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _LTASTH1 | ltasth1 | Lifetime asthma calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _CASTHM1 | casthm1 | Current asthma calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _ASTHMS1 | asthms1 | Computed asthma status | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _DRDXAR1 | drdxar1 | Respondents diagnosed with arthritis | float64 → category | 2 | 0.87 → 0.87 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _SMOKER3 | smoker3 | Computed smoking status | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFSMOK3 | rfsmok3 | Current smoking calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| MRACEORG | mraceorg | Mrace with trailing 7,8,9s removed calculated variable | str → string | 204 | 0.00 → 0.03 | Сохраняет лексическую запись и ведущие нули |
| MRACEASC | mraceasc | Mraceorg with responses in ascending order calculated variable | float64 → Int32 | 68 | 0.03 → 0.03 | Целое в 32-битном диапазоне; сохраняются пропуски |
| _PRACE | prace | Computed preferred race | float64 → category | 10 | 0.04 → 0.04 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _MRACE | calc_mrace | Computed non-hispanic race including multiracial | float64 → category | 9 | 0.03 → 0.03 | Повторяющиеся коды, группировка после сверки кодов CDC |
| RACE2 | race2 | Computed race-ethnicity grouping | float64 → category | 9 | 0.02 → 0.02 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RACEG2 | raceg2 | Computed non-hispanic whites/all others race categories race/ethnic group codes used in post-stratification. | float64 → category | 3 | 0.02 → 0.02 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RACEGR2 | racegr2 | Computed five level race/ethnicity category. | float64 → category | 6 | 0.02 → 0.02 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RACE_G | race_g | Computed race groups used for internet prevalence tables | float64 → category | 5 | 1.21 → 1.21 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _CNRACE | cnrace | Computed number of census race categories chosen | float64 → float64 | 6 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _CNRACEC | cnracec | Computed number of census race categories chosen, collapsed | float64 → category | 2 | 3.91 → 3.91 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _AGEG5YR | ageg5yr | Reported age in five-year age categories calculated variable | float64 → category | 14 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _AGE65YR | age65yr | Reported age in two age groups calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _AGE_G | age_g | Imputed age in six groups | float64 → category | 6 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| HTIN4 | htin4 | Computed height in inches | float64 → Int16 | 54 | 1.69 → 1.69 | Компактное целое; сохраняются пропуски |
| HTM4 | htm4 | Рост, м (в csv в см) | float64 → float64 | 101 | 1.39 → 1.39 | Измеренная или весовая величина; сохраняется точность |
| WTKG3 | wtkg3 | Масса тела, кг (в csv ×100) | float64 → float64 | 520 | 4.24 → 4.24 | Измеренная или весовая величина; сохраняется точность |
| _BMI5 | bmi5 | Индекс массы тела, кг/м² (в csv ×100) | float64 → float64 | 3638 | 5.46 → 5.46 | Измеренная или весовая величина; сохраняется точность |
| _BMI5CAT | bmi5cat | Computed body mass index categories | float64 → category | 4 | 5.46 → 5.46 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFBMI5 | rfbmi5 | Overweight or obese calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _CHLDCNT | chldcnt | Computed number of children in household | float64 → category | 7 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _EDUCAG | educag | Computed level of education completed categories | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _INCOMG | incomg | Computed income categories | float64 → category | 6 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| FTJUDA1_ | ftjuda1 | Computed fruit juice servings per day | float64 → float64 | 116 | 5.48 → 5.48 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| FRUTDA1_ | frutda1 | Computed fruit servings per day | float64 → float64 | 123 | 4.78 → 4.78 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| BEANDAY_ | beanday | Computed bean servings per day | float64 → float64 | 96 | 5.47 → 5.47 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| GRENDAY_ | grenday | Computed dark green vegetable servings per day | float64 → float64 | 109 | 4.97 → 4.97 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| ORNGDAY_ | orngday | Computed orange-colored vegetable servings per day | float64 → float64 | 88 | 5.23 → 5.23 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| VEGEDA1_ | vegeda1 | Computed vegetable servings per day | float64 → float64 | 125 | 5.66 → 5.66 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _MISFRTN | misfrtn | The number of missing fruit responses | float64 → float64 | 3 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _MISVEGN | misvegn | The number of missing vegetable responses | float64 → float64 | 5 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _FRTRESP | frtresp | Missing any fruit responses | float64 → float64 | 2 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _VEGRESP | vegresp | Missing any vegetable responses | float64 → float64 | 2 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _FRUTSUM | frutsum | Total fruits consumed per day | float64 → float64 | 533 | 3.73 → 3.73 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _VEGESUM | vegesum | Total vegetables consumed per day | float64 → float64 | 1057 | 3.96 → 3.96 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _FRT16 | frt16 | Reported consuming fruit >16/day | float64 → float64 | 2 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _VEG23 | veg23 | Reported consuming vegetables >23/day | float64 → float64 | 2 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _FRUITEX | fruitex | Fruit exclusion from analyses | float64 → float64 | 3 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _VEGETEX | vegetex | Vegetable exclusion from analyses | float64 → float64 | 3 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _TOTINDA | totinda | Leisure time physical activity calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| METVAL1_ | metval1 | Activity met value for first activity | float64 → float64 | 27 | 30.65 → 30.65 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| METVAL2_ | metval2 | Activity met value for second activity | float64 → float64 | 27 | 32.04 → 32.04 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| MAXVO2_ | maxvo2 | Estimated age-gender specific maximum oxygen consumption | float64 → float64 | 163 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| FC60_ | fc60 | Estimated functional capacity | float64 → float64 | 156 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| ACTINT1_ | actint1 | Estimated activity intensity for first activity | float64 → float64 | 3 | 31.27 → 31.27 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| ACTINT2_ | actint2 | Estimated activity intensity for second activity | float64 → float64 | 3 | 32.64 → 32.64 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PADUR1_ | padur1 | Minutes of first activity | float64 → Int16 | 222 | 32.07 → 32.07 | Компактное целое; сохраняются пропуски |
| PADUR2_ | padur2 | Minutes of second activity | float64 → Int16 | 197 | 58.19 → 58.19 | Компактное целое; сохраняются пропуски |
| PAFREQ1_ | pafreq1 | Physical activity frequency per week for first activity | float64 → float64 | 123 | 31.34 → 31.34 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAFREQ2_ | pafreq2 | Physical activity frequency per week for second activity | float64 → float64 | 112 | 57.75 → 57.75 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _MINACT1 | minact1 | Minutes of physical activity per week for first activity | float64 → float64 | 827 | 32.43 → 32.43 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _MINACT2 | minact2 | Minutes of physical activity per week for second activity | float64 → float64 | 674 | 33.12 → 33.12 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| STRFREQ_ | strfreq | Strength activity frequency per week | float64 → float64 | 108 | 5.69 → 5.69 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAMISS_ | pamiss | Missing physical activity data | float64 → float64 | 3 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAMIN1_ | pamin1 | Minutes of physical activity per week for first activity | float64 → float64 | 979 | 33.01 → 33.01 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAMIN2_ | pamin2 | Minutes of physical activity per week for second activity | float64 → float64 | 776 | 33.71 → 33.71 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAMIN_ | pamin | Minutes of total physical activity per week | float64 → float64 | 2948 | 31.72 → 31.72 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAVIGM1_ | pavigm1 | Minutes of vigorous physical activity per week for first activity | float64 → float64 | 623 | 32.07 → 32.07 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAVIGM2_ | pavigm2 | Minutes of vigorousphysical activity per week for second activity | float64 → float64 | 515 | 33.31 → 33.31 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| PAVIGMN_ | pavigmn | Minutes of total vigorous physical activity per week | float64 → float64 | 1596 | 31.46 → 31.46 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _PACAT | pacat | Physical activity categories | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PAINDEX | paindex | Physical activity index | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PA150R1 | pa150r1 | 150 minute physical activity calculated variable | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PA300R1 | pa300r1 | 300 minute physical activity calculated variable | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PA3002L | pa3002l | 300 minute physical activity 2-level calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PASTRNG | pastrng | Muscle strengthening recommendation | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PAREC | parec | Aerobic and strengthening guideline | float64 → category | 5 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PASTAER | pastaer | Aerobic and strengthening (2-level) | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFSEAT2 | rfseat2 | Always or nearly always wear seat belts | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFSEAT3 | rfseat3 | Always wear seat belts | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _FLSHOT5 | flshot5 | Flu shot calculated variable | float64 → category | 3 | 67.32 → 67.32 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _PNEUMO2 | pneumo2 | Pneumonia vaccination calculated variable | float64 → category | 3 | 67.32 → 67.32 | Повторяющиеся коды, группировка после сверки кодов CDC |
| DRNKANY5 | drnkany5 | Drink any alcoholic beverages in past 30 days | float64 → category | 4 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| DROCDY3_ | drocdy3 | Computed drink-occasions-per-day | float64 → float64 | 36 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _RFBING5 | rfbing5 | Binge drinking calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _DRNKDY4 | drnkdy4 | Computed number of drinks of alcohol beverages per day | float64 → float64 | 259 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _DRNKMO4 | drnkmo4 | Computed total number drinks a month | float64 → float64 | 246 | 0.00 → 0.00 | Непрерывная величина или поле без наблюдений; сохранена точность CSV |
| _RFDRHV4 | rfdrhv4 | Heavy alcohol consumption  calculated variable | float64 → category | 3 | 0.00 → 0.00 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFDRMN4 | rfdrmn4 | Adult men heavy alcohol consumption calculated variable | float64 → category | 3 | 60.75 → 60.75 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _RFDRWM4 | rfdrwm4 | Adult women heavy alcohol consumption calculated variable | float64 → category | 3 | 39.25 → 39.25 | Повторяющиеся коды, группировка после сверки кодов CDC |
| _AIDTST3 | aidtst3 | Ever been tested for hiv calculated variable | float64 → category | 3 | 6.95 → 6.95 | Повторяющиеся коды, группировка после сверки кодов CDC |
| HAVHPAD | havhpad | Сохраняются ли заболевания, перечисленные в модуле риска для медицинских работников | float64 → float64 | 0 | 100.00 → 100.00 | В выгрузке целиком пустое; непригодно для расчётов |
