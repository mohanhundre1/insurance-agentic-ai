"""CLI: build the policy vector index."""
from __future__ import annotations

import argparse

from ..utils.logging import configure_logging
from .vector_store import build_index


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser(description="Build policy RAG index")
    parser.add_argument("--source", required=True, help="Directory of policy docs")
    args = parser.parse_args()
    build_index(args.source)


if __name__ == "__main__":
    main()
