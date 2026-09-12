from datetime import datetime, timezone

from .schemas import (
    CandidateMatch,
    Claim,
    CriterionScore,
    EvidenceItem,
    MatchExplanation,
    VerificationResult,
    VerificationStatus,
)


def main():
    # --------------------------------------------------
    # Backend-provided mock evidence
    # --------------------------------------------------

    evidence = [
        EvidenceItem(
            evidence_id=101,
            source_type="project",
            source_reference="project-501",
            evidence_type="project",
            description="React e-commerce project",
            strength=0.90,
        ),
        EvidenceItem(
            evidence_id=102,
            source_type="github",
            source_reference="repository-501",
            evidence_type="code",
            description="Repository contains React implementation",
            strength=0.95,
        ),
    ]

    # --------------------------------------------------
    # Claim
    # --------------------------------------------------

    claim = Claim(
        claim_id=201,
        candidate_id=12,
        claim_type="skill",
        claim_value="React",
        evidence_references=[
            101,
            102,
        ],
    )

    assert claim.claim_id == 201
    assert claim.evidence_references == [101, 102]

    # --------------------------------------------------
    # Verification
    # --------------------------------------------------

    verification = VerificationResult(
        verification_id=301,
        candidate_id=12,
        claim_id=201,
        claim_type="skill",
        claim_value="React",
        status=VerificationStatus.PARTIALLY_VERIFIED,
        confidence=0.85,
        evidence=evidence,
        source_type="github",
        source_reference="repository-501",
        checked_at=datetime.now(timezone.utc),
        verification_method="repository inspection",
        notes="Evidence supports the claimed skill.",
    )

    assert verification.status == VerificationStatus.PARTIALLY_VERIFIED
    assert verification.evidence[0].evidence_id == 101

    # --------------------------------------------------
    # Criterion score
    # --------------------------------------------------

    criterion = CriterionScore(
        criterion_id=401,
        criterion_name="React",
        importance=30,
        candidate_score=90,
        evidence_references=[
            101,
            102,
        ],
        explanation="React is supported by project and repository evidence.",
    )

    assert criterion.criterion_id == 401
    assert criterion.evidence_references == [101, 102]

    # --------------------------------------------------
    # Match explanation
    # --------------------------------------------------

    explanation = MatchExplanation(
        strengths=[
            "Strong React evidence",
        ],
        gaps=[
            "Limited production experience evidence",
        ],
        evidence_references=[
            101,
            102,
        ],
        verification_summary={
            "verified": 1,
            "partially_verified": 1,
        },
        confidence=0.95,
        reasoning_summary=(
            "The candidate demonstrates strong evidence for the "
            "required React criterion."
        ),
    )

    assert explanation.evidence_references == [101, 102]

    # --------------------------------------------------
    # Candidate match
    # --------------------------------------------------

    match = CandidateMatch(
        match_id=501,
        job_id=7,
        candidate_id=12,
        overall_score=82,
        recommendation="STRONG_MATCH",
        criterion_scores=[
            criterion,
        ],
        strengths=explanation.strengths,
        gaps=explanation.gaps,
        evidence_references=[
            101,
            102,
        ],
        verification_summary={
            "verified": 1,
            "partially_verified": 1,
        },
        confidence=0.95,
        reasoning_summary=explanation.reasoning_summary,
        generated_at=datetime.now(timezone.utc),
        model_version="fallback-v1",
    )

    assert match.match_id == 501
    assert match.job_id == 7
    assert match.candidate_id == 12
    assert match.overall_score == 82
    assert match.criterion_scores[0].criterion_id == 401
    assert match.evidence_references == [101, 102]

    print("Schema tests passed.")


if __name__ == "__main__":
    main()
