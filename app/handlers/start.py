"""
Обработчик команды /start.

Задача этого модуля — поприветствовать пользователя и кратко объяснить,
как пользоваться ботом.
"""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message


# Router — это "контейнер" для хэндлеров (обработчиков сообщений).
start_router = Router()


@start_router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """
    Хэндлер команды /start.

    Параметр:
    - message: объект сообщения от пользователя.
    """

    text = (
        "Привет! Я бот для совместного ведения списка задач.\n\n"
        "Доступные команды:\n"
        "/add <текст задачи> — добавить задачу\n"
        "/delete <id> — удалить задачу по номеру\n"
        "/list — показать все задачи\n"
        "/list_csv — получить все задачи в виде CSV-файла"
    )

    await message.answer(text)

