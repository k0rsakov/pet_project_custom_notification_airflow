import logging
import os

from typing import Union

import requests

from airflow.models import Variable
from common.local_config import TgChatsEnum
from common.type_hinting import SendDataFrameTG
from common.type_hinting import SendFileTG
from common.type_hinting import SendMessageTG


class TelegramOperator:
    """Класс для использования телеграмм-бота."""

    def __init__(
        self,
        token_url: str = Variable.get("tg_token"),
        chat_id: int = TgChatsEnum.UGC_APPMETRICA.value,
    ):
        """
        Инициализация класса.

        :param token_url: Токен бота.
        :param chat_id: Номер чата, в который необходимо отправлять сообщения; default -1002145293215.
        """

        self.token_url = token_url
        self.chat_id = chat_id
        self.api_url = "https://api.telegram.org/bot{token}/{method}".format

    def _generate_url(
        self,
        method: str = None,
    ) -> str:
        """
        Вспомогательный метод для отправки обработки api telegram.

        :param method: Метод, который определяет метод для Api Telegram.
        :return: Возвращает ссылку на метод с токеном бота.
        """

        return self.api_url(token=self.token_url, method=method)

    def telegram_send_message(
        self,
        text: str = "_",
        message_thread_id: int = None,
        parse_mode: str = "html",
        disable_notification: bool = False,
    ) -> SendMessageTG:
        """
        Метод для отправки сообщения в телеграм-чат.

        :param text: str: Принимает текст сообщения; default ''.
        :param message_thread_id: Уникальный идентификатор целевой ветки сообщений (темы) форума; default None.
        :param parse_mode: str: Принимает метод форматирования сообщения; default 'html'.
        :param disable_notification: bool: Указывает, следует ли отключить уведомления
        для этого сообщения; default False.
        :return: None; сообщение в чат с текстом.
        """

        url = self._generate_url(method="sendMessage")
        response = requests.post(
            url=url,
            json={
                "chat_id": self.chat_id,
                "message_thread_id": message_thread_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_notification": disable_notification,
            },
            timeout=100,
        )

        if response.ok:
            logging.info("Message sent successfully.")
        else:
            logging.info("Error sending message:", response.text)