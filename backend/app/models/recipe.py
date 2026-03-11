from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import ForeignKey, JSON, String, func, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.ingredient import RecipeIngredient
    from app.models.favorite import Favorite


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    prep_time_min: Mapped[int] = mapped_column(nullable=False, default=0)
    cook_time_min: Mapped[int] = mapped_column(nullable=False, default=0)
    difficulty: Mapped[int] = mapped_column(nullable=False, default=1)
    servings_default: Mapped[int] = mapped_column(nullable=False, default=1)
    image_url: Mapped[str | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())

    category: Mapped["Category | None"] = relationship(back_populates="recipes")
    translations: Mapped[list["RecipeI18n"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    favorited_by: Mapped[list["Favorite"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )


class RecipeI18n(Base):
    __tablename__ = "recipe_i18n"
    __table_args__ = (
        Index("ix_recipe_i18n_recipe_lang", "recipe_id", "lang"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    lang: Mapped[str] = mapped_column(String(2), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(nullable=True)
    steps_json: Mapped[list[Any]] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"),
        nullable=False,
        default=list,
    )

    recipe: Mapped["Recipe"] = relationship(back_populates="translations")
