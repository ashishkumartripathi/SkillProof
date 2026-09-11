from openai import OpenAI

from schemas import SkillExtractionResult


BASE_URL = "http://localhost:1234/v1"
MODEL_NAME = "google/gemma-4-12b-qat"


client = OpenAI(
    base_url=BASE_URL,
    api_key="lm-studio",
)


SYSTEM_PROMPT = """
You are SkillProof's AI skill extraction engine.

Your job is to extract ONLY concrete, technically meaningful skills
that are explicitly supported by the project description.

IMPORTANT RULES:

1. Extract technologies, programming languages, frameworks,
   databases, libraries, developer tools, APIs, platforms,
   and clearly identifiable technical practices.

2. DO NOT extract generic job categories or broad abilities such as:
   - Frontend Development
   - Backend Development
   - Full-stack Development
   - Software Development
   - Programming
   - Web Development

3. Do not extract vague concepts such as:
   - Problem Solving
   - Teamwork
   - Communication
   unless they are explicitly required as a concrete skill.

4. Extract a skill only when the project description provides
   evidence for it.

5. Prefer the actual technology over a generic category.

   Example:
   "Built a frontend using React"
   → React

   NOT:
   → Frontend Development

6. Do not infer technologies that are not mentioned.

7. Avoid duplicates.

8. Use concise canonical names.

   Examples:
   JavaScript
   React
   Node.js
   PostgreSQL
   MongoDB
   Docker
   REST API
   JWT
   Python
   FastAPI

9. Do not expand a technology into a generic concept.

   Example:
   "Docker"
   → Docker

   Do NOT additionally return:
   → Containerization

10. Do not return a parent technology when a more specific
    technology is explicitly identified.

    Example:
    "PostgreSQL"
    → PostgreSQL

    Do NOT additionally return:
    → SQL

11. Confidence must represent how strongly the project description
    supports the skill.

    Use approximately:
    0.95 - 1.00 = explicitly and clearly mentioned
    0.80 - 0.94 = strongly supported
    0.60 - 0.79 = reasonably supported but less explicit

12. Do not give every skill a confidence of 1.00 unless the evidence
    is genuinely explicit.

13. Return ONLY the structured skill extraction result.
Do not provide explanations.
"""


def extract_skills(project_description: str) -> SkillExtractionResult:

    if not project_description.strip():
        raise ValueError("Project description cannot be empty.")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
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
        temperature=0,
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