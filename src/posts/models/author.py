from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.db import Base

if TYPE_CHECKING:
    from src.posts.models.post import PostORM


class AuthorORM(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    posts: Mapped[list[PostORM]] = relationship(
        back_populates="author", cascade="all, delete-orphan"
    )
