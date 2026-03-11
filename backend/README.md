# Recipes API — Backend

Production-ready REST API for a bilingual (ru/uz) recipe platform built with **FastAPI**, **SQLAlchemy 2.0 async**, and **PostgreSQL**.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.111 |
| ORM | SQLAlchemy 2.0 (async) |
| Driver | asyncpg |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| DB | PostgreSQL 15+ |

---

## Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI application factory
│   ├── settings.py      # Pydantic-settings config (reads .env)
│   ├── database.py      # Async engine, session factory, Base
│   ├── models/          # SQLAlchemy ORM models
│   ├── schemas/         # Pydantic response schemas
│   ├── routers/         # Route handlers
│   ├── services/        # Business logic (search, etc.)
│   └── utils/
│       └── seed.py      # DB seed utility
├── alembic/             # Migration environment
├── alembic.ini
├── requirements.txt
└── .env.example
```

---

## 1. Install Dependencies

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

---

## 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your real database credentials:

```dotenv
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/recipes_db
DEBUG=false
```

---

## 3. Start PostgreSQL

### Option A — Docker (recommended)

```bash
docker run -d \
  --name recipes-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=recipes_db \
  -p 5432:5432 \
  postgres:15-alpine
```

### Option B — Docker Compose

Create a `docker-compose.yml` next to `backend/`:

```yaml
version: "3.9"
services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: yourpassword
      POSTGRES_DB: recipes_db
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

```bash
docker compose up -d
```

### Option C — Local PostgreSQL

```bash
# macOS (Homebrew)
brew install postgresql@15
brew services start postgresql@15
createdb recipes_db
```

---

## 4. Run Alembic Migrations

All commands must be run from the `backend/` directory.

```bash
cd backend

# Generate the initial migration from models
alembic revision --autogenerate -m "initial schema"

# Apply migrations
alembic upgrade head
```

---

## 5. Start the Server

```bash
# Development (auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at `http://localhost:8000`.

Interactive docs: `http://localhost:8000/docs`

---

## 6. Seed the Database

```bash
python app/utils/seed.py
```

This creates:
- 3 categories (ru + uz translations)
- 11 ingredients
- 3 recipes with ingredients (Блины, Борщ, Шоколадный торт)

---

## API Reference

| Method | URL | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/categories?lang=ru` | List all categories |
| `GET` | `/recipes?lang=ru&category_id=1&limit=20&offset=0` | List recipes |
| `GET` | `/recipes/{id}?lang=ru` | Get recipe detail |
| `GET` | `/search?lang=ru&q=борщ` | Full-text search |

### Query Parameters

**`lang`** — `ru` or `uz` (default: `ru`)

**`/recipes` filters:**
- `category_id` — filter by category (optional)
- `limit` — page size 1–100 (default: 20)
- `offset` — pagination offset (default: 0)

**`/search`:**
- `q` — search query; returns `[]` when empty or whitespace

---

## Response Examples

### `GET /recipes?lang=ru`

```json
[
  {
    "id": 1,
    "title": "Пышные блины",
    "image_url": null,
    "total_time": 30,
    "difficulty": 2,
    "servings_default": 4
  }
]
```

### `GET /recipes/1?lang=ru`

```json
{
  "id": 1,
  "category_id": 1,
  "prep_time_min": 10,
  "cook_time_min": 20,
  "total_time": 30,
  "difficulty": 2,
  "servings_default": 4,
  "image_url": null,
  "created_at": "2024-01-01T12:00:00",
  "title": "Пышные блины",
  "description": "Классические пышные блины на молоке — идеальный завтрак.",
  "steps": [
    "Смешайте муку, яйца, молоко и сахар до однородности.",
    "Разогрейте сковороду с маслом.",
    "Жарьте блины по 1-2 минуты с каждой стороны.",
    "Подавайте со сметаной или вареньем."
  ],
  "ingredients": [
    { "ingredient_id": 1, "name": "Яйцо", "qty": 2, "unit": "шт", "note": null }
  ]
}
```
