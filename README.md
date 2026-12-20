# ai-it-support-platform

A multi-agent IT support system for a fictional company (TechCorp), built with
Python, LangGraph, MCP and RAG. Employees open tickets; AI agents investigate
them using a knowledge base and tools, and propose fixes. Sensitive actions
require human approval enforced in code.

> **Status:** work in progress (design phase complete).
> All data is synthetic. Evaluation results will not be an independent benchmark.

## Key principle

**The LLM proposes, the code decides.** Every tool call passes through a
permission layer (RBAC and approval checks) that is enforced in code, never by
the model.

## Features

Planned for v1.0 (see the status table below):

- Ticket system that works without any LLM (FastAPI + SQLite)
- Three agents: Triage, Diagnostic, Resolution (LangGraph)
- RAG over an IT knowledge base, with source citations and "not enough information" answers
- Two independent MCP servers: Identity and IT Ops
- Role-based access control and single-use, argument-bound approvals
- Append-only audit log
- Streamlit demo UI
- Evaluation suite (component level and end-to-end)

## Architecture

See [docs/architecture.md](docs/architecture.md) for the system diagram and
[docs/data-model.md](docs/data-model.md) for the database design.
Roles and ticket states: [docs/roles-and-states.md](docs/roles-and-states.md).

## Tech stack

Python 3.11+, LangGraph, MCP, Ollama (local LLM), Qdrant (local), FastAPI,
SQLAlchemy, SQLite, Streamlit, Pytest, Ruff, GitHub Actions.

## Getting started

_To be completed (week 1 and final)._

```powershell
git clone https://github.com/abdulkarimothman/ai-it-support-platform.git
cd ai-it-support-platform
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Requires [Ollama](https://ollama.com/download) with a tool-calling model, for example `ollama pull llama3.1`.

## Project structure

_To be completed._

## Evaluation

_To be completed._ Results will cover component-level checks and an
end-to-end workflow success rate over 20 scenarios. Data is synthetic, so the
numbers are not an independent benchmark.

## Security model

_To be completed._ Covers RBAC, approval binding, separation
of duties, audit logging, and prompt-injection defenses.

## Roadmap

| Week | Focus | Status |
|---|---|---|
| 1 | Foundation and a thin vertical slice | In progress |
| 2 | RAG, MCP servers, permissions, approvals | Planned |
| 3 | Agents, integration, UI, evaluation, release | Planned |

## License

MIT
