from sqlalchemy.orm import Session

from backend.app.models.match import Match
from backend.app.models.opportunity import Opportunity
from backend.app.models.opportunity_skill import OpportunitySkill
from backend.app.services.skill_service import get_user_skills
from backend.app.services.user_service import get_user


def calculate_match_score(
    candidate_skills: list[dict],
    required_skills: list[OpportunitySkill],
) -> int:
    """
    Calculate the authoritative MVP match score.

    For each required skill:
        skill_fit = min(candidate_score / required_level, 1.0)
        weighted_fit = skill_fit * importance

    Final score:
        round(sum(weighted_fit) / sum(importance) * 100)

    Missing candidate skills receive a score of 0.
    """
    if not required_skills:
        return 0

    candidate_scores = {
        skill["name"].strip().lower(): skill["score"]
        for skill in candidate_skills
    }

    total_importance = sum(
        required_skill.importance
        for required_skill in required_skills
    )

    if total_importance <= 0:
        return 0

    weighted_fit_total = 0.0

    for required_skill in required_skills:
        skill_name = required_skill.skill.name.strip().lower()
        candidate_score = candidate_scores.get(skill_name, 0)

        if required_skill.required_level <= 0:
            skill_fit = 1.0
        else:
            skill_fit = min(
                candidate_score / required_skill.required_level,
                1.0,
            )

        weighted_fit_total += skill_fit * required_skill.importance

    return round(
        weighted_fit_total / total_importance * 100
    )


def create_or_update_match(
    db: Session,
    user_id: int,
    opportunity_id: int,
) -> Match:
    """
    Calculate and persist the authoritative MVP match
    between one user and one opportunity.
    """
    user = get_user(db, user_id)

    if user is None:
        raise ValueError("User not found")

    opportunity = db.get(Opportunity, opportunity_id)

    if opportunity is None:
        raise ValueError("Opportunity not found")

    candidate_skills = get_user_skills(db, user_id)

    required_skills = (
        db.query(OpportunitySkill)
        .filter(
            OpportunitySkill.opportunity_id == opportunity_id
        )
        .all()
    )

    match_score = calculate_match_score(
        candidate_skills,
        required_skills,
    )

    match = (
        db.query(Match)
        .filter(
            Match.user_id == user_id,
            Match.opportunity_id == opportunity_id,
        )
        .first()
    )

    if match is None:
        match = Match(
            user_id=user_id,
            opportunity_id=opportunity_id,
            match_score=match_score,
            strengths=[],
            gaps=[],
            reasons=[],
            next_action=None,
        )
        db.add(match)
    else:
        match.match_score = match_score

    db.commit()
    db.refresh(match)

    return match


def get_user_matches(
    db: Session,
    user_id: int,
) -> list[Match]:
    return (
        db.query(Match)
        .filter(Match.user_id == user_id)
        .order_by(Match.match_score.desc(), Match.match_id)
        .all()
    )


def get_opportunity_matches(
    db: Session,
    opportunity_id: int,
) -> list[Match]:
    return (
        db.query(Match)
        .filter(Match.opportunity_id == opportunity_id)
        .order_by(Match.match_score.desc(), Match.match_id)
        .all()
    )
