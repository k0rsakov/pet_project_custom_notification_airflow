import json
import logging

from pathlib import Path

import pendulum

from common.local_config import NotificationMessageDAG
from common.local_config import TgChatsEnum
from common.TelegramOperator import TelegramOperator


class CustomNotificationAirflow(TelegramOperator):
    """
    Класс для отправки уведомлений о DAG в TG.

    Класс, который имеет один основной метод: `callback_into_telegram` для отправки сообщения в указанную группу вида:
    name of DAG: <name_of_dag>
    datetime (Moscow): <time_of_callback>
    message: <custom_message>
    owner: <owner_of_dag>
    link to DAG: <link_to_DAG>
    """

    def __init__(
        self,
        chat_id: int = TgChatsEnum.VIDEO_TEST.value,
        **context,
    ):
        """
        Для инициализации класса необходимо указать один атрибут `chat_id`.

        Все остальные атрибуты для инициализации класса: `name_of_dag`, `owner_of_dag` берутся из `context`.

        Контекст DAG-а имеет все нужные атрибуты, поэтому есть возможность для расширения.

        :param chat_id: id чата; default: `-1`
        :param context: Контекст DAG
        """

        super().__init__()
        self.name_of_dag = context["dag"].dag_id
        self.owner_of_dag = context["dag"].owner
        self.chat_id = chat_id
        # В данном атрибуте хранится словарь, который сопоставляет владельца DAG и никнейм в TG
        self.dag_owner_dict = {
            "i.korsakov": "@i_korsakov",
        }

    @staticmethod
    def get_time_callback(timezone: str = "Europe/Moscow") -> str:
        """
        Возвращает текущее время по выбранному часовому поясу.

        :param timezone: Часовой пояс, по которому нужно отправление уведомление; default: "Europe/Moscow"
        :return: Дата и время нужного часового пояса в формате YYYY-MM-DD HH:MM:SS
        """
        dt = pendulum.now(tz=timezone)
        return dt.to_datetime_string()

    @staticmethod
    def get_json_dict_of_vacation() -> dict:
        """
        Функция читает .json файл с отпусками.

        :return: Возвращает словарь с отпусками после чтения.
        """
        with open(
            Path(__file__).parent.joinpath("vacation.json"),
            encoding="utf-8",
        ) as f:
            file_vacation = f.read()
            return json.loads(file_vacation)

    def __check_vacation(self) -> str | None:
        """
        Функция, которая проверяет отпуск владельца DAG.

        :return: Возвращает тг-никнейм или `None`
        """

        dict_of_vacation = self.get_json_dict_of_vacation()

        # Итерируемся по ключам словаря dict_of_vacation
        for i in dict_of_vacation[self.owner_of_dag]:  # noqa: RET503
            # Получаем значения по ключу
            start_vacation, end_vacation, replacement = dict_of_vacation[self.owner_of_dag][f"{i}"].values()
            # Парсим строки в даты
            start_vacation, end_vacation = (
                pendulum.parse(text=start_vacation, tz="Europe/Moscow"),
                pendulum.parse(text=end_vacation, tz="Europe/Moscow"),
            )
            """
            Создаем "сейчас", форматируем под 'YYYY-MM-DD' и потом парсим эту строку. Нужно, чтобы избежать случаев
            когда "сейчас" может быть больше отпуска.

            .. admonition:: Пример
                :collapsible: closed

                today = DateTime(2023, 7, 31, 10, 12, 21, 497278, tzinfo=Timezone('Europe/Moscow'))
                end_vacation = DateTime(2023, 7, 31, 0, 0, 0, tzinfo=Timezone('Europe/Moscow'))

                И условие `today <= end_vacation` не будет работать так как "сейчас" больше чем последний день отпуска
            """
            today = pendulum.parse(
                pendulum.now(tz="Europe/Moscow").format("YYYY-MM-DD"),
            )
            # Если сегодня находится в промежутке отпуска, то возвращаем тг-никнейм
            if start_vacation <= today <= end_vacation:
                return replacement

        return None

    def __get_link_on_web_dag(self) -> str:
        """
        Формирует ссылку для просмотра DAG в нужном окружении.

        :return: Ссылку на DAG в нужном окружении.
        """
        return f"https://0.0.0.0:8080/dags/{self.name_of_dag}/grid"

    def __get_tg_login_owner_of_dag(self) -> str:  # noqa: C901
        """
        Метод, который использует ключ-владельца из словаря `self.dag_owner_dict` для формирования никнейма для TG.

        Если `owner` будет указан некорректно и будет исключение `KeyError`, то в сообщении будут отмечены все
        потенциальные владельцы DAG/Task

        :return: Возвращает никнейм в TG, для создания упоминания в сообщении.
        """

        # Проверяем есть ли отпуск владельца DAG.
        try:
            vacation_replacement = self.__check_vacation()
        # Обрабатываем ключ-владельца (может быть не заполнен отпуска владельца)
        except KeyError:
            vacation_replacement = None

        if vacation_replacement:
            return self.__check_vacation()
        else:  # noqa: RET505
            try:
                return self.dag_owner_dict[self.owner_of_dag]
            except IndexError:
                return "Нет владельца DAG"
            except KeyError:
                return f"{', '.join(self.dag_owner_dict.values())}"
            except Exception as ex:
                logging.info("Общее исключение. Смотрите исключение в логах")
                raise ex

    def callback_into_telegram(self, text: str = NotificationMessageDAG.FAIL.value, environment: str = "prod") -> None:
        """
        Метод, который отправляет сообщение в телеграм, если он указан в каком-то `callback` внутри DAG.

        :param text: Текст, который должен быть отправлен в телеграм; default: `FAIL DAG`.
        :param environment: Принимает два атрибута `prod`/`dev`, которые формируют верную ссылку на DAG; default:`prod`.
        :return: None
        """

        # Проверка окружения и указание ссылки на DAG в сообщении
        link_to_dag = self.__get_link_on_web_dag()

        self.telegram_send_message(
            text=
            f"message: {text}\n"
            f"name of DAG: {self.name_of_dag}\n"
            f"owner: {self.__get_tg_login_owner_of_dag()}\n"
            f"datetime (Moscow): {self.get_time_callback()}\n"
            f"link to DAG: {link_to_dag}",
        )
