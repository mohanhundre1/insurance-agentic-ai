"""FastAPI server exposing the agent graph as an HTTP endpoint."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException

from .graph.build import build_graph
from .schemas.claim import AgentState, Claim
from .utils.logging import configure_logging, get_logger

configure_logging()
log = get_logger(__name__)

app = FastAPI(title="Insurance Agentic AI", version="0.1.0")
_graph = build_graph()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/claims/process")
def process_claim(claim: Claim) -> dict:
    try:
        state = AgentState(claim=claim)
        final = _graph.invoke(state)
        return final if isinstance(final, dict) else final.model_dump()
    except Exception as exc:  # noqa: BLE001
        log.exception("graph_failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
