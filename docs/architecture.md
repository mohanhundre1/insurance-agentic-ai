# Architecture

## Overview
The system is a **LangGraph** state machine where each node is a specialized agent. The shared `AgentState` (a Pydantic model) flows through the graph and accumulates structured results.

## Agents

| Agent | Responsibility | Output schema |
|------|---------------|---------------|
| Intake | Validate raw claim payload | `Claim` |
| Policy Validator | RAG over policy KB → coverage decision | `PolicyCoverage` |
| Fraud Detector | Hybrid rule + LLM scoring | `FraudAssessment` |
| Decision | Deterministic policy + fraud → status | `Decision` |
| Notifier | Drafts customer email | `str` |

## Why LangGraph?
- **State is explicit** — no hidden prompt history.
- **Conditional edges** let us route high-risk claims to human review.
- **Resumable**: can checkpoint and pause for human-in-the-loop.

## RAG Layer
- Loader: markdown / PDF policy documents
- Splitter: `RecursiveCharacterTextSplitter`, 800/120 overlap
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2` (swap to OpenAI for production)
- Store: FAISS local index (swap to pgvector / Pinecone for prod)

## Production-readiness checklist
- [x] Pydantic v2 schemas at every boundary
- [x] Structured logging (`structlog`)
- [x] Exception handling with explicit fallbacks
- [x] Type hints everywhere
- [x] Unit tests for deterministic logic
- [ ] Tracing via LangSmith
- [ ] CI workflow
- [ ] Eval harness with RAGAS
