from sqlalchemy.orm import Session

from backend.app.models.skill import Skill
from backend.app.models.user_skill import UserSkill


EVIDENCE_WEIGHTS = {
    "self_declared": 5,
    "certificate": 10,
    "project": 20,
    "repository": 20,
    "portfolio": 20,
    "assessment": 30,
    "real_experience": 30,
}


def calculate_skill_score(evidence_types: list[str]) -> int:
    raw_score = sum(
        EVIDENCE_WEIGHTS.get(evidence_type.lower(), 0)
        for evidence_type in evidence_types
    )

    return min(100, raw_score)


def get_confidence(score: int) -> str:
    if score >= 70:
        return "HIGH"

    if score >= 40:
        return "MEDIUM"

    return "LOW"


def get_user_skills(db: Session, user_id: int) -> list[dict]:
    rows = (
        db.query(UserSkill, Skill)
        .join(Skill, UserSkill.skill_id == Skill.skill_id)
        .filter(UserSkill.user_id == user_id)
        .order_by(Skill.skill_id, UserSkill.user_skill_id)
        .all()
    )

    skills: dict[int, dict] = {}

    for user_skill, skill in rows:
        if skill.skill_id not in skills:
            skills[skill.skill_id] = {
                "skill_id": skill.skill_id,
                "name": skill.name,
                "evidence_types": [],
                "evidence_summary": [],
            }

        skills[skill.skill_id]["evidence_types"].append(
            user_skill.evidence_type
        )
        skills[skill.skill_id]["evidence_summary"].append(
            user_skill.evidence_detail
        )

    results = []

    for skill_data in skills.values():
        score = calculate_skill_score(skill_data["evidence_types"])

        results.append(
            {
                "skill_id": skill_data["skill_id"],
                "name": skill_data["name"],
                "score": score,
                "confidence": get_confidence(score),
                "evidence_count": len(skill_data["evidence_types"]),
                "evidence_summary": skill_data["evidence_summary"],
            }
        )

    return results