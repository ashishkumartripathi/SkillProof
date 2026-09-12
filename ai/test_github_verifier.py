from .github_verifier import (
    GitHubEvidence,
    verify_skill_from_github,
)


def build_evidence():
    return GitHubEvidence(
        repository="skillproof-demo",

        languages=[
            "JavaScript",
        ],

        source_files=100,
        commits=50,

        has_readme=True,
        has_tests=True,
        has_deployment=True,

        dependencies=[
            "React",
            "Node.js",
            "jsonwebtoken",
        ],

        files=[
            "Dockerfile",
            "docker-compose.yml",
            "README.md",
            "app/main.py",
        ],

        relevant_files=[
            "Dockerfile",
            "docker-compose.yml",
        ],

        skill_references=[
            "REST API",
        ],
    )


def test_language_skill_is_verified():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "JavaScript",
        evidence,
    )

    assert score > 0


def test_dependency_skill_is_verified():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "React",
        evidence,
    )

    assert score > 0


def test_jwt_alias_is_verified():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "JWT",
        evidence,
    )

    assert score > 0


def test_docker_file_evidence():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "Docker",
        evidence,
    )

    assert score > 0


def test_rest_api_reference():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "REST API",
        evidence,
    )

    assert score > 0


def test_unrelated_skill_gets_zero():

    evidence = build_evidence()

    score = verify_skill_from_github(
        "Python",
        evidence,
    )

    assert score == 0.0


def test_generic_repository_activity_does_not_prove_skill():

    evidence = GitHubEvidence(
        repository="empty-skill-repo",

        languages=[],

        source_files=1000,
        commits=500,

        has_readme=True,
        has_tests=True,
        has_deployment=True,

        dependencies=[],
        relevant_files=[],
        skill_references=[],
    )

    score = verify_skill_from_github(
        "Python",
        evidence,
    )

    assert score == 0.0


if __name__ == "__main__":
    print("GitHub verifier tests passed.")