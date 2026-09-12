from .skill_extractor import extract_skills
from .skill_normalizer import normalize_skills

from .evidence_analyzer import (
    EvidenceItem,
    calculate_evidence_score,
)

from .github_verifier import (
    GitHubEvidence,
    verify_skill_from_github,
)


project = """
Built a full-stack e-commerce platform using React, Node.js,
PostgreSQL and Docker.

Implemented JWT authentication, REST APIs, product management,
shopping cart functionality and an admin dashboard.
"""


# --------------------------------------------------
# 1. AI SKILL EXTRACTION
# --------------------------------------------------

result = extract_skills(project)

raw_skills = [
    skill.name
    for skill in result.skills
]


print("\nSkillProof AI - Extracted Skills\n")

for skill in result.skills:
    print(
        f"- {skill.name}: "
        f"{skill.confidence:.2f}"
    )


# --------------------------------------------------
# 2. SKILL NORMALIZATION
# --------------------------------------------------

normalized_skills = normalize_skills(raw_skills)

print("\nNormalized Skills\n")

for skill in normalized_skills:
    print(f"- {skill}")


# --------------------------------------------------
# 3. GITHUB EVIDENCE SIMULATION
# --------------------------------------------------

github_evidence = GitHubEvidence(
    repository="example-ecommerce",

    languages=[
        "JavaScript",
    ],

    source_files=84,
    commits=37,

    has_readme=True,
    has_tests=True,
    has_deployment=True,

    dependencies=[
        "React",
        "Node.js",
        "PostgreSQL",
        "jsonwebtoken",
    ],

    relevant_files=[
        "Dockerfile",
        "docker-compose.yml",
    ],

    skill_references=[
        "REST API",
    ],
)


print("\nGitHub Evidence\n")


for skill in normalized_skills:

    github_score = verify_skill_from_github(
        skill,
        github_evidence,
    )

    print(
        f"- {skill}: "
        f"{github_score}/100 GitHub evidence"
    )


# --------------------------------------------------
# 4. GENERAL EVIDENCE SCORE
# --------------------------------------------------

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


print("\nSkillProof Evidence Score\n")
print(f"Score: {score}/100")