"""Обработчики команд для управления задачами.

Содержит команды:
    - /add: добавление новой задачи (через FSM);
    - /delete: удаление задачи по ID (через FSM);
    - /list: вывод списка задач;
    - /list_csv: отправка CSV-файла со всеми задачами.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from models.task import TaskInDB
from services.task_service import create_task, delete_task_by_id, list_tasks
from utils import csv_generator, formatters


logger = logging.getLogger(__name__)


class AddTaskStates(StatesGroup):
    """Состояния для процесса добавления задачи."""

    waiting_for_text = State()


class DeleteTaskStates(StatesGroup):
    """Состояния для процесса удаления задачи."""

    waiting_for_id = State()


task_router = Router()


def _get_user_identifier(message: Message) -> str:
    """Возвращает строковый идентификатор пользователя.

    Сначала используется username, затем полное имя, затем числовой ID.

    Args:
        message: Сообщение пользователя.

    Returns:
        Строка с идентификатором пользователя.
    """

    user = message.from_user
    if user is None:
        return "unknown"

    if user.username:
        return f"@{user.username}"

    full_name = (user.full_name or "").strip()
    if full_name:
        return full_name

    return str(user.id)


@task_router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    """Начинает процесс добавления задачи.

    Args:
        message: Входящее сообщение от пользователя.
        state: Контекст состояний FSM.
    """

    await message.answer("Введите задачу:")
    await state.set_state(AddTaskStates.waiting_for_text)


@task_router.message(AddTaskStates.waiting_for_text)
async def process_add_text(message: Message, state: FSMContext) -> None:
    """Обрабатывает текст задачи от пользователя.

    Args:
        message: Сообщение с текстом задачи.
        state: Контекст состояний FSM.
    """

    text = (message.text or "").strip()
    if not text:
        await message.answer("Текст задачи не может быть пустым. Попробуйте ещё раз:")
        return

    user_identifier = _get_user_identifier(message)

    try:
        task = await create_task(text=text, user=user_identifier)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Ошибка при добавлении задачи: %s", exc)
        await message.answer(
            "Произошла ошибка при сохранении задачи. Попробуйте позже."
        )
    else:
        await message.answer(
            f"Задача '{task.text}' добавлена (ID: {task.id})."
        )
    finally:
        await state.clear()


@task_router.message(Command("delete"))
async def cmd_delete(message: Message, state: FSMContext) -> None:
    """Начинает процесс удаления задачи.

    Сначала показывает список задач, затем просит ввести ID для удаления.

    Args:
        message: Входящее сообщение от пользователя.
        state: Контекст состояний FSM.
    """

    tasks = await list_tasks()
    if not tasks:
        await message.answer("Список задач пуст, удалять нечего.")
        return

    text = (
        "Текущий список задач:\n\n" + formatters.format_task_list(tasks) +
        "\n\nВведите ID задачи для удаления:"
    )

    await message.answer(text)
    await state.set_state(DeleteTaskStates.waiting_for_id)


@task_router.message(DeleteTaskStates.waiting_for_id)
async def process_delete_id(message: Message, state: FSMContext) -> None:
    """Обрабатывает ввод ID задачи для удаления.

    Args:
        message: Сообщение с ID задачи.
        state: Контекст состояний FSM.
    """

    raw_id = (message.text or "").strip()
    if not raw_id.isdigit():
        await message.answer("ID должен быть целым числом. Попробуйте ещё раз:")
        return

    task_id = int(raw_id)

    try:
        deleted = await delete_task_by_id(task_id)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Ошибка при удалении задачи: %s", exc)
        await message.answer(
            "Произошла ошибка при удалении задачи. Попробуйте позже."
        )
    else:
        if deleted:
            await message.answer(f"Задача с ID {task_id} удалена.")
        else:
            await message.answer(
                f"Задача с ID {task_id} не найдена. Проверьте номер и попробуйте снова."
            )
    finally:
        await state.clear()


@task_router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """Выводит список всех задач пользователю.

    Args:
        message: Входящее сообщение от пользователя.
    """

    try:
        tasks = await list_tasks()
    except Exception as exc:  # noqa: BLE001
        logger.exception("Ошибка при получении списка задач: %s", exc)
        await message.answer(
            "Не удалось получить список задач. Попробуйте позже."
        )
        return

    if not tasks:
        await message.answer("Список задач пуст.")
        return

    await message.answer(formatters.format_task_list(tasks))


@task_router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """Отправляет список задач в виде CSV-файла.

    Args:
        message: Входящее сообщение от пользователя.
    """

    try:
        tasks = await list_tasks()
    except Exception as exc:  # noqa: BLE001
        logger.exception("Ошибка при получении задач для CSV: %s", exc)
        await message.answer(
            "Не удалось подготовить CSV-файл. Попробуйте позже."
        )
        return

    if not tasks:
        await message.answer("Список задач пуст, нечего выгружать.")
        return

    # Генерируем CSV-текст в памяти.
    csv_text = csv_generator.generate_tasks_csv(tasks)

    # Конвертируем текст в байты для отправки.
    data = csv_text.encode("utf-8")
    filename = datetime.now(timezone.utc).strftime("tasks_%Y%m%d.csv")

    file = BufferedInputFile(file=data, filename=filename)

    await message.answer_document(
        document=file,
        caption="Список задач в формате CSV.",
    )


@task_router.callback_query()
async def handle_common_callbacks(callback: CallbackQuery) -> None:
    """Обрабатывает общие callback-запросы (например, с кнопки 'Показать все задачи').

    Args:
        callback: Объект callback-запроса.
    """

    if callback.data == "show_all_tasks":
        tasks: list[TaskInDB] = await list_tasks()
        if not tasks:
            await callback.message.answer("Список задач пуст.")
        else:
            await callback.message.answer(formatters.format_task_list(tasks))

        await callback.answer()
    else:
        # Для неизвестных callback‑ов просто отвечаем, чтобы кнопка "не висела".
        await callback.answer()

