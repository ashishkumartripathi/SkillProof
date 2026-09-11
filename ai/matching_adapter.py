from datetime import datetime, timezone
from typing import Any

from schemas import CandidateMatch, CriterionScore


def _evidence_ids(candidate: dict[str, Any]) -> set[int]:
    """Collect only evidence IDs explicitly supplied by the backend."""
    result: set[int] = set()

    for evidence in candidate.get("evidence", []):
        if isinstance(evidence, dict):
            evidence_id = evidence.get("evidence_id")
            if isinstance(evidence_id, int):
                result.add(evidence_id)

    return result


def _criterion_evidence_ids(
    criterion: dict[str, Any],
    valid_evidence_ids: set[int],
) -> list[int]:
    """Keep only backend-owned evidence IDs."""
    references = criterion.get("evidence_references", [])

    return [
        evidence_id
        for evidence_id in references
        if isinstance(evidence_id, int)
        and evidence_id in valid_evidence_ids
    ]


def _verification_statuses(candidate: dict[str, Any]) -> dict[int, str]:
    """Read verification statuses supplied by the backend."""
    result: dict[int, str] = {}

    for verification in candidate.get("verification_results", []):
        if not isinstance(verification, dict):
            continue

        claim_id = verification.get("claim_id")
        status = verification.get("status")

        if isinstance(claim_id, int) and isinstance(status, str):
            result[claim_id] = status

    return result


def _criterion_score(
    criterion: dict[str, Any],
    valid_evidence_ids: set[int],
) -> tuple[float, list[int], str]:
    """
    Produce an explanatory criterion score.

    The criterion score is intentionally only an AI-side enrichment.
    The authoritative overall match score comes from the backend.
    """
    evidence_refs = _criterion_evidence_ids(
        criterion,
        valid_evidence_ids,
    )

    if not evidence_refs:
        return 0.0, [], "Insufficient evidence"

    return (
        100.0,
        evidence_refs,
        "Backend-provided evidence is available for this criterion.",
    )


def _recommendation(score: float, has_required_gap: bool) -> str:
    """Generate a demo recommendation from the authoritative score."""
    if has_required_gap:
        return "REVIEW_REQUIRED"

    if score >= 80:
        return "STRONG_MATCH"

    if score >= 60:
        return "MATCH"

    return "REVIEW_REQUIRED"


def build_candidate_match(
    *,
    candidate: dict[str, Any],
    job: dict[str, Any],
    match_id: int,
    backend_match_score: int | float,
) -> CandidateMatch:
    """
    Build CandidateMatch using the backend's authoritative match score.

    The AI adapter may enrich the match with explanations, criterion
    evidence, strengths, gaps, recommendation, and confidence, but it
    never recalculates or overrides the backend overall score.
    """
    candidate_id = candidate.get("candidate_id")
    job_id = job.get("job_id")

    if not isinstance(candidate_id, int):
        raise ValueError(
            "candidate_id must be supplied by the backend as an integer."
        )

    if not isinstance(job_id, int):
        raise ValueError(
            "job_id must be supplied by the backend as an integer."
        )

    if not isinstance(match_id, int):
        raise ValueError(
            "match_id must be supplied by the backend as an integer."
        )

    if not isinstance(backend_match_score, (int, float)):
        raise ValueError(
            "backend_match_score must be supplied by the backend."
        )

    if not 0 <= backend_match_score <= 100:
        raise ValueError(
            "backend_match_score must be between 0 and 100."
        )

    overall_score = float(backend_match_score)

    valid_evidence_ids = _evidence_ids(candidate)
    criteria = job.get("criteria", [])

    criterion_scores: list[CriterionScore] = []
    strengths: list[str] = []
    gaps: list[str] = []
    all_evidence_references: list[int] = []

    has_required_gap = False

    for criterion in criteria:
        if not isinstance(criterion, dict):
            continue

        criterion_id = criterion.get("criterion_id")
        criterion_name = criterion.get("criterion_name")

        if not isinstance(criterion_id, int):
            raise ValueError(
                "criterion_id must be supplied by the backend as an integer."
            )

        if not isinstance(criterion_name, str):
            raise ValueError(
                "criterion_name must be supplied by the backend."
            )

        score, evidence_refs, explanation = _criterion_score(
            criterion,
            valid_evidence_ids,
        )

        required = criterion.get("required", False)
        importance = criterion.get("importance", 0)

        if not isinstance(required, bool):
            raise ValueError("criterion required field must be boolean.")

        if not isinstance(importance, (int, float)):
            raise ValueError(
                "criterion importance must be numeric."
            )

        criterion_scores.append(
            CriterionScore(
                criterion_id=criterion_id,
                criterion_name=criterion_name,
                importance=float(importance),
                candidate_score=score,
                evidence_references=evidence_refs,
                explanation=explanation,
            )
        )

        all_evidence_references.extend(evidence_refs)

        if evidence_refs:
            strengths.append(
                f"{criterion_name}: supporting evidence available."
            )
        else:
            gaps.append(
                f"{criterion_name}: Insufficient evidence."
            )

            if required:
                has_required_gap = True

    all_evidence_references = list(
        dict.fromkeys(all_evidence_references)
    )

    verification_statuses = _verification_statuses(candidate)

    verification_summary = {
        "statuses": verification_statuses,
        "note": (
            "Verification status is backend-provided and remains "
            "separate from AI reasoning."
        ),
    }

    if not criteria:
        reasoning_summary = "Insufficient evidence"
    elif has_required_gap:
        reasoning_summary = (
            "Candidate has one or more required criteria without "
            "sufficient supplied evidence."
        )
    else:
        reasoning_summary = (
            "AI enrichment generated from backend-provided "
            "criteria and evidence."
        )

    confidence = (
        0.40
        if overall_score < 40
        else 0.70
        if overall_score < 70
        else 0.90
    )

    return CandidateMatch(
        match_id=match_id,
        job_id=job_id,
        candidate_id=candidate_id,
        overall_score=overall_score,
        recommendation=_recommendation(
            overall_score,
            has_required_gap,
        ),
        criterion_scores=criterion_scores,
        strengths=list(dict.fromkeys(strengths)),
        gaps=list(dict.fromkeys(gaps)),
        evidence_references=all_evidence_references,
        verification_summary=verification_summary,
        confidence=confidence,
        reasoning_summary=reasoning_summary,
        generated_at=datetime.now(timezone.utc),
        model_version="mock-matcher-v1",
    )
