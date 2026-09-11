from dataclasses import dataclass


@dataclass(frozen=True)
class ProofEvidence:
    """
    One piece of evidence supporting a claimed skill.
    """

    source: str
    strength: float
    reliability: float


SOURCE_RELIABILITY = {
    "resume": 0.70,
    "project": 0.85,
    "portfolio": 0.80,
    "github": 0.95,
    "leetcode": 0.90,
    "codeforces": 0.90,
    "codechef": 0.90,
    "hackerrank": 0.90,
}

def calculate_skill_proof_score(
    evidence: list[ProofEvidence],
) -> float:
    """
    Calculate the proof strength for one skill.

    This is a skill-proof score, NOT the candidate-job
    match score owned by the backend.

    The score considers:
    - evidence strength
    - source reliability
    - multiple independent evidence sources
    """

    if not evidence:
        return 0.0

    weighted_score = 0.0
    total_possible_weight = 0.0

    for item in evidence:

        if not 0.0 <= item.strength <= 1.0:
            raise ValueError(
                "Evidence strength must be between 0.0 and 1.0."
            )

        if not 0.0 <= item.reliability <= 1.0:
            raise ValueError(
                "Evidence reliability must be between 0.0 and 1.0."
            )

        source_weight = SOURCE_RELIABILITY.get(
            item.source.lower(),
            0.50,
        )

        weighted_score += (
            item.strength
            * item.reliability
            * source_weight
        )

        total_possible_weight += 1.0

    score = (
        weighted_score
        / total_possible_weight
        * 100
    )

    return round(
        min(score, 100.0),
        2,
    )
