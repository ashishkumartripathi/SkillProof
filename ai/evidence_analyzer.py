from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    source: str
    evidence_type: str
    description: str
    strength: float = Field(ge=0.0, le=1.0)


class SkillEvidence(BaseModel):
    skill: str
    evidence: list[EvidenceItem]
    evidence_score: float = Field(ge=0.0, le=100.0)


def calculate_evidence_score(
    evidence: list[EvidenceItem],
) -> float:
    """
    Calculate an initial evidence score from collected evidence.

    This is a deterministic prototype.
    The weights can be refined as the verification system develops.
    """

    if not evidence:
        return 0.0

    source_weights = {
        "resume": 0.10,
        "project": 0.20,
        "portfolio": 0.15,
        "github": 0.30,
        "leetcode": 0.10,
        "codeforces": 0.10,
        "codechef": 0.10,
        "hackerrank": 0.10,
    }

    total_weight = 0.0
    total_score = 0.0

    for item in evidence:
        weight = source_weights.get(
            item.source.lower(),
            0.05,
        )

        total_score += weight * item.strength
        total_weight += weight

    if total_weight == 0:
        return 0.0

    score = (total_score / total_weight) * 100

    return round(min(score, 100.0), 2)