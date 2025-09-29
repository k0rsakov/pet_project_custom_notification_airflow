import json
import logging

import requests


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def create_airflow_variable( # noqa: PLR0913
    key: str | None = None,
    value: str | None = None,
    description: str | None = None,
    airflow_api_url: str = "http://localhost:8080/api/v1/variables",
    user_name: str | None = None,
    password_auth: str | None = None,
) -> None:
    """
    Создаёт переменную в Apache Airflow через REST API.

    :param key: Ключ переменной (должен быть уникальным)
    :param value: Значение переменной (строка)
    :param description: Описание переменной (опционально)
    :param airflow_api_url: URL Airflow API для переменных
    :param user_name: Имя пользователя Airflow API
    :param password_auth: Пароль пользователя Airflow API
    """
    headers = {
        "Content-Type": "application/json",
    }

    data = {
        "key": key,
        "value": value,
    }

    if description is not None:
        data["description"] = description

    try:
        response = requests.post(
            url=airflow_api_url,
            auth=(user_name, password_auth),
            data=json.dumps(data),
            headers=headers,
            timeout=600,
        )

        if response.status_code in {200, 201}:
            logging.info(f"Переменная '{key}' успешно создана.")
        elif response.status_code == 409:  # noqa: PLR2004
            logging.info(f"Переменная '{key}' уже существует.")
        else:
            logging.info(f"Ошибка при создании переменной '{key}': {response.status_code} - {response.text}")
            response.raise_for_status()

    except requests.exceptions.RequestException as e:
        logging.info(f"Ошибка соединения с Airflow API: {e}")
        raise


if __name__ == "__main__":
    create_airflow_variable(
        key="example_key",
        value="example_value",
        description="This is an example variable",
        user_name="airflow",
        password_auth="airflow",  # noqa: S106
    )
