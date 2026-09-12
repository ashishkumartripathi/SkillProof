from datetime import datetime, timezone
from typing import Any

from .schemas import CandidateMatch, CriterionScore


UNRESOLVED_BACKEND_CONTRACT_GAP = "UNRESOLVED — BACKEND CONTRACT GAP"


def _get_value(data: dict[str, Any], key: str) -> Any:
    """
    Read a backend-provided field without inventing a fallback value.
    """
    return data.get(key)


def _evidence_ids(candidate: dict[str, Any]) -> set[int]:
    """
    Collect only evidence IDs explicitly supplied by the backend.

    No evidence IDs are generated here.
    """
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
    """
    Return only backend-provided evidence IDs attached to a criterion.

    Any evidence reference that was not supplied by the backend is ignored.
    The adapter never invents evidence IDs.
    """
    references = criterion.get("evidence_references", [])

    return [
        evidence_id
        for evidence_id in references
        if isinstance(evidence_id, int)
        and evidence_id in valid_evidence_ids
    ]


def _verification_statuses(candidate: dict[str, Any]) -> dict[int, str]:
    """
    Build a claim -> verification status mapping from backend data.

    Verification status is treated as backend-authoritative information.
    The AI adapter does not independently mark evidence as verified.
    """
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
    Produce an AI criterion-level analysis score.

    IMPORTANT:
    This score is used only for criterion-level analysis and explanation.

    It MUST NOT be used to calculate or override CandidateMatch.overall_score.

    The authoritative MVP overall score is supplied separately by the
    backend through `backend_match_score`.
    """
    evidence_refs = _criterion_evidence_ids(
        criterion,
        valid_evidence_ids,
    )

    if not evidence_refs:
        return (
            0.0,
            [],
            "Insufficient evidence",
        )

    # Deterministic criterion-level analysis fallback.
    #
    # This value is intentionally NOT used for the authoritative
    # CandidateMatch.overall_score.
    criterion_score = 100.0

    return (
        criterion_score,
        evidence_refs,
        "Backend-provided evidence is available for this criterion.",
    )


def _recommendation(score: float, has_required_gap: bool) -> str:
    """
    Generate an AI recommendation using the authoritative backend score.

    The score itself is never calculated or modified by the AI adapter.
    """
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
    Build a CandidateMatch from backend-provided data.

    IMPORTANT INTEGRATION CONTRACT:

    - `backend_match_score` is authoritative.
    - The AI adapter MUST NOT calculate or override the overall match score.
    - CandidateMatch.overall_score is set directly from backend_match_score.
    - Evidence references may only refer to evidence IDs supplied by the backend.
    - AI criterion-level analysis, explanations, strengths, gaps,
      recommendations, confidence, and verification summaries remain allowed.
    - `match_id`, `candidate_id`, and `job_id` must be supplied by the
      backend/integration layer.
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

    if isinstance(backend_match_score, bool) or not isinstance(
        backend_match_score,
        (int, float),
    ):
        raise ValueError(
            "backend_match_score must be supplied by the backend as "
            "an integer or float."
        )

    if not 0 <= backend_match_score <= 100:
        raise ValueError(
            "backend_match_score must be between 0 and 100."
        )

    # CRITICAL:
    # This is the authoritative backend MVP score.
    #
    # The AI adapter must never calculate a replacement overall score.
    overall_score = float(backend_match_score)

    valid_evidence_ids = _evidence_ids(candidate)

    # The exact criteria field is supplied by the backend integration.
    #
    # UNRESOLVED — BACKEND CONTRACT GAP:
    # Exact JobCriterion collection/input schema.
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
                f"{UNRESOLVED_BACKEND_CONTRACT_GAP}: "
                "criterion_id type/field usage cannot be confirmed."
            )

        if not isinstance(criterion_name, str):
            raise ValueError(
                f"{UNRESOLVED_BACKEND_CONTRACT_GAP}: "
                "criterion_name is not defined by the supplied contract."
            )

        score, evidence_refs, explanation = _criterion_score(
            criterion,
            valid_evidence_ids,
        )

        # Exact required/preferred and importance semantics are not
        # defined in the supplied contract excerpt.
        required = criterion.get("required")
        importance = criterion.get("importance")

        if not isinstance(required, bool):
            raise ValueError(
                f"{UNRESOLVED_BACKEND_CONTRACT_GAP}: "
                "required/preferred criterion representation."
            )

        if not isinstance(importance, (int, float)):
            raise ValueError(
                f"{UNRESOLVED_BACKEND_CONTRACT_GAP}: "
                "criterion importance/weight type."
            )

        criterion_score = CriterionScore(
            criterion_id=criterion_id,
            criterion_name=criterion_name,
            importance=float(importance),
            candidate_score=score,
            evidence_references=evidence_refs,
            explanation=explanation,
        )

        criterion_scores.append(criterion_score)

        # These references have already been validated against the
        # backend-supplied evidence IDs by _criterion_evidence_ids().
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
                gaps.append(
                    f"{criterion_name}: required skill/criterion is not "
                    "supported by supplied evidence."
                )

    # Remove duplicates while preserving order.
    #
    # Every remaining ID is guaranteed to originate from backend evidence
    # because _criterion_evidence_ids() filters against valid_evidence_ids.
    all_evidence_references = list(
        dict.fromkeys(all_evidence_references)
    )

    verification_statuses = _verification_statuses(candidate)

    verification_summary = {
        "statuses": verification_statuses,
        "note": (
            "Verification status is backend-provided and is kept "
            "separate from AI reasoning."
        ),
    }

    if not criteria:
        reasoning_summary = (
            "Insufficient criterion-level evidence for detailed AI analysis; "
            "authoritative backend match score retained."
        )
    elif has_required_gap:
        reasoning_summary = (
            "Candidate has one or more required criteria without "
            "sufficient supplied evidence; authoritative backend "
            "match score retained."
        )
    else:
        reasoning_summary = (
            "AI criterion-level analysis generated from backend-provided "
            "criteria and evidence; authoritative backend match score "
            "retained."
        )

    # Confidence describes the AI analysis, not a recalculated match score.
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

        # AUTHORITATIVE BACKEND SCORE.
        # Never calculate or override this value in the AI adapter.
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

        model_version="ai-matcher-v1",
    )