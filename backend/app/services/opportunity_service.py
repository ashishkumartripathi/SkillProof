from sqlalchemy.orm import Session

from backend.app.models.opportunity import Opportunity
from backend.app.models.opportunity_skill import OpportunitySkill
from backend.app.models.skill import Skill
from backend.app.schemas.opportunity import OpportunityBase


def create_opportunity(
    db: Session,
    opportunity_data: OpportunityBase,
) -> Opportunity:
    opportunity = Opportunity(
        title=opportunity_data.title,
        company=opportunity_data.company,
        type=opportunity_data.type,
        description=opportunity_data.description,
    )

    db.add(opportunity)
    db.flush()

    for required_skill in opportunity_data.required_skills:
        normalized_name = required_skill.name.strip()

        if not normalized_name:
            continue

        skill = (
            db.query(Skill)
            .filter(Skill.name.ilike(normalized_name))
            .first()
        )

        if skill is None:
            skill = Skill(name=normalized_name)
            db.add(skill)
            db.flush()

        opportunity_skill = OpportunitySkill(
            opportunity_id=opportunity.opportunity_id,
            skill_id=skill.skill_id,
            importance=required_skill.importance,
            required_level=required_skill.required_level,
        )

        db.add(opportunity_skill)

    db.commit()
    db.refresh(opportunity)

    return opportunity


def get_opportunities(db: Session) -> list[Opportunity]:
    return (
        db.query(Opportunity)
        .order_by(Opportunity.opportunity_id)
        .all()
    )


def get_opportunity(
    db: Session,
    opportunity_id: int,
) -> Opportunity | None:
    return db.get(Opportunity, opportunity_id)