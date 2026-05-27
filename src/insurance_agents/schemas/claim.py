"""Pydantic schemas for claims, policies, and agent decisions."""
from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ClaimType(str, Enum):
    AUTO = "auto"
    HEALTH = "health"
    HOME = "home"
    LIFE = "life"
    TRAVEL = "travel"


class ClaimStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    HUMAN_REVIEW = "human_review"


class Claimant(BaseModel):
    """The person filing the claim."""

    full_name: str = Field(..., min_length=2, max_length=120)
    policy_number: str = Field(..., pattern=r"^POL-[A-Z0-9]{6,12}$")
    email: str
    phone: str | None = None
    date_of_birth: date


class IncidentDetails(BaseModel):
    """Description of the incident giving rise to the claim."""

    incident_date: date
    description: str = Field(..., min_length=10, max_length=2000)
    location: str
    amount_claimed: float = Field(..., gt=0, le=10_000_000)
    supporting_documents: list[str] = Field(default_factory=list)

    @field_validator("incident_date")
    @classmethod
    def _not_in_future(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Incident date cannot be in the future")
        return v


class Claim(BaseModel):
    """A complete insurance claim payload."""

    claim_id: str = Field(..., pattern=r"^CLM-\d{6,}$")
    claim_type: ClaimType
    claimant: Claimant
    incident: IncidentDetails
    submitted_at: datetime = Field(default_factory=datetime.utcnow)


class PolicyCoverage(BaseModel):
    """Result of checking a claim against the policy KB."""

    is_covered: bool
    coverage_limit: float | None = None
    deductible: float | None = None
    exclusions_triggered: list[str] = Field(default_factory=list)
    rationale: str
    sources: list[str] = Field(
        default_factory=list,
        description="Document chunks cited from the policy RAG step.",
    )


class FraudAssessment(BaseModel):
    """Output of the fraud detection agent."""

    fraud_score: float = Field(..., ge=0.0, le=1.0)
    signals: list[str] = Field(default_factory=list)
    rationale: str


class Decision(BaseModel):
    """Final decision from the decision agent."""

    status: ClaimStatus
    payout_amount: float = Field(default=0.0, ge=0.0)
    reason: str
    requires_human: bool = False


class AgentState(BaseModel):
    """Shared state object that flows through the LangGraph."""

    claim: Claim
    coverage: PolicyCoverage | None = None
    fraud: FraudAssessment | None = None
    decision: Decision | None = None
    notification: str | None = None
    errors: list[str] = Field(default_factory=list)
