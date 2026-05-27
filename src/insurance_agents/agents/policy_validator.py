"""Policy Validator Agent — uses RAG over policy KB to check coverage."""
from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from ..rag.vector_store import load_index
from ..schemas.claim import AgentState, PolicyCoverage
from ..utils.config import settings
from ..utils.logging import get_logger

log = get_logger(__name__)

_SYSTEM = """You are an insurance policy analyst. Given a claim and retrieved
policy clauses, decide whether the claim is covered. Be conservative — if the
policy text does not clearly cover the incident, mark it not covered.

Return a JSON object matching the PolicyCoverage schema:
- is_covered (bool)
- coverage_limit (float | null)
- deductible (float | null)
- exclusions_triggered (list[str])
- rationale (str)
"""

_USER = """Claim type: {claim_type}
Incident: {description}
Amount claimed: {amount}

Retrieved policy clauses:
{context}
"""


def _retrieve(query: str, k: int = 4) -> tuple[str, list[str]]:
    store = load_index()
    docs = store.similarity_search(query, k=k)
    context = "\n\n---\n\n".join(d.page_content for d in docs)
    sources = [d.metadata.get("source", "unknown") for d in docs]
    return context, sources


def policy_validator_agent(state: AgentState) -> AgentState:
    claim = state.claim
    query = f"{claim.claim_type.value} claim: {claim.incident.description}"

    try:
        context, sources = _retrieve(query)
    except Exception as exc:  # noqa: BLE001
        log.warning("rag_unavailable_fallback", error=str(exc))
        context, sources = "(policy KB unavailable)", []

    llm = ChatOpenAI(model=settings.llm_model, temperature=0).with_structured_output(
        PolicyCoverage
    )
    prompt = ChatPromptTemplate.from_messages(
        [("system", _SYSTEM), ("user", _USER)]
    )
    chain = prompt | llm

    coverage: PolicyCoverage = chain.invoke(
        {
            "claim_type": claim.claim_type.value,
            "description": claim.incident.description,
            "amount": claim.incident.amount_claimed,
            "context": context,
        }
    )
    coverage.sources = sources
    state.coverage = coverage
    log.info(
        "policy_check_done",
        is_covered=coverage.is_covered,
        exclusions=coverage.exclusions_triggered,
    )
    return state
