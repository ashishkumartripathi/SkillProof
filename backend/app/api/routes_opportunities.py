from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.opportunity import Opportunity
from backend.app.models.opportunity_skill import OpportunitySkill
from backend.app.models.skill import Skill
from backend.app.schemas.opportunity import OpportunityResponse, RequiredSkill
from backend.app.services import opportunity_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/opportunities",
    tags=["opportunities"],
)


def build_opportunity_response(
    db: Session,
    opportunity: Opportunity,
) -> OpportunityResponse:
    required_skills = (
        db.query(Skill, OpportunitySkill)
        .join(
            OpportunitySkill,
            OpportunitySkill.skill_id == Skill.skill_id,
        )
        .filter(
            OpportunitySkill.opportunity_id
            == opportunity.opportunity_id
        )
        .order_by(Skill.skill_id)
        .all()
    )

    return OpportunityResponse(
        opportunity_id=opportunity.opportunity_id,
        title=opportunity.title,
        company=opportunity.company,
        type=opportunity.type,
        description=opportunity.description,
        required_skills=[
            RequiredSkill(
                name=skill.name,
                importance=opportunity_skill.importance,
                required_level=opportunity_skill.required_level,
            )
            for skill, opportunity_skill in required_skills
        ],
    )


@router.get(
    "",
    response_model=list[OpportunityResponse],
)
def get_opportunities(
    db: Session = Depends(get_db),
):
    opportunities = opportunity_service.get_opportunities(db)

    return [
        build_opportunity_response(db, opportunity)
        for opportunity in opportunities
    ]


@router.get(
    "/{opportunity_id}",
    response_model=OpportunityResponse,
)
def get_opportunity(
    opportunity_id: int,
    db: Session = Depends(get_db),
):
    opportunity = opportunity_service.get_opportunity(
        db,
        opportunity_id,
    )

    if opportunity is None:
        raise not_found("Opportunity not found")

    return build_opportunity_response(db, opportunity)