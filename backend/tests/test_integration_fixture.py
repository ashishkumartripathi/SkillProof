import json
from pathlib import Path
from types import SimpleNamespace

from backend.app.services.match_service import calculate_match_score


FIXTURE_PATH = (
    Path(__file__).parent
    / "fixtures"
    / "integration_fixture.json"
)


def load_fixture():
    with FIXTURE_PATH.open(
        "r",
        encoding="utf-8-sig",
    ) as file:
        return json.load(file)


def make_required_skill(name, importance, required_level):
    return SimpleNamespace(
        skill=SimpleNamespace(name=name),
        importance=importance,
        required_level=required_level,
    )


def test_integration_fixture_matches_backend_score():
    fixture = load_fixture()

    candidate_skills = fixture["candidate"]["skills"]

    required_skills = [
        make_required_skill(
            skill["name"],
            skill["importance"],
            skill["required_level"],
        )
        for skill in fixture["opportunity"]["required_skills"]
    ]

    actual_score = calculate_match_score(
        candidate_skills,
        required_skills,
    )

    expected_score = fixture[
        "expected_backend_match"
    ]["match_score"]

    assert actual_score == expected_score
