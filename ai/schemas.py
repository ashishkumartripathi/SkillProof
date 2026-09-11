from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


# ============================================================
# SKILL EXTRACTION
# ============================================================

class ExtractedSkill(BaseModel):
    name: str
    confidence: float = Field(ge=0.0, le=1.0)


class SkillExtractionResult(BaseModel):
    skills: list[ExtractedSkill]


# ============================================================
# VERIFICATION
# ============================================================

class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    CONFLICT = "CONFLICT"
    PENDING = "PENDING"
    NOT_CHECKED = "NOT_CHECKED"


class EvidenceItem(BaseModel):
    evidence_id: int
    source_type: str
    source_reference: str | None = None
    evidence_type: str
    description: str
    strength: float = Field(ge=0.0, le=1.0)


class Claim(BaseModel):
    claim_id: int
    candidate_id: int
    claim_type: str
    claim_value: str
    evidence_references: list[int] = Field(default_factory=list)


class VerificationResult(BaseModel):
    verification_id: int
    candidate_id: int
    claim_id: int
    claim_type: str
    claim_value: str

    status: VerificationStatus
    confidence: float = Field(ge=0.0, le=1.0)

    evidence: list[EvidenceItem] = Field(default_factory=list)

    source_type: str | None = None
    source_reference: str | None = None
    checked_at: datetime | None = None
    checked_by: str | None = None
    verification_method: str | None = None
    notes: str | None = None
    conflicts: list[str] = Field(default_factory=list)


# ============================================================
# MATCHING
# ============================================================

class CriterionScore(BaseModel):
    criterion_id: int
    criterion_name: str
    importance: float = Field(ge=0.0)
    candidate_score: float = Field(ge=0.0, le=100.0)

    evidence_references: list[int] = Field(default_factory=list)
    explanation: str


class MatchExplanation(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)

    evidence_references: list[int] = Field(default_factory=list)

    verification_summary: dict = Field(default_factory=dict)

    confidence: float = Field(ge=0.0, le=1.0)
    reasoning_summary: str


class CandidateMatch(BaseModel):
    match_id: int
    job_id: int
    candidate_id: int

    overall_score: float = Field(ge=0.0, le=100.0)
    recommendation: str

    criterion_scores: list[CriterionScore] = Field(default_factory=list)

    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)

    evidence_references: list[int] = Field(default_factory=list)

    verification_summary: dict = Field(default_factory=dict)

    confidence: float = Field(ge=0.0, le=1.0)
    reasoning_summary: str

    generated_at: datetime
    model_version: str


# ============================================================
# AI IMPLEMENTATION STATUS
# ============================================================

class AIComponentStatus(str, Enum):
    PROTOTYPE = "PROTOTYPE"
    SIMULATED_PROTOTYPE = "SIMULATED/PROTOTYPE"
