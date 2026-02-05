"""
Модуль для работы с базой данных SQLite.

Здесь мы:
- создаём файл базы данных (если его ещё нет);
- создаём таблицу tasks;
- описываем простые функции для добавления, удаления и чтения задач.
"""

import asyncio
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List


# Путь к файлу базы данных. Будет лежать рядом с main.py.
DB_PATH = Path(__file__).resolve().parents[2] / "tasks.db"


@dataclass
class Task:
    """
    Простая структура данных для задачи.

    Атрибуты:
    - id: целочисленный идентификатор (PRIMARY KEY);
    - text: текст задачи;
    - user: от какого пользователя пришла задача (username или имя);
    - created_at: дата и время создания в текстовом виде.
    """

    id: int
    text: str
    user: str
    created_at: str


async def init_db() -> None:
    """
    Асинхронная функция инициализации базы данных.

    Внутри мы вызываем обычную (синхронную) функцию `sync_init_db`
    в отдельном потоке с помощью `asyncio.to_thread`, чтобы не блокировать бота.
    """

    await asyncio.to_thread(sync_init_db)


def sync_init_db() -> None:
    """
    Синхронная функция инициализации базы данных.

    Создаёт таблицу tasks, если её ещё нет.
    """

    # `closing` автоматически закрывает соединение по выходу из блока.
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


async def add_task(text: str, user: str) -> None:
    """
    Асинхронное добавление задачи в базу.
    """

    await asyncio.to_thread(sync_add_task, text, user)


def sync_add_task(text: str, user: str) -> None:
    """
    Синхронная функция добавления задачи.
    """

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
            (text, user, now_str),
        )
        conn.commit()


async def delete_task(task_id: int) -> bool:
    """
    Удаление задачи по id.

    Возвращает:
        True  — если задача была удалена;
        False — если задачи с таким id не было.
    """

    return await asyncio.to_thread(sync_delete_task, task_id)


def sync_delete_task(task_id: int) -> bool:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted_rows = cursor.rowcount
        conn.commit()
    return deleted_rows > 0


async def get_all_tasks() -> List[Task]:
    """
    Получение всех задач из базы.
    """

    return await asyncio.to_thread(sync_get_all_tasks)


def sync_get_all_tasks() -> List[Task]:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
        )
        rows = cursor.fetchall()

    return [Task(id=row[0], text=row[1], user=row[2], created_at=row[3]) for row in rows]


async def export_tasks_to_csv(csv_path: Path) -> None:
    """
    Экспорт всех задач в CSV-файл.

    Параметры:
    - csv_path: путь к файлу, в который нужно записать данные.
    """

    await asyncio.to_thread(sync_export_tasks_to_csv, csv_path)


def sync_export_tasks_to_csv(csv_path: Path) -> None:
    import csv

    # Получаем все задачи (используем уже написанную функцию).
    tasks = sync_get_all_tasks()

    # Открываем файл на запись (newline="" — чтобы не было пустых строк в Windows).
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        # Записываем заголовки столбцов.
        writer.writerow(["id", "text", "user", "created_at"])

        # Записываем строки.
        for task in tasks:
            writer.writerow([task.id, task.text, task.user, task.created_at])

