"""LangGraph wiring — composes all agents into one stateful workflow."""
from __future__ import annotations

from langgraph.graph import END, StateGraph

from ..agents.decision import decision_agent
from ..agents.fraud_detector import fraud_detector_agent
from ..agents.intake import intake_agent
from ..agents.notifier import notification_agent
from ..agents.policy_validator import policy_validator_agent
from ..schemas.claim import AgentState


def _has_errors(state: AgentState) -> str:
    return "decision" if state.errors else "policy"


def build_graph():
    """Construct the agent graph.

    Flow:
        intake -> (errors? -> decision) -> policy -> fraud -> decision -> notify
    """
    g: StateGraph = StateGraph(AgentState)

    g.add_node("intake", intake_agent)
    g.add_node("policy", policy_validator_agent)
    g.add_node("fraud", fraud_detector_agent)
    g.add_node("decision", decision_agent)
    g.add_node("notify", notification_agent)

    g.set_entry_point("intake")
    g.add_conditional_edges("intake", _has_errors, {"policy": "policy", "decision": "decision"})
    g.add_edge("policy", "fraud")
    g.add_edge("fraud", "decision")
    g.add_edge("decision", "notify")
    g.add_edge("notify", END)

    return g.compile()
