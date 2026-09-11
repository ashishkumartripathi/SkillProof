from sqlalchemy.orm import Session

from backend.app.models.evidence import Evidence
from backend.app.schemas.evidence import EvidenceCreate


def create_evidence(
    db: Session,
    evidence_data: EvidenceCreate,
) -> Evidence:
    evidence = Evidence(
        user_id=evidence_data.user_id,
        evidence_type=evidence_data.evidence_type.value,
        title=evidence_data.title,
        description=evidence_data.description,
        source_reference=(
            str(evidence_data.source_reference)
            if evidence_data.source_reference
            else None
        ),
        skill_ids=evidence_data.skill_ids,
        status="NOT_CHECKED",
    )

    db.add(evidence)
    db.commit()
    db.refresh(evidence)

    return evidence


def get_evidence(
    db: Session,
    evidence_id: int,
) -> Evidence | None:
    return db.get(Evidence, evidence_id)


def get_user_evidence(
    db: Session,
    user_id: int,
) -> list[Evidence]:
    return (
        db.query(Evidence)
        .filter(Evidence.user_id == user_id)
        .order_by(Evidence.evidence_id)
        .all()
    )