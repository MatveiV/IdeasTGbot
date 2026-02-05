"""Сервисный слой для работы с задачами.

Отвечает за взаимодействие с базой данных и инкапсулирует
SQL-запросы. Внешний код работает только с моделями и
асинхронными функциями этого модуля.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import List

import aiosqlite

from core.database import DB_PATH
from models.task import TaskCreate, TaskInDB


logger = logging.getLogger(__name__)


async def create_task(text: str, user: str) -> TaskInDB:
    """Создаёт новую задачу в базе данных.

    Args:
        text: Текст задачи.
        user: Автор задачи (username, имя или ID).

    Returns:
        TaskInDB: Созданная задача с заполненным ID и created_at.
    """

    task_in = TaskCreate(text=text, user=user)

    created_at = datetime.now(timezone.utc)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        cursor = await db.execute(
            "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
            (task_in.text, task_in.user, created_at.isoformat()),
        )
        await db.commit()
        task_id = cursor.lastrowid

    logger.info("Создана задача id=%s", task_id)

    return TaskInDB(id=task_id, text=task_in.text, user=task_in.user, created_at=created_at)


async def list_tasks() -> List[TaskInDB]:
    """Возвращает список всех задач.

    Returns:
        List[TaskInDB]: Список задач, отсортированных по ID.
    """

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
        )
        rows = await cursor.fetchall()

    tasks: List[TaskInDB] = []
    for row in rows:
        tasks.append(
            TaskInDB(
                id=row["id"],
                text=row["text"],
                user=row["user"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
        )

    return tasks


async def delete_task_by_id(task_id: int) -> bool:
    """Удаляет задачу по её идентификатору.

    Args:
        task_id: ID задачи, которую нужно удалить.

    Returns:
        bool: True, если задача была удалена; False, если задача не найдена.
    """

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        await db.commit()
        deleted_count = cursor.rowcount

    logger.info("Удаление задачи id=%s, удалено строк: %s", task_id, deleted_count)

    return deleted_count > 0

