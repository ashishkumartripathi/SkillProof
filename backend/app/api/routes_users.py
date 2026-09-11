from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.schemas.user import UserCreate, UserResponse, UserRole, UserUpdate
from backend.app.services import user_service
from backend.app.services.error_service import conflict, not_found
from backend.app.services.skill_service import get_user_skills


router = APIRouter(
    prefix="/api/users",
    tags=["users"],
)


def build_user_response(user: User, db: Session) -> UserResponse:
    return UserResponse(
        user_id=user.user_id,
        name=user.name,
        email=user.email,
        role=UserRole(user.role),
        education=user.education,
        interests=user.interests or [],
        skills=get_user_skills(db, user.user_id),
    )


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    existing_user = (
        db.query(User)
        .filter(User.email == str(user_data.email))
        .first()
    )

    if existing_user:
        raise conflict("A user with this email already exists")

    user = user_service.create_user(db, user_data)

    return build_user_response(user, db)


@router.get(
    "",
    response_model=list[UserResponse],
)
def list_users(
    role: UserRole | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(User)

    if role is not None:
        query = query.filter(User.role == role.value)

    users = query.order_by(User.user_id).all()

    return [
        build_user_response(user, db)
        for user in users
    ]

@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = user_service.get_user(db, user_id)

    if user is None:
        raise not_found("User not found")

    return build_user_response(user, db)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
):
    user = user_service.get_user(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user_data.email is not None:
        existing_user = (
            db.query(User)
            .filter(
                User.email == str(user_data.email),
                User.user_id != user_id,
            )
            .first()
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

    user = user_service.update_user(db, user, user_data)

    return build_user_response(user, db)

