"""Точка входа для Telegram‑бота управления задачами (To‑Do List).

Здесь:
* настраивается логирование;
* загружается конфигурация из `.env`;
* инициализируется база данных;
* создаётся и запускается Telegram‑бот (aiogram v3).
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from core.config import settings
from core.database import init_db
from handlers.task_handlers import task_router
from handlers.user_commands import user_router


async def main() -> None:
    """Главная асинхронная функция запуска бота.

    Настраивает логирование, инициализирует БД и запускает long polling.
    """

    # Базовая настройка логирования.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logger = logging.getLogger(__name__)

    logger.info("Запуск бота...")

    # Создаём экземпляр бота и диспетчер с in‑memory хранилищем состояний.
    bot = Bot(token=settings.bot.token)
    dp = Dispatcher(storage=MemoryStorage())

    # Инициализируем базу данных (создаём таблицу, если её ещё нет).
    await init_db()

    # Подключаем роутеры с хэндлерами команд.
    dp.include_router(user_router)
    dp.include_router(task_router)

    # Запускаем бесконечный цикл обработки апдейтов (сообщений).
    try:
        await dp.start_polling(bot)
    finally:
        logger.info("Бот остановлен.")


if __name__ == "__main__":
    # Исправление для Windows (aiodns требует SelectorEventLoop)
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    # Точка входа в программу.
    asyncio.run(main())

