from types import SimpleNamespace

from backend.app.services.match_service import calculate_match_score


def make_required_skill(name: str, importance: int, required_level: int):
    return SimpleNamespace(
        skill=SimpleNamespace(name=name),
        importance=importance,
        required_level=required_level,
    )


def test_weighted_match_score():
    candidate_skills = [
        {"name": "Python", "score": 50},
        {"name": "SQL", "score": 20},
    ]

    required_skills = [
        make_required_skill("Python", 60, 50),
        make_required_skill("SQL", 40, 40),
    ]

    assert calculate_match_score(
        candidate_skills,
        required_skills,
    ) == 80


def test_missing_skill_gets_zero_fit():
    candidate_skills = [
        {"name": "Python", "score": 100},
    ]

    required_skills = [
        make_required_skill("Python", 50, 100),
        make_required_skill("SQL", 50, 100),
    ]

    assert calculate_match_score(
        candidate_skills,
        required_skills,
    ) == 50


def test_match_score_is_capped_at_100():
    candidate_skills = [
        {"name": "Python", "score": 100},
    ]

    required_skills = [
        make_required_skill("Python", 100, 20),
    ]

    assert calculate_match_score(
        candidate_skills,
        required_skills,
    ) == 100


def test_empty_requirements_return_zero():
    candidate_skills = [
        {"name": "Python", "score": 100},
    ]

    assert calculate_match_score(
        candidate_skills,
        [],
    ) == 0


def test_zero_total_importance_returns_zero():
    candidate_skills = [
        {"name": "Python", "score": 100},
    ]

    required_skills = [
        make_required_skill("Python", 0, 20),
    ]

    assert calculate_match_score(
        candidate_skills,
        required_skills,
    ) == 0
