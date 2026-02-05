"""Асинхронная работа с базой данных SQLite.

В этом модуле описана инициализация базы данных и создание таблиц.
Для работы используется `aiosqlite`, что позволяет не блокировать
основной поток событий бота.
"""

from __future__ import annotations

import logging
from pathlib import Path

import aiosqlite

from core.config import settings

logger = logging.getLogger(__name__)


# Путь к файлу базы данных, берётся из конфигурации.
DB_PATH = Path(settings.db.path)


async def init_db() -> None:
    """Инициализирует базу данных.

    Создаёт файл базы данных (если его ещё нет) и таблицу `tasks`.

    Таблица `tasks` имеет поля:
        - id: INTEGER PRIMARY KEY AUTOINCREMENT
        - text: TEXT NOT NULL
        - user: TEXT NOT NULL
        - created_at: TEXT NOT NULL (дата/время в формате ISO)

    Raises:
        aiosqlite.Error: В случае ошибок уровня SQLite.
    """

    logger.info("Инициализация базы данных по пути %s", DB_PATH)

    # `async with` гарантирует корректное закрытие соединения.
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        await db.commit()

    logger.info("База данных инициализирована.")

