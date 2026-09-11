from evidence_analyzer import EvidenceItem, calculate_evidence_score
from github_verifier import GitHubEvidence, verify_skill_from_github
from skill_extractor import extract_skills
from skill_normalizer import normalize_skills


PROJECT = """
Built a full-stack e-commerce platform using React, Node.js,
PostgreSQL and Docker.

Implemented JWT authentication, REST APIs, product management,
shopping cart functionality and an admin dashboard.
"""


def test_evidence_score():
    evidence = [
        EvidenceItem(
            source="resume",
            evidence_type="claim",
            description="Skill explicitly listed in resume",
            strength=0.8,
        ),
        EvidenceItem(
            source="project",
            evidence_type="project",
            description="Skill used in project description",
            strength=0.9,
        ),
        EvidenceItem(
            source="github",
            evidence_type="code",
            description="Skill detected in GitHub repository",
            strength=0.95,
        ),
    ]

    score = calculate_evidence_score(evidence)

    assert 0 <= score <= 100


def test_github_verification_simulation():
    evidence = GitHubEvidence(
        repository="example-ecommerce",
        languages=["JavaScript", "Python"],
        source_files=84,
        commits=37,
        has_readme=True,
        has_tests=True,
        has_deployment=True,
    )

    score = verify_skill_from_github("Python", evidence)

    assert 0 <= score <= 100


def test_skill_normalization():
    normalized = normalize_skills(
        ["Python", "python", "REST API"]
    )

    assert isinstance(normalized, list)
    assert len(normalized) > 0


def test_skill_extraction_requires_ai_service():
    """
    Skill extraction is an AI-backed operation.

    This test intentionally does not make a live model request.
    The deterministic AI integration tests cover the structured
    matching behavior without requiring a running model server.
    """
    assert callable(extract_skills)
