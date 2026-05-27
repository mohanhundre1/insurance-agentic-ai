"""Decision Agent — combines coverage + fraud into a final decision."""
from __future__ import annotations

from ..schemas.claim import AgentState, ClaimStatus, Decision
from ..utils.config import settings
from ..utils.logging import get_logger

log = get_logger(__name__)


def decision_agent(state: AgentState) -> AgentState:
    if state.errors:
        state.decision = Decision(
            status=ClaimStatus.HUMAN_REVIEW,
            reason=f"Upstream errors: {state.errors}",
            requires_human=True,
        )
        return state

    coverage = state.coverage
    fraud = state.fraud

    if coverage is None or fraud is None:
        state.decision = Decision(
            status=ClaimStatus.HUMAN_REVIEW,
            reason="Missing coverage or fraud assessment.",
            requires_human=True,
        )
        return state

    # High fraud — always human review.
    if fraud.fraud_score >= settings.fraud_threshold:
        state.decision = Decision(
            status=ClaimStatus.HUMAN_REVIEW,
            reason=f"Fraud score {fraud.fraud_score:.2f} ≥ threshold "
            f"{settings.fraud_threshold:.2f}. Signals: {fraud.signals}",
            requires_human=True,
        )
        return state

    if not coverage.is_covered:
        state.decision = Decision(
            status=ClaimStatus.DENIED,
            reason=f"Not covered: {coverage.rationale}",
        )
        return state

    # Approve: payout = min(amount_claimed, coverage_limit) - deductible
    amount = state.claim.incident.amount_claimed
    limit = coverage.coverage_limit if coverage.coverage_limit is not None else amount
    deductible = coverage.deductible or 0.0
    payout = max(0.0, min(amount, limit) - deductible)

    state.decision = Decision(
        status=ClaimStatus.APPROVED,
        payout_amount=round(payout, 2),
        reason=f"Covered under policy. {coverage.rationale}",
    )
    log.info(
        "decision_made",
        status=state.decision.status,
        payout=state.decision.payout_amount,
    )
    return state
