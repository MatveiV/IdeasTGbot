"""Модели данных для задач (Task).

Используется Pydantic для валидации и удобной работы с данными.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TaskBase(BaseModel):
    """Базовая модель задачи без ID."""

    text: str = Field(..., min_length=1, description="Текст задачи")
    user: str = Field(..., min_length=1, description="Автор задачи")


class TaskCreate(TaskBase):
    """Модель для создания новой задачи."""

    pass


class TaskInDB(TaskBase):
    """Модель задачи, сохранённой в базе данных."""

    id: int = Field(..., description="Уникальный идентификатор задачи")
    created_at: datetime = Field(..., description="Дата и время создания (UTC)")

    class Config:
        """Дополнительные настройки модели."""

        from_attributes = True

