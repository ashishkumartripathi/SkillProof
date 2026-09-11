from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class SkillConfidence(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class SkillResponse(BaseModel):
    skill_id: int
    name: str = Field(min_length=1, max_length=100)
    score: int = Field(ge=0, le=100)
    confidence: SkillConfidence
    evidence_count: int = Field(ge=0)
    evidence_summary: list[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)