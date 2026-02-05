"""Генерация CSV-представления списка задач в памяти.

Используется `io.StringIO` и стандартный модуль `csv`.
"""

from __future__ import annotations

import csv
from io import StringIO
from typing import Iterable

from models.task import TaskInDB


def generate_tasks_csv(tasks: Iterable[TaskInDB]) -> str:
    """Генерирует CSV-текст со списком задач.

    В первой строке записываются заголовки столбцов:
    ``id, text, user, created_at``.

    Args:
        tasks: Итерация по задачам.

    Returns:
        Строка с CSV-данными.
    """

    buffer = StringIO()
    writer = csv.writer(buffer)

    # Заголовки столбцов.
    writer.writerow(["id", "text", "user", "created_at"])

    for task in tasks:
        writer.writerow(
            [
                task.id,
                task.text,
                task.user,
                task.created_at.isoformat(),
            ]
        )

    return buffer.getvalue()

