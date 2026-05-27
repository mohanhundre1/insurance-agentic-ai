"""Claim Intake Agent — validates raw claim payload and normalizes it."""
from __future__ import annotations

from pydantic import ValidationError

from ..schemas.claim import AgentState, Claim
from ..utils.logging import get_logger

log = get_logger(__name__)


def intake_agent(state: AgentState) -> AgentState:
    """Validate the incoming claim and prepare state for downstream agents."""
    try:
        # Re-validate against the schema (defensive — covers dict inputs too).
        validated = Claim.model_validate(state.claim.model_dump())
        state.claim = validated
        log.info("intake_ok", claim_id=validated.claim_id, type=validated.claim_type)
    except ValidationError as exc:
        msg = f"Claim validation failed: {exc.errors()}"
        log.error("intake_invalid", error=msg)
        state.errors.append(msg)
    return state
