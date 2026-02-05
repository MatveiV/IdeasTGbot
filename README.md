# Team Task Bot (aiogram 3 + SQLite3)

Простой, но **production‑ready** Telegram‑бот для командного списка задач (To‑Do List), 
написанный на Python с использованием **aiogram v3.x**, **SQLite3** и
архитектуры со слоями (core / handlers / models / services / utils).

Бот подходит как учебный пример «правильной» структуры проекта и как основа
для реального сервиса.

## Возможности

- **/start** — приветствие, краткое описание и инлайн‑кнопка «Показать все задачи».
- **/help** — описание всех команд.
- **/add** — бот просит ввести текст задачи и сохраняет её в БД.
- **/delete** — бот показывает список задач, просит ввести ID и удаляет задачу.
- **/list** — вывод всех задач в читаемом текстовом виде.
- **/list_csv** — формирование CSV в памяти и отправка как файла `tasks_YYYYMMDD.csv`.

Все операции выполняются **асинхронно**, работа с БД — через `aiosqlite`.

## Установка и запуск

1. **Клонируйте репозиторий (или скопируйте проект)**

   ```bash
   cd C:\GitHub\IdeasTGbot
   ```

2. **Создайте и активируйте виртуальное окружение (рекомендуется)**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows (PowerShell / CMD)
   ```

3. **Установите зависимости**

   ```bash
   pip install -r requirements.txt
   ```

4. **Создайте файл `.env` на основе `.env.example`**

   В корне проекта уже есть файл `.env.example`. Скопируйте его:

   ```bash
   copy .env.example .env
   ```

   Откройте `.env` и пропишите токен бота:

   ```env
   BOT_TOKEN=ВАШ_TELEGRAM_BOT_TOKEN
   # DB_PATH=tasks.db  # можно переопределить путь к БД при необходимости
   ```

5. **Запустите бота**

   ```bash
   python main.py
   ```

6. **Протестируйте в Telegram**

- Напишите боту `/start`.
- Нажмите кнопку «Показать все задачи» или введите `/list`.
- Добавьте задачу через `/add` → введите текст.
- Посмотрите список `/list` или скачайте CSV через `/list_csv`.

## Архитектура проекта

Проект разделён на слои (упрощённый MVC / чистая архитектура):

- **`main.py`** — точка входа, настройка логирования, загрузка конфигурации,
  инициализация БД и запуск бота.
- **`core/`** — ядро проекта:
  - `config.py` — загрузка настроек из `.env` (бот, БД);
  - `database.py` — инициализация SQLite (async, `aiosqlite`).
- **`handlers/`** — обработчики Telegram‑команд (Controller/View):
  - `user_commands.py` — `/start`, `/help`;
  - `task_handlers.py` — `/add`, `/delete`, `/list`, `/list_csv`
    (использует FSM для диалогов);
  - `common.py` — заготовка под общие мидлвари/утилиты.
- **`models/`** — модели данных (Model):
  - `task.py` — Pydantic‑модели `TaskCreate`, `TaskInDB`.
- **`services/`** — бизнес‑логика и работа с БД:
  - `task_service.py` — создание/удаление/получение задач.
- **`utils/`** — вспомогательные утилиты:
  - `keyboards.py` — фабрика инлайн‑клавиатуры для `/start`;
  - `formatters.py` — форматирование задач для текста;
  - `csv_generator.py` — генерация CSV в памяти (`io.StringIO` + `csv`).

## Пример структуры проекта (tree)

```text
team-task-bot/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── main.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   └── database.py
├── handlers/
│   ├── __init__.py
│   ├── user_commands.py
│   ├── task_handlers.py
│   └── common.py
├── models/
│   ├── __init__.py
│   └── task.py
├── services/
│   ├── __init__.py
│   └── task_service.py
└── utils/
    ├── __init__.py
    ├── keyboards.py
    ├── formatters.py
    └── csv_generator.py
```

## Что можно улучшать дальше

- Вынести FSM‑состояния в отдельный модуль.
- Добавить разграничение прав (по chat_id / user_id).
- Перейти на Redis‑хранилище состояний.
- Добавить Docker‑окружение и миграции для БД.

Текущая версия уже минимально **production‑ready** и хорошо подходит
для изучения лучших практик разработки Telegram‑ботов на Python.

# IdeasTGbot
Ideas Project for TG bot
