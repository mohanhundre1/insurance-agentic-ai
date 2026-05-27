"""Unit tests for Pydantic schemas."""
from __future__ import annotations

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from insurance_agents.schemas.claim import (
    Claim,
    Claimant,
    ClaimType,
    IncidentDetails,
)


def _valid_claim() -> Claim:
    return Claim(
        claim_id="CLM-100001",
        claim_type=ClaimType.AUTO,
        claimant=Claimant(
            full_name="Asha Verma",
            policy_number="POL-AB12CD34",
            email="asha@example.com",
            date_of_birth=date(1990, 4, 12),
        ),
        incident=IncidentDetails(
            incident_date=date.today() - timedelta(days=5),
            description="Rear-ended at a traffic signal. Bumper damaged.",
            location="Mumbai",
            amount_claimed=50_000,
            supporting_documents=["fir.pdf"],
        ),
    )


def test_valid_claim_parses() -> None:
    claim = _valid_claim()
    assert claim.claim_type is ClaimType.AUTO
    assert claim.incident.amount_claimed == 50_000


def test_future_incident_date_rejected() -> None:
    with pytest.raises(ValidationError):
        IncidentDetails(
            incident_date=date.today() + timedelta(days=1),
            description="Future incident",
            location="Mumbai",
            amount_claimed=1000,
        )


def test_bad_policy_number_rejected() -> None:
    with pytest.raises(ValidationError):
        Claimant(
            full_name="X Y",
            policy_number="bad-format",
            email="x@y.com",
            date_of_birth=date(1990, 1, 1),
        )
