from sqlalchemy.orm import Session

from backend.app.models.project import Project
from backend.app.models.project_skill import ProjectSkill
from backend.app.models.skill import Skill
from backend.app.schemas.project import ProjectCreate


def create_project(db: Session, project_data: ProjectCreate) -> Project:
    project = Project(
        user_id=project_data.user_id,
        title=project_data.title,
        description=project_data.description,
        repository_url=(
            str(project_data.repository_url)
            if project_data.repository_url
            else None
        ),
    )

    db.add(project)
    db.flush()

    for skill_name in project_data.skills:
        normalized_name = skill_name.strip()

        if not normalized_name:
            continue

        skill = (
            db.query(Skill)
            .filter(Skill.name.ilike(normalized_name))
            .first()
        )

        if skill is None:
            skill = Skill(name=normalized_name)
            db.add(skill)
            db.flush()

        project_skill = ProjectSkill(
            project_id=project.project_id,
            skill_id=skill.skill_id,
        )
        db.add(project_skill)

    db.commit()
    db.refresh(project)

    return project


def get_projects_by_user(db: Session, user_id: int) -> list[Project]:
    return (
        db.query(Project)
        .filter(Project.user_id == user_id)
        .order_by(Project.project_id)
        .all()
    )