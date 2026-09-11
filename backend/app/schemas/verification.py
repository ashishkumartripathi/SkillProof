from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, HttpUrl


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    CONFLICT = "CONFLICT"
    PENDING = "PENDING"
    NOT_CHECKED = "NOT_CHECKED"


class VerificationCreate(BaseModel):
    user_id: int = Field(gt=0)
    claim_id: int = Field(gt=0)

    status: VerificationStatus = VerificationStatus.NOT_CHECKED

    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

    evidence_ids: list[int] = Field(default_factory=list)

    source_type: str | None = None
    source_reference: HttpUrl | None = None

    checked_at: datetime | None = None
    checked_by: str | None = None
    verification_method: str | None = None
    notes: str | None = None

    conflicts: list[str] = Field(default_factory=list)


class VerificationResponse(BaseModel):
    verification_id: int
    user_id: int
    claim_id: int

    status: VerificationStatus
    confidence: float | None

    evidence_ids: list[int] = Field(default_factory=list)

    source_type: str | None
    source_reference: str | None

    checked_at: datetime | None
    checked_by: str | None
    verification_method: str | None
    notes: str | None

    conflicts: list[str] = Field(default_factory=list)