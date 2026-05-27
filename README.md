# 🏥 Insurance Agentic AI

A production-style **multi-agent Generative AI system** for end-to-end insurance claims processing. Built with **LangGraph**, **LangChain**, **RAG (Retrieval-Augmented Generation)**, and **Pydantic** — demonstrating agentic AI design patterns suitable for real-world insurance workflows.

> Portfolio project showcasing Agentic AI, RAG, LLM orchestration, and production-quality Python (type hints, Pydantic, structured logging, exception handling).

---

## 🧠 What it does

When a new insurance claim arrives, a **graph of specialized agents** collaborates to process it:

```
                    ┌──────────────────────┐
                    │   Claim Intake Agent │  ← parses & validates raw claim
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │ Policy Validator (RAG)│  ← checks coverage from policy KB
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │ Fraud Detection Agent│  ← scores risk signals
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │  Decision Agent      │  ← approve / deny / human review
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │  Notification Agent  │  ← drafts response to customer
                    └──────────────────────┘
```

Each agent has its own tools, prompts, and Pydantic-typed outputs. The whole flow is orchestrated as a **LangGraph state machine** with conditional edges (e.g. high fraud score → human-in-the-loop).

---

## ✨ Features

- 🤖 **Multi-agent orchestration** with LangGraph (stateful, resumable, observable)
- 📚 **RAG over policy documents** using FAISS / Chroma vector store
- 🛡️ **Fraud detection agent** with rule-based + LLM-based signal fusion
- 🧾 **Structured outputs** via Pydantic v2 schemas — no fragile string parsing
- 🔁 **Human-in-the-loop** for high-risk claims (LangGraph interrupts)
- 📊 **MLflow tracking** of agent runs, token usage, and decision metrics
- 🧪 **Pytest** suite for agents, tools, and graph transitions
- 🐳 **Docker** & **FastAPI** for serving the agent as an API
- 🧰 Type hints, structured logging, and robust exception handling throughout

---

## 🏗️ Architecture

```
insurance-agentic-ai/
├── src/insurance_agents/
│   ├── agents/           # Specialized agents (intake, policy, fraud, decision, notify)
│   ├── tools/            # LangChain tools (policy lookup, fraud DB, payment API)
│   ├── schemas/          # Pydantic models for claims, policies, decisions
│   ├── graph/            # LangGraph state machine wiring
│   ├── rag/              # Vector store, retrievers, chunking
│   └── utils/            # Logging, config, LLM client
├── data/
│   ├── policies/         # Sample policy PDFs / markdown
│   ├── claims/           # Synthetic claim records (JSON)
│   └── sample/           # End-to-end example payloads
├── tests/                # Pytest suite
├── notebooks/            # Demos & evaluation
└── docs/                 # Architecture diagrams, design notes
```

---

## 🚀 Quickstart

### 1. Install

```bash
git clone https://github.com/mohanhundre1/insurance-agentic-ai.git
cd insurance-agentic-ai
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Add your OPENAI_API_KEY (or AZURE_OPENAI_*, GROQ_API_KEY, etc.)
```

### 3. Build the policy knowledge base

```bash
python -m insurance_agents.rag.build_index --source data/policies
```

### 4. Run a sample claim through the agent graph

```bash
python -m insurance_agents.graph.run --claim data/sample/claim_001.json
```

### 5. Or start the API

```bash
uvicorn insurance_agents.api:app --reload
# POST a claim to http://localhost:8000/claims/process
```

---

## 🧪 Tests

```bash
pytest -q
```

## 🐳 Docker

```bash
docker build -t insurance-agentic-ai .
docker run --env-file .env -p 8000:8000 insurance-agentic-ai
```

---

## 🛣️ Roadmap

- [ ] Add OCR agent for image-based claim documents (multimodal)
- [ ] Fine-tune small model (LoRA/QLoRA) for fraud classification
- [ ] Agent-drift detection dashboard
- [ ] Streamlit demo UI
- [ ] Evaluate with LangSmith / RAGAS

---

## 📚 Tech Stack

| Layer | Tool |
|------|------|
| LLM | OpenAI GPT-4o / Azure OpenAI / Groq |
| Orchestration | LangGraph, LangChain |
| Schemas | Pydantic v2 |
| RAG | FAISS / Chroma, sentence-transformers |
| Serving | FastAPI, Uvicorn |
| Observability | MLflow, structlog |
| Testing | Pytest |

---

## 📄 License

MIT © 2026 Mohan Hundre
