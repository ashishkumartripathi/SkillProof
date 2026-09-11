from pydantic import BaseModel


class GitHubEvidence(BaseModel):
    repository: str
    languages: list[str]
    source_files: int
    commits: int
    has_readme: bool
    has_tests: bool
    has_deployment: bool


def verify_skill_from_github(
    skill: str,
    evidence: GitHubEvidence,
) -> float:
    """
    Estimate how strongly a GitHub repository supports a skill.

    This is the initial deterministic prototype.
    """

    score = 0.0

    normalized_skill = skill.lower()

    languages = [
        language.lower()
        for language in evidence.languages
    ]

    # Strongest signal:
    # the repository actually uses the claimed technology.
    if normalized_skill in languages:
        score += 40

    # Actual source files provide implementation evidence.
    if evidence.source_files > 0:
        score += 20

    # Commits provide evidence of actual contribution.
    if evidence.commits > 0:
        score += 15

    # Documentation supports the claim but is weaker than code.
    if evidence.has_readme:
        score += 5

    # Tests provide stronger implementation evidence.
    if evidence.has_tests:
        score += 10

    # Deployment provides additional proof of practical usage.
    if evidence.has_deployment:
        score += 10

    return min(score, 100.0)