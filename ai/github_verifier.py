from pydantic import BaseModel


class GitHubEvidence(BaseModel):
    repository: str
    languages: list[str]
    source_files: int
    commits: int
    has_readme: bool
    has_tests: bool
    has_deployment: bool

    dependencies: list[str] = []
    relevant_files: list[str] = []
    skill_references: list[str] = []


SKILL_ALIASES = {
    "jwt": {
        "jwt",
        "json web token",
        "json web tokens",
        "jsonwebtoken",
    },
    "javascript": {
        "javascript",
        "js",
    },
    "react": {
        "react",
        "reactjs",
        "react.js",
    },
    "node.js": {
        "node.js",
        "nodejs",
        "node",
    },
    "rest api": {
        "rest api",
        "rest",
        "restful api",
    },
    "docker": {
        "docker",
        "dockerfile",
        "docker compose",
        "docker-compose",
    },
}


def _skill_matches(skill: str, value: str) -> bool:
    """
    Return True when two skill names represent the same skill.
    """

    skill_key = skill.strip().lower()
    value_key = value.strip().lower()

    skill_aliases = SKILL_ALIASES.get(
        skill_key,
        {skill_key},
    )

    value_aliases = SKILL_ALIASES.get(
        value_key,
        {value_key},
    )

    return bool(
        skill_aliases.intersection(value_aliases)
    )


def verify_skill_from_github(
    skill: str,
    evidence: GitHubEvidence,
) -> float:
    """
    Estimate how strongly a GitHub repository supports a claimed skill.

    IMPORTANT:
    Generic repository activity cannot prove a skill.

    Skill-specific evidence must exist first:
    - repository language
    - relevant file
    - relevant dependency
    - explicit skill reference

    Generic signals such as commits, README, tests and deployment
    can only strengthen existing skill-specific evidence.
    """

    normalized_skill = skill.strip().lower()

    languages = {
        language.strip().lower()
        for language in evidence.languages
    }

    files = {
        file.strip().lower()
        for file in evidence.relevant_files
    }

    dependencies = {
        dependency.strip().lower()
        for dependency in evidence.dependencies
    }

    skill_references = {
        reference.strip().lower()
        for reference in evidence.skill_references
    }

    # --------------------------------------------------
    # 1. DETERMINE WHETHER SKILL-SPECIFIC EVIDENCE EXISTS
    # --------------------------------------------------

    skill_evidence = False
    score = 0.0

    # Direct language evidence
    if normalized_skill in languages:
        skill_evidence = True
        score += 40

    # Explicit skill reference
    if any(
        _skill_matches(normalized_skill, reference)
        for reference in skill_references
    ):
        skill_evidence = True
        score += 30

    # --------------------------------------------------
    # 2. FILE-BASED EVIDENCE
    # --------------------------------------------------

    if normalized_skill == "docker":
        docker_files = {
            "dockerfile",
            "docker-compose.yml",
            "docker-compose.yaml",
        }

        if any(
            file in docker_files
            or file.endswith("/dockerfile")
            or file.endswith("/docker-compose.yml")
            or file.endswith("/docker-compose.yaml")
            for file in files
        ):
            skill_evidence = True
            score += 40

    # Generic programming-language file evidence
    language_file_extensions = {
        "python": {".py"},
        "javascript": {".js", ".jsx"},
        "typescript": {".ts", ".tsx"},
        "java": {".java"},
        "c++": {".cpp", ".cc", ".cxx", ".hpp"},
        "c": {".c", ".h"},
        "go": {".go"},
        "rust": {".rs"},
    }

    extensions = language_file_extensions.get(normalized_skill, set())

    if extensions:
        if any(
            any(file.endswith(extension) for extension in extensions)
            for file in files
        ):
            skill_evidence = True
            score += 30

    # --------------------------------------------------
    # 3. DEPENDENCY EVIDENCE
    # --------------------------------------------------

    dependency_aliases = {
        "jwt": {
            "jwt",
            "jsonwebtoken",
            "json-web-token",
            "json web token",
        },
        "react": {
            "react",
            "react-dom",
        },
        "node.js": {
            "node",
            "nodejs",
        },
        "fastapi": {
            "fastapi",
        },
        "django": {
            "django",
        },
        "flask": {
            "flask",
        },
        "postgresql": {
            "postgresql",
            "psycopg2",
            "psycopg2-binary",
        },
        "docker": {
            "docker",
            "docker-compose",
        },
    }

    aliases = dependency_aliases.get(
        normalized_skill,
        {normalized_skill},
    )

    if aliases.intersection(dependencies):
        skill_evidence = True
        score += 30

    # --------------------------------------------------
    # 4. NO SKILL-SPECIFIC EVIDENCE = ZERO
    # --------------------------------------------------

    if not skill_evidence:
        return 0.0

    # --------------------------------------------------
    # 5. GENERIC REPOSITORY SIGNALS
    #
    # These may strengthen an already-supported skill,
    # but can NEVER create skill evidence.
    # --------------------------------------------------

    if evidence.source_files > 0:
        score += 5

    if evidence.commits > 0:
        score += 5

    if evidence.has_readme:
        score += 5

    if evidence.has_tests:
        score += 5

    if evidence.has_deployment:
        score += 5

    return min(score, 100.0)