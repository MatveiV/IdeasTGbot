"""Фабрики клавиатур для Telegram-бота."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def build_start_keyboard() -> InlineKeyboardMarkup:
    """Создаёт инлайн‑клавиатуру для команды /start.

    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопкой «Показать все задачи».
    """

    show_tasks_button = InlineKeyboardButton(
        text="Показать все задачи",
        callback_data="show_all_tasks",
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[[show_tasks_button]])
    return keyboard

