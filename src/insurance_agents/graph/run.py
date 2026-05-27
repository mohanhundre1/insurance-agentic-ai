"""CLI: run the agent graph against a JSON claim payload."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ..schemas.claim import AgentState, Claim
from ..utils.logging import configure_logging, get_logger
from .build import build_graph

log = get_logger(__name__)


def run_claim(claim_path: str | Path) -> dict:
    payload = json.loads(Path(claim_path).read_text())
    claim = Claim.model_validate(payload)
    state = AgentState(claim=claim)
    graph = build_graph()
    final = graph.invoke(state)
    return final if isinstance(final, dict) else final.model_dump()


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--claim", required=True, help="Path to claim JSON")
    args = parser.parse_args()
    result = run_claim(args.claim)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
