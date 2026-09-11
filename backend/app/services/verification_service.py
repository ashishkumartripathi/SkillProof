from sqlalchemy.orm import Session

from backend.app.models.verification import Verification
from backend.app.schemas.verification import VerificationCreate


def create_verification(
    db: Session,
    verification_data: VerificationCreate,
) -> Verification:
    verification = Verification(
        user_id=verification_data.user_id,
        claim_id=verification_data.claim_id,
        status=verification_data.status.value,
        confidence=verification_data.confidence,
        evidence_ids=verification_data.evidence_ids,
        source_type=verification_data.source_type,
        source_reference=(
            str(verification_data.source_reference)
            if verification_data.source_reference
            else None
        ),
        checked_at=verification_data.checked_at,
        checked_by=verification_data.checked_by,
        verification_method=verification_data.verification_method,
        notes=verification_data.notes,
        conflicts=verification_data.conflicts,
    )

    db.add(verification)
    db.commit()
    db.refresh(verification)

    return verification


def get_verification(
    db: Session,
    verification_id: int,
) -> Verification | None:
    return db.get(Verification, verification_id)


def get_user_verifications(
    db: Session,
    user_id: int,
) -> list[Verification]:
    return (
        db.query(Verification)
        .filter(Verification.user_id == user_id)
        .order_by(Verification.verification_id)
        .all()
    )


def get_claim_verifications(
    db: Session,
    claim_id: int,
) -> list[Verification]:
    return (
        db.query(Verification)
        .filter(Verification.claim_id == claim_id)
        .order_by(Verification.verification_id)
        .all()
    )