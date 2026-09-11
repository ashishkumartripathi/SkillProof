from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.claim import Claim
from backend.app.models.user import User
from backend.app.schemas.verification import (
    VerificationCreate,
    VerificationResponse,
)
from backend.app.services import verification_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/verifications",
    tags=["verifications"],
)


@router.post(
    "",
    response_model=VerificationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_verification(
    verification_data: VerificationCreate,
    db: Session = Depends(get_db),
):
    user = db.get(User, verification_data.user_id)

    if user is None:
        raise not_found("User not found")

    claim = db.get(Claim, verification_data.claim_id)

    if claim is None:
        raise not_found("Claim not found")

    if claim.user_id != verification_data.user_id:
        raise not_found("Claim does not belong to user")

    return verification_service.create_verification(
        db,
        verification_data,
    )


@router.get(
    "/{verification_id}",
    response_model=VerificationResponse,
)
def get_verification(
    verification_id: int,
    db: Session = Depends(get_db),
):
    verification = verification_service.get_verification(
        db,
        verification_id,
    )

    if verification is None:
        raise not_found("Verification not found")

    return verification


@router.get(
    "/user/{user_id}",
    response_model=list[VerificationResponse],
)
def get_user_verifications(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise not_found("User not found")

    return verification_service.get_user_verifications(
        db,
        user_id,
    )


@router.get(
    "/claim/{claim_id}",
    response_model=list[VerificationResponse],
)
def get_claim_verifications(
    claim_id: int,
    db: Session = Depends(get_db),
):
    claim = db.get(Claim, claim_id)

    if claim is None:
        raise not_found("Claim not found")

    return verification_service.get_claim_verifications(
        db,
        claim_id,
    )