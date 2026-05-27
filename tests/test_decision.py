"""Tests for the decision agent's deterministic logic."""
from __future__ import annotations

from datetime import date, timedelta

from insurance_agents.agents.decision import decision_agent
from insurance_agents.schemas.claim import (
    AgentState,
    Claim,
    Claimant,
    ClaimStatus,
    ClaimType,
    FraudAssessment,
    IncidentDetails,
    PolicyCoverage,
)


def _state(coverage: PolicyCoverage, fraud: FraudAssessment) -> AgentState:
    claim = Claim(
        claim_id="CLM-100001",
        claim_type=ClaimType.AUTO,
        claimant=Claimant(
            full_name="Asha Verma",
            policy_number="POL-AB12CD34",
            email="a@b.com",
            date_of_birth=date(1990, 1, 1),
        ),
        incident=IncidentDetails(
            incident_date=date.today() - timedelta(days=3),
            description="Minor rear-end collision",
            location="Mumbai",
            amount_claimed=50_000,
        ),
    )
    return AgentState(claim=claim, coverage=coverage, fraud=fraud)


def test_approval_with_low_fraud_and_coverage() -> None:
    state = _state(
        PolicyCoverage(
            is_covered=True,
            coverage_limit=100_000,
            deductible=2_500,
            rationale="Covered under standard auto plan.",
        ),
        FraudAssessment(fraud_score=0.1, signals=[], rationale="Low risk."),
    )
    out = decision_agent(state)
    assert out.decision is not None
    assert out.decision.status is ClaimStatus.APPROVED
    assert out.decision.payout_amount == 47_500.0


def test_high_fraud_routes_to_human() -> None:
    state = _state(
        PolicyCoverage(is_covered=True, rationale="Covered."),
        FraudAssessment(fraud_score=0.9, signals=["late_reporting"], rationale="High."),
    )
    out = decision_agent(state)
    assert out.decision is not None
    assert out.decision.status is ClaimStatus.HUMAN_REVIEW
    assert out.decision.requires_human is True


def test_uncovered_denied() -> None:
    state = _state(
        PolicyCoverage(is_covered=False, rationale="Excluded — commercial use."),
        FraudAssessment(fraud_score=0.2, signals=[], rationale="Low."),
    )
    out = decision_agent(state)
    assert out.decision is not None
    assert out.decision.status is ClaimStatus.DENIED
