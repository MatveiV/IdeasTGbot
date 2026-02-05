"""
Обработчики команд, связанных с задачами:
- /add
- /delete
- /list
- /list_csv
"""

import tempfile
from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message

from app.db.database import (
    add_task,
    delete_task,
    export_tasks_to_csv,
    get_all_tasks,
)


# Отдельный роутер для задач.
tasks_router = Router()


def _get_username_from_message(message: Message) -> str:
    """
    Вспомогательная функция:
    достаёт имя пользователя для сохранения в базе.
    """

    user = message.from_user
    if not user:
        return "unknown"

    # Предпочитаем username, если он есть.
    if user.username:
        return user.username

    # Иначе используем first_name + last_name (если есть).
    full_name = user.first_name or ""
    if user.last_name:
        full_name += f" {user.last_name}"

    return full_name or "unknown"


@tasks_router.message(Command("add"))
async def cmd_add(message: Message) -> None:
    """
    Команда /add для добавления новой задачи.

    Формат:
        /add текст задачи
    """

    # Из текста сообщения убираем саму команду "/add".
    # В `message.text` лежит вся строка, которую отправил пользователь.
    full_text = message.text or ""
    # Отделяем команду от остального текста по первому пробелу.
    parts = full_text.split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Пожалуйста, используйте формат:\n"
            "/add текст задачи\n\n"
            "Пример:\n"
            "/add Позвонить заказчику"
        )
        return

    task_text = parts[1].strip()
    if not task_text:
        await message.answer("Текст задачи не может быть пустым.")
        return

    username = _get_username_from_message(message)

    # Сохраняем задачу в базу (асинхронно).
    await add_task(task_text, username)

    await message.answer("Задача сохранена ✅")


@tasks_router.message(Command("delete"))
async def cmd_delete(message: Message) -> None:
    """
    Команда /delete для удаления задачи по её id.

    Формат:
        /delete 3
    """

    full_text = message.text or ""
    parts = full_text.split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Пожалуйста, используйте формат:\n"
            "/delete id\n\n"
            "Пример:\n"
            "/delete 3"
        )
        return

    task_id_str = parts[1].strip()

    if not task_id_str.isdigit():
        await message.answer("ID задачи должен быть целым числом.")
        return

    task_id = int(task_id_str)

    # Пытаемся удалить задачу.
    deleted = await delete_task(task_id)

    if deleted:
        await message.answer(f"Задача с id={task_id} удалена.")
    else:
        await message.answer(f"Задача с id={task_id} не найдена.")


@tasks_router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """
    Команда /list — вывод всех задач текстом.
    """

    tasks = await get_all_tasks()

    if not tasks:
        await message.answer("Список задач пуст.")
        return

    # Формируем красивый текстовый список.
    lines = ["Список задач:"]
    for task in tasks:
        line = (
            f"{task.id}. {task.text}\n"
            f"   от: {task.user}, создана: {task.created_at}"
        )
        lines.append(line)

    text = "\n\n".join(lines)
    await message.answer(text)


@tasks_router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """
    Команда /list_csv — отправка всех задач в виде CSV-файла.
    """

    tasks = await get_all_tasks()
    if not tasks:
        await message.answer("Список задач пуст, нечего выгружать.")
        return

    # Создаём временный файл. delete=False — чтобы мы могли передать файл боту.
    with tempfile.NamedTemporaryFile(
        "w", suffix=".csv", delete=False, encoding="utf-8"
    ) as tmp_file:
        tmp_path = Path(tmp_file.name)

    # Экспортируем данные в только что созданный файл.
    await export_tasks_to_csv(tmp_path)

    # Создаём объект файла для отправки в Telegram.
    csv_file = FSInputFile(tmp_path)

    await message.answer_document(csv_file, caption="Список задач в формате CSV.")

    # После отправки удаляем временный файл.
    try:
        tmp_path.unlink(missing_ok=True)
    except Exception:
        # Если по каким-то причинам удалить файл не получилось —
        # просто игнорируем ошибку, это не критично для работы бота.
        pass

