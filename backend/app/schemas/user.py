from pydantic import BaseModel, ConfigDict, EmailStr, Field

from backend.app.schemas.skill import SkillResponse


class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    education: str | None = Field(default=None, max_length=500)
    interests: list[str] = Field(default_factory=list)


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    education: str | None = Field(default=None, max_length=500)
    interests: list[str] | None = None


class UserResponse(UserBase):
    user_id: int
    skills: list[SkillResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)