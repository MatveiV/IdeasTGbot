"""Обработчики базовых пользовательских команд.

Содержит команды:
    - /start: приветствие и краткая инструкция;
    - /help: справка по доступным командам.
"""

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from utils.keyboards import build_start_keyboard


user_router = Router()


@user_router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Обрабатывает команду /start.

    Показывает приветственное сообщение и инлайн‑кнопку для показа всех задач.

    Args:
        message: Входящее сообщение от пользователя.
    """

    text = (
        "Привет! Я бот для совместного списка задач команды.\n\n"
        "Доступные команды:\n"
        "/add — добавить задачу (бот попросит ввести текст);\n"
        "/delete — удалить задачу по ID;\n"
        "/list — показать все задачи;\n"
        "/list_csv — получить задачи в виде CSV-файла.\n\n"
        "Нажми кнопку ниже, чтобы показать все задачи."
    )

    await message.answer(text, reply_markup=build_start_keyboard())


@user_router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Обрабатывает команду /help.

    Args:
        message: Входящее сообщение от пользователя.
    """

    text = (
        "Справка по командам:\n\n"
        "/start — приветствие и краткая инструкция;\n"
        "/help — это сообщение;\n"
        "/add — добавить задачу;\n"
        "/delete — удалить задачу по ID;\n"
        "/list — показать все задачи;\n"
        "/list_csv — получить задачи в формате CSV."
    )

    await message.answer(text)

