# Recipes Bot

Telegram-бот для платформы рецептов на базе **aiogram 3.x**.

При команде `/start` бот:
1. Получает `telegram_id` пользователя.
2. Делает `POST /users/ensure` на backend API — создаёт или находит пользователя в БД.
3. Отвечает приветствием и кнопкой **WebApp** для открытия каталога рецептов.

Если backend недоступен — бот всё равно отвечает и показывает кнопку, но предупреждает пользователя.

---

## Структура

```
bot/
├── __init__.py
├── main.py        — точка входа, Dispatcher + Router
├── settings.py    — Pydantic-Settings (читает .env)
├── client.py      — async httpx-клиент для backend API
├── keyboards.py   — ReplyKeyboard и InlineKeyboard с WebAppInfo
├── requirements.txt
├── .env.example
└── README.md
```

---

## Зависимости

```
backend/bot/
```

Установка (из папки `backend/`):

```bash
pip install -r bot/requirements.txt
```

Или создай отдельное виртуальное окружение для бота:

```bash
python3 -m venv .venv-bot
source .venv-bot/bin/activate      # Windows: .venv-bot\Scripts\activate
pip install -r bot/requirements.txt
```

---

## Настройка

```bash
# Из папки backend/
cp bot/.env.example .env
```

Отредактируй `.env`:

```dotenv
BOT_TOKEN=123456789:AAxxxxxxxxxxxxxx   # токен от @BotFather
WEBAPP_URL=https://your-domain.com    # URL фронтенда WebApp
BACKEND_URL=http://localhost:8000     # URL FastAPI бэкенда
```

> Файл `.env` читается из **текущей рабочей директории**, поэтому запускай бота из папки `backend/`.

---

## Запуск

```bash
# Из папки backend/
python -m bot.main
```

Бот запустится в режиме **long-polling** и начнёт принимать обновления.

---

## Backend endpoint (добавлен автоматически)

Эндпоинт `POST /users/ensure` добавлен в `app/routers/users.py`.

Запрос:
```json
{ "telegram_id": 123456789 }
```

Ответ:
```json
{
  "id": 1,
  "telegram_id": 123456789,
  "created_at": "2024-01-01T12:00:00",
  "is_new": true
}
```

`is_new: true` — пользователь создан впервые, `false` — уже существовал.

---

## Пример диалога

```
Пользователь: /start

Бот: Привет, Иван! 👋

     Здесь ты найдёшь вкусные рецепты на русском и узбекском языках.
     Нажми кнопку ниже, чтобы открыть каталог.

     [🍽 Открыть рецепты]   ← ReplyKeyboard с кнопкой WebApp
```
