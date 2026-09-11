from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.schemas.evidence import EvidenceCreate, EvidenceResponse
from backend.app.services import evidence_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/evidence",
    tags=["evidence"],
)


@router.post(
    "",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_evidence(
    evidence_data: EvidenceCreate,
    db: Session = Depends(get_db),
):
    user = db.get(User, evidence_data.user_id)

    if user is None:
        raise not_found("User not found")

    return evidence_service.create_evidence(db, evidence_data)


@router.get(
    "/{evidence_id}",
    response_model=EvidenceResponse,
)
def get_evidence(
    evidence_id: int,
    db: Session = Depends(get_db),
):
    evidence = evidence_service.get_evidence(db, evidence_id)

    if evidence is None:
        raise not_found("Evidence not found")

    return evidence


@router.get(
    "/user/{user_id}",
    response_model=list[EvidenceResponse],
)
def get_user_evidence(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise not_found("User not found")

    return evidence_service.get_user_evidence(db, user_id)