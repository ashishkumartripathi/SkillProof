from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base


class Verification(Base):
    __tablename__ = "verifications"

    verification_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    claim_id: Mapped[int] = mapped_column(
        ForeignKey("claims.claim_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="NOT_CHECKED",
    )

    confidence: Mapped[float | None] = mapped_column(
        nullable=True,
    )

    evidence_ids: Mapped[list[int] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    source_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    source_reference: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    checked_by: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    verification_method: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    conflicts: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    user: Mapped["User"] = relationship()
    claim: Mapped["Claim"] = relationship()