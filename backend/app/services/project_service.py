from sqlalchemy.orm import Session

from backend.app.models.project import Project
from backend.app.models.project_skill import ProjectSkill
from backend.app.models.skill import Skill
from backend.app.schemas.project import ProjectCreate
from backend.app.services.ai_service import extract_project_skills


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

    # AI extracts skills from both the project title and description.
    project_text = f"""
Project Title: {project_data.title}

Project Description: {project_data.description}
"""

    extracted_skills = extract_project_skills(project_text)

    # Save the extracted skills in the database.
    for extracted_skill in extracted_skills:
        skill_name = extracted_skill["name"].strip()

        if not skill_name:
            continue

        skill = (
            db.query(Skill)
            .filter(Skill.name.ilike(skill_name))
            .first()
        )

        if skill is None:
            skill = Skill(name=skill_name)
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


def get_projects_by_user(
    db: Session,
    user_id: int,
) -> list[Project]:
    return (
        db.query(Project)
        .filter(Project.user_id == user_id)
        .order_by(Project.project_id)
        .all()
    )