from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.schemas.claim import ClaimCreate, ClaimResponse
from backend.app.services import claim_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/claims",
    tags=["claims"],
)


@router.post(
    "",
    response_model=ClaimResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_claim(
    claim_data: ClaimCreate,
    db: Session = Depends(get_db),
):
    user = db.get(User, claim_data.user_id)

    if user is None:
        raise not_found("User not found")

    return claim_service.create_claim(db, claim_data)


@router.get(
    "/{claim_id}",
    response_model=ClaimResponse,
)
def get_claim(
    claim_id: int,
    db: Session = Depends(get_db),
):
    claim = claim_service.get_claim(db, claim_id)

    if claim is None:
        raise not_found("Claim not found")

    return claim


@router.get(
    "/user/{user_id}",
    response_model=list[ClaimResponse],
)
def get_user_claims(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise not_found("User not found")

    return claim_service.get_user_claims(db, user_id)