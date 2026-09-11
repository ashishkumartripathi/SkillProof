from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base


class OpportunitySkill(Base):
    __tablename__ = "opportunity_skills"

    __table_args__ = (
        UniqueConstraint(
            "opportunity_id",
            "skill_id",
            name="uq_opportunity_skill",
        ),
    )

    opportunity_skill_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    opportunity_id: Mapped[int] = mapped_column(
        ForeignKey(
            "opportunities.opportunity_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    skill_id: Mapped[int] = mapped_column(
        ForeignKey(
            "skills.skill_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    importance: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    required_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    opportunity: Mapped["Opportunity"] = relationship(
        back_populates="opportunity_skills",
    )

    skill: Mapped["Skill"] = relationship()