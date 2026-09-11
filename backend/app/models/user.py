from sqlalchemy import Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base
from backend.app.models.project import Project


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    education: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    interests: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    user_skills: Mapped[list["UserSkill"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
projects: Mapped[list["Project"]] = relationship(
    back_populates="user",
    cascade="all, delete-orphan",
)