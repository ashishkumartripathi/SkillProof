from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base


class Match(Base):
    __tablename__ = "matches"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "opportunity_id",
            name="uq_user_opportunity_match",
        ),
    )

    match_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    opportunity_id: Mapped[int] = mapped_column(
        ForeignKey("opportunities.opportunity_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    match_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    strengths: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    gaps: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    reasons: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    next_action: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )