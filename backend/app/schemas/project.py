from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ProjectBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    repository_url: HttpUrl | None = None
    skills: list[str] = Field(default_factory=list)


class ProjectCreate(ProjectBase):
    user_id: int = Field(gt=0)


class ProjectResponse(ProjectBase):
    project_id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)