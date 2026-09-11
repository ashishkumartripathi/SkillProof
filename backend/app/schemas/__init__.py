from backend.app.schemas.user import (
    UserRole,
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
)
from backend.app.schemas.skill import SkillConfidence, SkillResponse
from backend.app.schemas.project import ProjectBase, ProjectCreate, ProjectResponse
from backend.app.schemas.opportunity import (
    RequiredSkill,
    OpportunityBase,
    OpportunityResponse,
)
from backend.app.schemas.match import NextAction, MatchResponse
from backend.app.schemas.error import ErrorBody, ErrorResponse

from backend.app.schemas.verification import (
    VerificationCreate,
    VerificationResponse,
    VerificationStatus,
)


__all__ = [
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "SkillConfidence",
    "SkillResponse",
    "ProjectBase",
    "ProjectCreate",
    "ProjectResponse",
    "RequiredSkill",
    "OpportunityBase",
    "OpportunityResponse",
    "NextAction",
    "MatchResponse",
    "ErrorBody",
    "ErrorResponse",
]

from backend.app.schemas.evidence import (
    EvidenceCreate,
    EvidenceResponse,
    EvidenceStatus,
    EvidenceType,
)
from backend.app.schemas.claim import ClaimCreate, ClaimResponse, ClaimType