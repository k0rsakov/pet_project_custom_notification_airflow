from enum import Enum

from airflow.models import Variable


class TgTokenEnum(Enum):
    """Определение токенов для чатов TG."""

    VIDEO_BOT_TOKEN = Variable.get("tg_token")


class NotificationMessageDAG(Enum):
    """Сообщения для уведомлений о статусе DAG."""

    FAIL = "\U0000274c FAIL DAG"
    SUCCESS = "\U00002705 SUCCESS DAG"
    ALERT = "\U000026a1 ALERT DAG"
    SLA = "\U0001f5ff SLA DAG"
    RETRY = "\U0001f300 RETRY DAG"


class TgChatsEnum(Enum):
    """Ид чатов в TG."""

    VIDEO_TEST = "-1003137292826"  # Тестовая группа
