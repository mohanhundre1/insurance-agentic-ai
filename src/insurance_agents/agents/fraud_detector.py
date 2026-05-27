"""Fraud Detection Agent — hybrid rule + LLM scoring."""
from __future__ import annotations

from datetime import date

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from ..schemas.claim import AgentState, FraudAssessment
from ..utils.config import settings
from ..utils.logging import get_logger

log = get_logger(__name__)


# ---------- Rule-based signals ----------

def _rule_signals(state: AgentState) -> list[str]:
    signals: list[str] = []
    claim = state.claim

    # Very recent policy + large claim
    if claim.incident.amount_claimed > 500_000:
        signals.append("high_amount_claimed")

    # Incident reported very late
    delta_days = (date.today() - claim.incident.incident_date).days
    if delta_days > 180:
        signals.append("late_reporting")

    # Missing supporting documents
    if not claim.incident.supporting_documents:
        signals.append("no_supporting_documents")

    # Very short description (often automated/spammy)
    if len(claim.incident.description) < 40:
        signals.append("thin_description")

    return signals


# ---------- LLM-based reasoning ----------

_SYSTEM = """You are an insurance fraud analyst. Given a claim and a set of
pre-computed risk signals, produce a calibrated fraud_score in [0,1] and a
concise rationale. Combine the signals with your own judgement of the narrative.

Return a JSON object matching the FraudAssessment schema:
- fraud_score (float 0..1)
- signals (list[str])
- rationale (str)
"""

_USER = """Claim type: {claim_type}
Amount: {amount}
Incident date: {incident_date}
Description: {description}
Rule-based signals: {rule_signals}
"""


def fraud_detector_agent(state: AgentState) -> AgentState:
    claim = state.claim
    rule_signals = _rule_signals(state)

    llm = ChatOpenAI(model=settings.llm_model, temperature=0).with_structured_output(
        FraudAssessment
    )
    prompt = ChatPromptTemplate.from_messages(
        [("system", _SYSTEM), ("user", _USER)]
    )
    chain = prompt | llm

    assessment: FraudAssessment = chain.invoke(
        {
            "claim_type": claim.claim_type.value,
            "amount": claim.incident.amount_claimed,
            "incident_date": claim.incident.incident_date.isoformat(),
            "description": claim.incident.description,
            "rule_signals": rule_signals,
        }
    )
    # Merge — never lose deterministic rule signals.
    merged = sorted(set(assessment.signals) | set(rule_signals))
    assessment.signals = merged
    state.fraud = assessment
    log.info("fraud_done", score=assessment.fraud_score, signals=merged)
    return state
