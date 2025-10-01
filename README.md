# Алертинг о состоянии Airflow в Telegram

## О видео

🔥 Хочешь получать мгновенные уведомления о статусе своих ETL/ELT пайплайнов? В
этом [видео](https://youtu.be/Fv_tLVlcc3A) я покажу, как быстро и просто настроить систему алертов в Airflow — прямо в
Telegram! Забудь про сложную настройку SMTP и письма на почту: теперь твои пайплайны сами будут присылать сообщения о
своих успехах и ошибках.

Ссылки:
- Менторство/консультации по IT – https://korsak0v.notion.site/Data-Engineer-185c62fdf79345eb9da9928356884ea0
- TG канал – https://t.me/DataLikeQWERTY
- Instagram – https://www.instagram.com/i__korsakov/
- Habr – https://habr.com/ru/users/k0rsakov/publications/articles/

🔍 Что в ролике:

- 🚀 Пошаговая настройка уведомлений Airflow в Telegram
- ⚙️ Краткий обзор инфраструктуры на Docker
- 🤖 Разбор собственного TelegramOperator и CustomNotificationAirflow
- 📲 Примеры работы: fail, retry и success-алерты прямо в чате
- 💡 Как добавить переменные и ключи в Airflow
- 👨‍💻 Боевой вариант для реальных проектов — бери и используй!

🗂️ GitHub репозиторий с кодом: https://github.com/k0rsakov/pet_project_custom_notification_airflow

✉️ Заинтересован в обучении или есть вопросы? Пиши в
личку – https://korsak0v.notion.site/Data-Engineer-185c62fdf79345eb9da9928356884ea0

💡 В конце ролика — советы по интеграции уведомлений в свои проекты без лишних сложностей и затрат времени!

Таймкоды:
- 00:00 – Начало
- 00:10 – Что такое алертинг (нотификация)
- 01:47 – Почему был выбран Telegram (телеграм)
- 02:44 – Про инфраструктуру
- 03:59 – Разбор основного класса для отправки сообщений TelegramOperator
- 05:15 – Разбор второго класса для отправки сообщений CustomNotificationAirflow
- 06:45 – Разбор алерта о падении пайплайна
- 09:31 – Разбор алерта о повторном запуске пайплайна
- 10:55 – Разбор алерта о успешном выполнении пайплайна
- 12:25 – Разбор отправки алертов, когда владелец пайплайна в отпуске
- 13:53 – Подведение итогов

#airflow #telegram #etl #elt #dataengineering #python #алерты #уведомления #docker

## О проекте

### Настройка окружения для корректной работы Airflow

Airflow 2.10.4 у нас с Python3.12.8 (`>=3.12.8,<3.13`), поэтому виртуальное окружение необходимо создавать от
Python3.12:

```bash
python3.12 -m venv venv && \
source venv/bin/activate && \
pip install --upgrade pip && \
pip install poetry && \
poetry lock && \
poetry install
```

### Настройка Airflow через Docker

Мы используем Airflow, который собирается при помощи [Dockerfile](Dockerfile)
и [docker-compose.yaml](docker-compose.yaml).

Для запуска контейнера с Airflow, выполните команду:

```bash
docker-compose up -d
```

Веб-сервер Airflow запустится на хосте http://localhost:8080/, если не будет работать данный хост, то необходимо перейти
по хосту http://0.0.0.0:8080/.

#### Добавление пакетов в текущую сборку

Для того чтобы добавить какой-то пакет в текущую сборку, необходимо выполнить следующие шаги:

* Добавить новую строку в [Dockerfile](Dockerfile)
* Выполнить команду:

```bash
docker-compose build
```

* Выполнить команду:

```bash
docker-compose up -d
```

### Добавление `tg_token`

После получения `tg_token` через @BotFather есть два варианта:

1) Использовать WEB UI Airflow и раздел `Variables`
2) Использовать ручку [create_variable.py](handles/create_variable.py), где в `value` указать ваш `tg_token`

### Линтинг

Для проверки правил необходимо выполнить:

```bash
ruff check .
```

Для форматирования кода:

```bash
ruff format .
```