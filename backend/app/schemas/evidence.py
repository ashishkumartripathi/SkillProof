from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class EvidenceType(str, Enum):
    SELF_DECLARED = "self_declared"
    CERTIFICATE = "certificate"
    PROJECT = "project"
    REPOSITORY = "repository"
    PORTFOLIO = "portfolio"
    ASSESSMENT = "assessment"
    REAL_EXPERIENCE = "real_experience"


class EvidenceStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    CONFLICT = "CONFLICT"
    PENDING = "PENDING"
    NOT_CHECKED = "NOT_CHECKED"


class EvidenceCreate(BaseModel):
    user_id: int = Field(gt=0)
    evidence_type: EvidenceType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    source_reference: HttpUrl | None = None
    skill_ids: list[int] = Field(default_factory=list)


class EvidenceResponse(BaseModel):
    evidence_id: int
    user_id: int
    evidence_type: EvidenceType
    title: str
    description: str | None
    source_reference: str | None
    skill_ids: list[int] = Field(default_factory=list)
    status: EvidenceStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)