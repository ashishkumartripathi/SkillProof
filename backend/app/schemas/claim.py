from enum import Enum

from pydantic import BaseModel, Field


class ClaimType(str, Enum):
    SKILL = "skill"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    CERTIFICATION = "certification"
    ACHIEVEMENT = "achievement"


class ClaimCreate(BaseModel):
    user_id: int = Field(gt=0)
    claim_type: ClaimType
    claim_value: str = Field(min_length=1, max_length=500)
    description: str | None = None


class ClaimResponse(BaseModel):
    claim_id: int
    user_id: int
    claim_type: ClaimType
    claim_value: str
    description: str | None