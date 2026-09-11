from matching_adapter import build_candidate_match


candidate = {
    "candidate_id": 12,
    "evidence": [
        {
            "evidence_id": 101,
            "source_type": "project",
            "description": "Backend API project",
        },
        {
            "evidence_id": 102,
            "source_type": "github",
            "description": "Repository evidence",
        },
    ],
    "verification_results": [],
}


job = {
    "job_id": 7,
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


assert match.candidate_id == 12
assert match.job_id == 7
assert match.match_id == 501

assert 0 <= match.overall_score <= 100

assert len(match.criterion_scores) == 2

assert match.evidence_references == [101, 102]

assert 101 in match.evidence_references
assert 102 in match.evidence_references

assert match.generated_at is not None
assert match.model_version == "mock-matcher-v1"

print("\nMatching adapter test passed.\n")

print("CandidateMatch:")
print(match.model_dump_json(indent=2))
