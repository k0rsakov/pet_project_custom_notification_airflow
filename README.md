# Алертинг о состоянии Airflow в Telegram

## О видео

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