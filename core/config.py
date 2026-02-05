"""Загрузка и хранение конфигурации приложения.

Конфигурация читается из переменных окружения (файл `.env`),
используя библиотеку `python-dotenv`.

Для простоты используется dataclass-модель настроек.
"""

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


# Базовая директория проекта (корень репозитория).
BASE_DIR = Path(__file__).resolve().parents[1]

# Загружаем переменные окружения из файла `.env`, если он существует.
load_dotenv(BASE_DIR / ".env")


@dataclass
class BotConfig:
    """Настройки Telegram-бота.

    Attributes:
        token: Токен бота, полученный у BotFather.
    """

    token: str


@dataclass
class DbConfig:
    """Настройки базы данных.

    Attributes:
        path: Путь к файлу SQLite-базы данных.
    """

    path: str


@dataclass
class Settings:
    """Объединённые настройки приложения."""

    bot: BotConfig
    db: DbConfig


def _load_settings() -> Settings:
    """Загружает настройки из переменных окружения.

    Returns:
        Settings: Объект с заполненными настройками.

    Raises:
        ValueError: Если важные переменные окружения не заданы.
    """

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        raise ValueError(
            "Переменная окружения BOT_TOKEN не установлена. "
            "Укажите токен бота в файле .env или в окружении."
        )

    # Путь к файлу базы данных. Можно переопределить через DB_PATH.
    db_path = os.getenv("DB_PATH") or str(BASE_DIR / "tasks.db")

    return Settings(bot=BotConfig(token=bot_token), db=DbConfig(path=db_path))


# Глобальный объект настроек, который можно импортировать в других модулях.
settings = _load_settings()

