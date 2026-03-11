# Deployment Guide

This document provides step-by-step instructions on how to deploy the entire Recipe platform:
- **Backend**: FastAPI
- **Bot**: aiogram
- **WebApp**: Next.js

---

## 1. Database Setup

Create a PostgreSQL database (e.g., using **Render Postgres** or **Neon**).
- Note down your connection string.
- Make sure it's an asynchronous connection string for `asyncpg` (e.g., `postgresql+asyncpg://user:password@host/dbname`).

---

## 2. Backend API Deployment (Render)

### Option A: Docker (Recommended)
1. In Render, create a new **Web Service**.
2. Point it to your GitHub repository.
3. Set the **Root Directory** to `backend`.
4. Render should automatically detect the `Dockerfile` at `backend/Dockerfile`.
5. Add the following **Environment Variables**:
   - `DATABASE_URL`: Your Postgres connection string.
   - `BOT_TOKEN`: Your Telegram Bot token.
   - `CORS_ORIGINS`: `https://your-vercel-domain.vercel.app` (you'll update this after deploying the WebApp).
   - `LOG_LEVEL`: `INFO` (optional).
6. Set the **Start Command** (if not using Docker): `gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:8000 app.main:app`

### Post-Deployment tasks:
1. Run database migrations:
   - In Render Dashboard, go to your Web Service -> **Shell**.
   - Run: `alembic upgrade head`
2. Check health status at: `https://your-backend-api.onrender.com/health`

---

## 3. Next.js WebApp Deployment (Vercel)

1. In Vercel, import your repository.
2. Set the **Root Directory** to `webapp`.
3. Add the following **Environment Variables**:
   - `NEXT_PUBLIC_API_BASE_URL`: `https://your-backend-api.onrender.com`
   - `NEXT_PUBLIC_DEFAULT_LANG`: `ru` (optional).
4. Deploy the project.
5. Note down your Vercel deployment URL (e.g., `https://recipe-app.vercel.app`).

---

## 4. Finalize Backend Configuration

1. Go back to your Render Backend Service.
2. Update the `CORS_ORIGINS` environment variable to include your Vercel URL:
   - Example: `https://recipe-app.vercel.app` (multiple domains should be separated by commas).

---

## 5. Bot Deployment (Render Worker)

1. In Render, create a new **Background Worker**.
2. Point it to your repository.
3. Set the **Root Directory** to `backend`.
4. Point the **Dockerfile Path** to `bot/Dockerfile`.
5. Add the following **Environment Variables**:
   - `BOT_TOKEN`: Your Telegram Bot token.
   - `WEBAPP_URL`: `https://recipe-app.vercel.app`
   - `BACKEND_URL`: `https://your-backend-api.onrender.com`
6. Deploy the service.

---

## 6. Telegram Bot Configuration

1. Open **@BotFather** in Telegram.
2. Use `/setwebapp` to set your WebApp URL for your bot.
3. Use `/setmenu` to add a menu button that opens the WebApp.
4. Verify that the bot's `/start` command correctly sends a button with your WebApp URL.

---

## 7. Verification Checklist

- [ ] Run `/start` in your bot — should open the WebApp.
- [ ] WebApp should correctly authorize using `initData`.
- [ ] Search functionality should work.
- [ ] Adding recipes to **Favorites** should work.
- [ ] Adding ingredients to the **Shopping List** should work.
- [ ] Ingredient scaling should work on the recipe page.
