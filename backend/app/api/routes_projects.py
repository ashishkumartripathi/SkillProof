from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.models.project import Project
from backend.app.models.project_skill import ProjectSkill
from backend.app.models.skill import Skill
from backend.app.models.user import User
from backend.app.schemas.project import ProjectCreate, ProjectResponse
from backend.app.services import project_service
from backend.app.services.error_service import not_found


router = APIRouter(
    prefix="/api/projects",
    tags=["projects"],
)


def build_project_response(
    db: Session,
    project: Project,
) -> ProjectResponse:
    skills = (
        db.query(Skill)
        .join(
            ProjectSkill,
            ProjectSkill.skill_id == Skill.skill_id,
        )
        .filter(ProjectSkill.project_id == project.project_id)
        .order_by(Skill.skill_id)
        .all()
    )

    return ProjectResponse(
        project_id=project.project_id,
        user_id=project.user_id,
        title=project.title,
        description=project.description,
        repository_url=project.repository_url,
        skills=[skill.name for skill in skills],
    )


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
):
    user = db.get(User, project_data.user_id)

    if user is None:
        raise not_found("User not found")

    project = project_service.create_project(db, project_data)

    return build_project_response(db, project)


@router.get(
    "/{user_id}",
    response_model=list[ProjectResponse],
)
def get_projects(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise not_found("User not found")

    projects = project_service.get_projects_by_user(db, user_id)

    return [
        build_project_response(db, project)
        for project in projects
    ]