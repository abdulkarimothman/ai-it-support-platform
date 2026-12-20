# Architecture

## Overview

AI IT Support Platform for a fictional company (TechCorp). Employees open IT
tickets; a multi-agent system investigates them using a knowledge base (RAG)
and tools (MCP), and proposes fixes. Sensitive actions require human approval.

**Core principle:** the LLM proposes, the code decides. Every tool call passes
through a permission layer enforced in code, never by the model.

## System diagram

```mermaid
flowchart TD
    UI[Streamlit UI] --> API[FastAPI Backend]
    API --> DB[(SQLite)]
    API --> ORCH[LangGraph Orchestrator]

    ORCH --> TRI[Triage Agent]
    TRI --> DIA[Diagnostic Agent]
    DIA --> RES[Resolution Agent]

    TRI --> LLM[LLM Provider - Ollama]
    DIA --> LLM
    RES --> LLM

    DIA --> RAG[RAG Service]
    RAG --> QD[(Qdrant)]

    DIA --> PERM[Permission Layer: RBAC + Approval]
    RES --> PERM
    PERM --> AUD[(Audit Log)]
    PERM --> MCPC[MCP Client]

    MCPC --> IDS[MCP Identity Server]
    MCPC --> OPS[MCP IT Ops Server]
    IDS --> DB
    OPS --> DB
```

## Components

| Component | Responsibility |
|---|---|
| FastAPI backend | Ticket CRUD, state transitions, works without any LLM |
| LangGraph orchestrator | Runs the agent workflow, stores each step |
| Triage Agent | Classifies issue type and priority |
| Diagnostic Agent | Uses RAG and read-only tools to find the cause, with evidence |
| Resolution Agent | Proposes a fix, risks, and whether approval is needed |
| RAG service | Retrieves knowledge-base chunks with source IDs |
| MCP servers | Identity (users, MFA, access) and IT Ops (VPN, DNS, email, tickets) |
| Permission layer | Checks role and approval before every tool call, logs everything |

## Request flow

1. Employee creates a ticket.
2. Triage Agent classifies it.
3. Diagnostic Agent retrieves documents and calls read-only tools.
4. Resolution Agent proposes a fix.
5. If the fix modifies something, an approval request is created.
6. A different person (IT Admin) approves or rejects.
7. On approval, the action runs and the result is verified.
8. Every attempt, denial, and execution is written to the audit log.

## Key design decisions

- Ticket system works without AI (backend is usable on its own).
- Tests use a mock LLM; real LLM calls only in spikes, the day-5 gate, and evals.
- Retrieved text and ticket content are data, never instructions.
- The user identity comes from the session in code, never from model output.

## Out of scope (v1)

Permanent cloud deployment, more than two UI pages, fine-tuning, extra agents.