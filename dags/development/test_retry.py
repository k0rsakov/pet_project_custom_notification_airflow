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
DAG_ID = "test_retry"

LONG_DESCRIPTION = """
# LONG DESCRIPTION

"""

SHORT_DESCRIPTION = "SHORT DESCRIPTION"


def send_fail(context: ContextOfDAG) -> SendMessageTG:
    """
    Отправляет сообщение в TG при падении DAG.

    @param context: Контекст DAG
    @return: Ничего не возвращает, отправляет сообщение в tg, если DAG упал.
    """
    notifier = CustomNotificationAirflow(**context)
    notifier.callback_into_telegram()


def send_retry(context: ContextOfDAG) -> SendMessageTG:
    """
    Отправляет сообщение в TG при падении DAG.

    @param context: Контекст DAG
    @return: Ничего не возвращает, отправляет сообщение в tg, если DAG пошёл на повтор.
    """
    notifier = CustomNotificationAirflow(**context)
    notifier.callback_into_telegram(text=NotificationMessageDAG.RETRY.value)


# Описание возможных ключей для default_args
# https://github.com/apache/airflow/blob/343d38af380afad2b202838317a47a7b1687f14f/airflow/example_dags/tutorial.py#L39
args = {
    "owner": OWNER,
    "start_date": pendulum.datetime(2023, 1, 1, tz="Europe/Moscow"),
    "catchup": False,
    "on_failure_callback": send_fail,
    "retries": 3,
    # You can also say a task can only run if the previous run of the task in the previous DAG Run succeeded.
    # To use this, you just need to set the `depends_on_past` argument on your Task to `True`.
    "depends_on_past": True,
    "retry_delay": pendulum.duration(seconds=5),
}


def fail_task() -> None:
    """
    Печатает контекст DAG.

    @param context: Контекст DAG.
    @return: Ничего не возвращает.
    """
    foo = 1 / 0

    logging.info(foo)


with DAG(
    dag_id=DAG_ID,
    schedule_interval="0 0 * * *",
    default_args=args,
    tags=["test"],
    description=SHORT_DESCRIPTION,
    concurrency=1,
    max_active_tasks=1,
    max_active_runs=1,
) as dag:
    dag.doc_md = LONG_DESCRIPTION

    start = EmptyOperator(
        task_id="start",
    )

    fail_task = PythonOperator(
        task_id="fail_task",
        python_callable=fail_task,
        on_retry_callback=send_retry,
    )

    end = EmptyOperator(
        task_id="end",
    )

    start >> fail_task >> end
