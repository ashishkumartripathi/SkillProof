from sqlalchemy.orm import Session

from backend.app.models.claim import Claim
from backend.app.schemas.claim import ClaimCreate


def create_claim(
    db: Session,
    claim_data: ClaimCreate,
) -> Claim:
    claim = Claim(
        user_id=claim_data.user_id,
        claim_type=claim_data.claim_type.value,
        claim_value=claim_data.claim_value,
        description=claim_data.description,
    )

    db.add(claim)
    db.commit()
    db.refresh(claim)

    return claim


def get_claim(
    db: Session,
    claim_id: int,
) -> Claim | None:
    return db.get(Claim, claim_id)


def get_user_claims(
    db: Session,
    user_id: int,
) -> list[Claim]:
    return (
        db.query(Claim)
        .filter(Claim.user_id == user_id)
        .order_by(Claim.claim_id)
        .all()
    )