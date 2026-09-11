from datetime import datetime, timezone
from typing import Any

from schemas import CandidateMatch, CriterionScore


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
    Return backend-provided evidence IDs attached to a criterion.

    Invalid/non-backend IDs are ignored rather than invented.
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

    The exact VerificationResult input structure is not currently present
    in the supplied api-contract.md excerpt.

    UNRESOLVED — BACKEND CONTRACT GAP:
    Exact verification result input schema.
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
    Deterministic evidence-based criterion score.

    IMPORTANT:
    The authoritative backend scoring formula is NOT present in the
    supplied api-contract.md excerpt.

    Therefore this function deliberately does not claim to implement
    the backend's authoritative scoring semantics.

    UNRESOLVED — BACKEND CONTRACT GAP:
    Exact criterion scoring semantics.
    Exact candidate_score definition.
    Exact importance/weight semantics.
    Exact required/preferred representation.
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

    # This is explicitly a deterministic MOCK fallback.
    # It is NOT the authoritative backend scoring formula.
    mock_score = 100.0

    return (
        mock_score,
        evidence_refs,
        "Backend-provided evidence is available for this criterion.",
    )


def _recommendation(score: float, has_required_gap: bool) -> str:
    """
    Deterministic demo recommendation.

    UNRESOLVED — BACKEND CONTRACT GAP:
    Authoritative recommendation enum and thresholds.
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
) -> CandidateMatch:
    """
    Build a deterministic/mock CandidateMatch from backend-provided data.

    The adapter never creates evidence IDs.

    `match_id` must be supplied by the backend/integration layer.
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

    valid_evidence_ids = _evidence_ids(candidate)

    # The exact criteria field is not defined in the supplied contract.
    #
    # UNRESOLVED — BACKEND CONTRACT GAP:
    # Exact JobCriterion collection/input schema.
    criteria = job.get("criteria", [])

    criterion_scores: list[CriterionScore] = []
    strengths: list[str] = []
    gaps: list[str] = []
    all_evidence_references: list[int] = []

    weighted_score_total = 0.0
    importance_total = 0.0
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
        # defined in the supplied excerpt.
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

        weighted_score_total += score * float(importance)
        importance_total += float(importance)

    if importance_total > 0:
        overall_score = round(
            weighted_score_total / importance_total,
            2,
        )
    else:
        overall_score = 0.0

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
        reasoning_summary = "Insufficient evidence"
    elif has_required_gap:
        reasoning_summary = (
            "Candidate has one or more required criteria without "
            "sufficient supplied evidence."
        )
    else:
        reasoning_summary = (
            "Deterministic mock matching based on backend-provided "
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