from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models import *  # noqa: F401, F403 — import all models so Base.metadata is populated
from app.routers import auth, categories, daily_recipe, favorites, health, internal, recipes, search, shopping_list, user_settings, users
from app.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# Configure CORS
cors_origins = [
    origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()
]

# If "*" is in origins and we want credentials, we need to be explicit
if "*" in cors_origins:
    # Cannot use allow_credentials=True with allow_origins=["*"]
    # Either use specific origins or disable credentials
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(recipes.router)
app.include_router(search.router)
app.include_router(users.router)
app.include_router(favorites.router)
app.include_router(shopping_list.router)
app.include_router(user_settings.router)
app.include_router(daily_recipe.router)
app.include_router(internal.router)
