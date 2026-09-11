from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.schemas.match import MatchResponse
from backend.app.services import match_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/matches",
    tags=["matches"],
)


@router.post(
    "/{user_id}/{opportunity_id}",
    response_model=MatchResponse,
    status_code=201,
)
def create_match(
    user_id: int,
    opportunity_id: int,
    db: Session = Depends(get_db),
):
    try:
        match = match_service.create_or_update_match(
            db,
            user_id,
            opportunity_id,
        )
    except ValueError as exc:
        raise not_found(str(exc))

    return match


@router.get(
    "/user/{user_id}",
    response_model=list[MatchResponse],
)
def get_user_matches(
    user_id: int,
    db: Session = Depends(get_db),
):
    matches = match_service.get_user_matches(
        db,
        user_id,
    )

    return matches


@router.get(
    "/opportunity/{opportunity_id}",
    response_model=list[MatchResponse],
)
def get_opportunity_matches(
    opportunity_id: int,
    db: Session = Depends(get_db),
):
    matches = match_service.get_opportunity_matches(
        db,
        opportunity_id,
    )

    return matches
