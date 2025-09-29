import logging

import pendulum

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from common.CustomNotificationAirflow import CustomNotificationAirflow
from common.local_config import NotificationMessageDAG
from common.type_hinting import ContextOfDAG
from common.type_hinting import SendMessageTG


# Конфигурация DAG
OWNER = "i.korsakov"
DAG_ID = "test_success"

LONG_DESCRIPTION = """
# LONG DESCRIPTION

"""

SHORT_DESCRIPTION = "SHORT DESCRIPTION"


def send_success(context: ContextOfDAG) -> SendMessageTG:
    """
    Отправляет сообщение в TG при успехе DAG.

    @param context: Контекст DAG
    @return: Ничего не возвращает, отправляет сообщение в tg, если DAG выполнен успешно.
    """
    notifier = CustomNotificationAirflow(**context)
    notifier.callback_into_telegram(text=NotificationMessageDAG.SUCCESS.value)


# Описание возможных ключей для default_args
# https://github.com/apache/airflow/blob/343d38af380afad2b202838317a47a7b1687f14f/airflow/example_dags/tutorial.py#L39
args = {
    "owner": OWNER,
    "email": [f"{OWNER}@ritm.media"],
    "start_date": pendulum.datetime(2023, 1, 1, tz="Europe/Moscow"),
    "catchup": False,
    "retries": 3,
    # You can also say a task can only run if the previous run of the task in the previous DAG Run succeeded.
    # To use this, you just need to set the `depends_on_past` argument on your Task to `True`.
    "depends_on_past": True,
    "retry_delay": pendulum.duration(seconds=1),
}


def success_task(**context) -> None:
    """
    Печатает контекст DAG.

    @param context: Контекст DAG.
    @return: Ничего не возвращает.
    """

    for context_value in context:
        logging.info(
            f"key_name – {context_value} | "
            f"value_name – {context[context_value]} | "
            f"type_value_name – {type(context[context_value])}",
        )


with DAG(
    dag_id=DAG_ID,
    schedule_interval="0 0 * * *",
    default_args=args,
    tags=["test"],
    description=SHORT_DESCRIPTION,
    concurrency=1,
    max_active_tasks=1,
    max_active_runs=1,
    on_success_callback=send_success,
) as dag:
    dag.doc_md = LONG_DESCRIPTION

    start = EmptyOperator(
        task_id="start",
    )

    success_task = PythonOperator(
        task_id="success_task",
        python_callable=success_task,
    )

    end = EmptyOperator(
        task_id="end",
    )

    start >> success_task >> end
