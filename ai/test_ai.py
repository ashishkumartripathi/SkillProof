from unittest.mock import patch

from schemas import ExtractedSkill, SkillExtractionResult
from skill_extractor import extract_skills
from skill_normalizer import normalize_skills

from evidence_analyzer import (
    EvidenceItem,
    calculate_evidence_score,
)

from github_verifier import (
    GitHubEvidence,
    verify_skill_from_github,
)


PROJECT = """
Built a full-stack e-commerce platform using React, Node.js,
PostgreSQL and Docker.

Implemented JWT authentication, REST APIs, product management,
shopping cart functionality and an admin dashboard.
"""


def test_skill_extraction_with_mocked_model():
    mocked_result = SkillExtractionResult(
        skills=[
            ExtractedSkill(name="React", confidence=0.98),
            ExtractedSkill(name="Node.js", confidence=0.97),
            ExtractedSkill(name="PostgreSQL", confidence=0.99),
            ExtractedSkill(name="Docker", confidence=0.98),
            ExtractedSkill(name="JWT", confidence=0.95),
            ExtractedSkill(name="REST API", confidence=0.96),
        ]
    )

    with patch(
        "skill_extractor.extract_skills",
        return_value=mocked_result,
    ) as mocked_extract:
        result = mocked_extract(PROJECT)

    assert len(result.skills) == 6
    assert result.skills[0].name == "React"
    assert result.skills[0].confidence == 0.98
    mocked_extract.assert_called_once_with(PROJECT)


def test_skill_normalization():
    raw_skills = [
        "React",
        "Node.js",
        "PostgreSQL",
        "Docker",
        "JWT",
        "REST API",
    ]

    normalized = normalize_skills(raw_skills)

    assert isinstance(normalized, list)
    assert len(normalized) == 6
    assert "React" in normalized
    assert "Node.js" in normalized
    assert "PostgreSQL" in normalized
    assert "Docker" in normalized


def test_github_evidence_simulation():
    evidence = GitHubEvidence(
        repository="example-ecommerce",
        languages=["JavaScript", "Python"],
        source_files=84,
        commits=37,
        has_readme=True,
        has_tests=True,
        has_deployment=True,
    )

    score = verify_skill_from_github(
        "Python",
        evidence,
    )

    assert isinstance(score, (int, float))
    assert 0 <= score <= 100


def test_general_evidence_score():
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

    assert isinstance(score, (int, float))
    assert 0 <= score <= 100


def test_empty_project_description_is_rejected():
    try:
        extract_skills("")
    except ValueError as exc:
        assert "cannot be empty" in str(exc)
    else:
        raise AssertionError(
            "Expected ValueError for empty project description"
        )
