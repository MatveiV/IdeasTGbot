"""Функции форматирования данных для вывода пользователю."""

from __future__ import annotations

from typing import Iterable

from models.task import TaskInDB


def format_task(task: TaskInDB) -> str:
    """Форматирует одну задачу в удобочитаемую строку.

    Args:
        task: Задача из базы данных.

    Returns:
        Строка вида:
        ``"ID: 1 | Задача: ... | Автор: ... | Дата: ..."``.
    """

    created_at_str = task.created_at.strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"ID: {task.id} | Задача: {task.text} | "
        f"Автор: {task.user} | Дата: {created_at_str}"
    )


def format_task_list(tasks: Iterable[TaskInDB]) -> str:
    """Форматирует список задач в текст для отправки пользователю.

    Args:
        tasks: Итерация по задачам.

    Returns:
        Многострочная строка, где каждая строка — одна задача.
    """

    return "\n".join(format_task(task) for task in tasks)

