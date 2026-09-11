from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.schemas.user import UserCreate, UserUpdate
from backend.app.services.skill_service import get_user_skills


def create_user(db: Session, user_data: UserCreate) -> User:
    user = User(
        name=user_data.name,
        email=str(user_data.email),
        role=user_data.role.value,
        education=user_data.education,
        interests=user_data.interests,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def update_user(
    db: Session,
    user: User,
    user_data: UserUpdate,
) -> User:
    update_data = user_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "email" and value is not None:
            value = str(value)

        if field == "role" and value is not None:
            value = value.value

        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
