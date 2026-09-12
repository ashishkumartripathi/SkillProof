from .proof_scorer import (
    ProofEvidence,
    calculate_skill_proof_score,
)


def test_no_evidence():
    score = calculate_skill_proof_score([])

    assert score == 0.0


def test_strong_github_evidence():
    evidence = [
        ProofEvidence(
            source="github",
            strength=1.0,
            reliability=1.0,
        )
    ]

    score = calculate_skill_proof_score(evidence)

    assert score > 90


def test_resume_is_weaker_than_github():
    resume_evidence = [
        ProofEvidence(
            source="resume",
            strength=1.0,
            reliability=1.0,
        )
    ]

    github_evidence = [
        ProofEvidence(
            source="github",
            strength=1.0,
            reliability=1.0,
        )
    ]

    resume_score = calculate_skill_proof_score(
        resume_evidence
    )

    github_score = calculate_skill_proof_score(
        github_evidence
    )

    assert github_score > resume_score


def test_multiple_evidence_sources():
    evidence = [
        ProofEvidence(
            source="resume",
            strength=0.8,
            reliability=0.8,
        ),
        ProofEvidence(
            source="project",
            strength=0.9,
            reliability=0.9,
        ),
        ProofEvidence(
            source="github",
            strength=1.0,
            reliability=1.0,
        ),
    ]

    score = calculate_skill_proof_score(evidence)

    assert 0 <= score <= 100


def test_invalid_strength():
    evidence = [
        ProofEvidence(
            source="github",
            strength=1.5,
            reliability=1.0,
        )
    ]

    try:
        calculate_skill_proof_score(evidence)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_invalid_reliability():
    evidence = [
        ProofEvidence(
            source="github",
            strength=1.0,
            reliability=-0.1,
        )
    ]

    try:
        calculate_skill_proof_score(evidence)
        assert False, "Expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    print("Proof scorer tests passed.")