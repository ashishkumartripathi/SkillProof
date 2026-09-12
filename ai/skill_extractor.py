from openai import OpenAI

from .config import (
    AI_API_KEY,
    AI_BASE_URL,
    AI_MODEL_NAME,
    AI_TEMPERATURE,
)

from .prompts import SKILL_EXTRACTION_SYSTEM_PROMPT

from .schemas import SkillExtractionResult


client = OpenAI(
    base_url=AI_BASE_URL,
    api_key=AI_API_KEY,
)


def extract_skills(
    project_description: str,
) -> SkillExtractionResult:

    if not project_description.strip():
        raise ValueError(
            "Project description cannot be empty."
        )

    response = client.chat.completions.create(
        model=AI_MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SKILL_EXTRACTION_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    "Extract the concrete skills demonstrated "
                    "in this project:\n\n"
                    + project_description
                ),
            },
        ],
        temperature=AI_TEMPERATURE,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "skill_extraction",
                "schema": SkillExtractionResult.model_json_schema(),
            },
        },
    )

    content = response.choices[0].message.content

    return SkillExtractionResult.model_validate_json(content)