SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",

    "react.js": "React",
    "reactjs": "React",
    "react": "React",

    "nodejs": "Node.js",
    "node js": "Node.js",
    "node.js": "Node.js",

    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",

    "mongo": "MongoDB",
    "mongodb": "MongoDB",

    "py": "Python",
    "python": "Python",

    "ts": "TypeScript",
    "typescript": "TypeScript",

    "fast api": "FastAPI",
    "fastapi": "FastAPI",

    "rest api": "REST API",
    "rest apis": "REST API",
}


def normalize_skill(skill_name: str) -> str:
    """
    Convert a skill name into its canonical form.
    """

    cleaned = skill_name.strip().lower()

    return SKILL_ALIASES.get(
        cleaned,
        skill_name.strip()
    )


def normalize_skills(skills: list[str]) -> list[str]:
    """
    Normalize a list of skills and remove duplicates.
    """

    normalized = []

    for skill in skills:
        canonical = normalize_skill(skill)

        if canonical not in normalized:
            normalized.append(canonical)

    return normalized
