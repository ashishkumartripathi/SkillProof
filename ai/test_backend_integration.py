from matching_adapter import build_candidate_match


def test_backend_authoritative_score_is_preserved():
    candidate = {
        "candidate_id": 1,
        "evidence": [
            {
                "evidence_id": 101,
                "source_type": "project",
                "description": "Backend API project",
            },
            {
                "evidence_id": 102,
                "source_type": "repository",
                "description": "Repository evidence",
            },
        ],
        "verification_results": [],
    }

    job = {
        "job_id": 1,
        "criteria": [
            {
                "criterion_id": 401,
                "criterion_name": "Python",
                "required": True,
                "importance": 70,
                "evidence_references": [101],
            },
            {
                "criterion_id": 402,
                "criterion_name": "Docker",
                "required": False,
                "importance": 30,
                "evidence_references": [102],
            },
        ],
    }

    match = build_candidate_match(
        candidate=candidate,
        job=job,
        match_id=501,
        backend_match_score=26,
    )

    assert match.overall_score == 26.0
    assert match.match_id == 501
    assert match.job_id == 1
    assert match.candidate_id == 1

    assert match.evidence_references == [101, 102]

    # Criterion scores are AI enrichment and must not replace
    # the backend's authoritative overall score.
    assert all(
        criterion.candidate_score == 100.0
        for criterion in match.criterion_scores
    )


def test_backend_score_zero_is_preserved():
    candidate = {
        "candidate_id": 1,
        "evidence": [],
        "verification_results": [],
    }

    job = {
        "job_id": 1,
        "criteria": [],
    }

    match = build_candidate_match(
        candidate=candidate,
        job=job,
        match_id=502,
        backend_match_score=0,
    )

    assert match.overall_score == 0.0


def test_backend_score_is_rejected_when_out_of_range():
    candidate = {
        "candidate_id": 1,
        "evidence": [],
    }

    job = {
        "job_id": 1,
        "criteria": [],
    }

    try:
        build_candidate_match(
            candidate=candidate,
            job=job,
            match_id=503,
            backend_match_score=101,
        )
    except ValueError as exc:
        assert "between 0 and 100" in str(exc)
    else:
        raise AssertionError("Expected ValueError for invalid score")
