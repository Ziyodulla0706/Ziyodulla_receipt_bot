from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.recipe import Recipe


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    translations: Mapped[list["CategoryI18n"]] = relationship(
        back_populates="category", cascade="all, delete-orphan"
    )
    recipes: Mapped[list["Recipe"]] = relationship(back_populates="category")


class CategoryI18n(Base):
    __tablename__ = "category_i18n"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)
    lang: Mapped[str] = mapped_column(String(2), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)

    category: Mapped["Category"] = relationship(back_populates="translations")
