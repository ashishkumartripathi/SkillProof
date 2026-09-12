from ai.skill_extractor import extract_skills
from ai.skill_normalizer import normalize_skills


def extract_project_skills(description: str) -> list[dict]:
    """
    Extract and normalize skills from a project description.

    Returns:
        [
            {
                "name": "Python",
                "confidence": 0.95
            },
            ...
        ]
    """

    result = extract_skills(description)

    raw_skills = [
        skill.name
        for skill in result.skills
    ]

    normalized_names = normalize_skills(raw_skills)

    confidence_by_name = {}

    for skill in result.skills:
        normalized_name = normalize_skills([skill.name])[0]

        confidence_by_name[normalized_name] = skill.confidence

    return [
        {
            "name": skill_name,
            "confidence": confidence_by_name.get(
                skill_name,
                0.0,
            ),
        }
        for skill_name in normalized_names
    ]