"""Notification Agent — drafts a customer-facing message about the decision."""
from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from ..schemas.claim import AgentState
from ..utils.config import settings
from ..utils.logging import get_logger

log = get_logger(__name__)

_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an empathetic insurance customer-service writer. "
            "Draft a clear, professional email (<= 180 words) to the claimant "
            "explaining the decision. Avoid jargon. Do not promise anything "
            "outside the provided decision.",
        ),
        (
            "user",
            "Claimant: {name}\nClaim ID: {claim_id}\nStatus: {status}\n"
            "Payout: {payout}\nReason: {reason}\n",
        ),
    ]
)


def notification_agent(state: AgentState) -> AgentState:
    if state.decision is None:
        return state
    llm = ChatOpenAI(model=settings.llm_model, temperature=0.3)
    chain = _PROMPT | llm
    msg = chain.invoke(
        {
            "name": state.claim.claimant.full_name,
            "claim_id": state.claim.claim_id,
            "status": state.decision.status.value,
            "payout": state.decision.payout_amount,
            "reason": state.decision.reason,
        }
    )
    state.notification = msg.content if hasattr(msg, "content") else str(msg)
    log.info("notification_drafted", claim_id=state.claim.claim_id)
    return state
