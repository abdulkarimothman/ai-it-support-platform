# Data Model

SQLite database for the fictional company TechCorp. This document is the design;
SQLAlchemy models are implemented on day 3.

## Design principles

- **Identity comes from the ticket, not from the model.** The user an agent acts
  for is `tickets.requester_id`, read in code. LLM output is never trusted for identity.
- **Approvals are bound to one exact operation.** An approval stores the tool name
  and a hash of its arguments, and can be used once.
- **Separation of duties.** The user who requests an action cannot approve it.
- **The audit log is append-only.** No updates, no deletes.

## Tables

### departments
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| name | text | unique, 5 departments |

### users
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| name | text | |
| email | text | unique |
| department_id | integer, FK departments | |
| role | text | `employee`, `it_support`, `it_admin` |
| account_status | text | `active`, `locked`, `disabled` |
| mfa_enabled | boolean | |

### services
Services the IT Ops tools report on (VPN, DNS, Email, ...).

| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| name | text | unique, 10 services |
| status | text | `up`, `degraded`, `down` |

### tickets
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| requester_id | integer, FK users | owner of the ticket; source of identity |
| title | text | |
| description | text | free text from the employee (treated as data) |
| category | text | `vpn`, `mfa`, `dns`, `email`, `account_lockout`, `other` |
| priority | text | `low`, `medium`, `high` |
| status | text | see ticket states (defined in the roles/states section) |
| assigned_to | integer, FK users | nullable |
| created_at, updated_at | datetime | |

### investigations
One row per agent step; makes every run replayable and debuggable.

| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| ticket_id | integer, FK tickets | |
| agent | text | `triage`, `diagnostic`, `resolution` |
| step_type | text | `classification`, `retrieval`, `tool_call`, `diagnosis`, `proposal` |
| content | JSON | inputs, outputs, evidence |
| sources | JSON | knowledge-base source IDs used |
| created_at | datetime | |

### approval_requests
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| ticket_id | integer, FK tickets | |
| requested_by | integer, FK users | who asked for the action |
| tool_name | text | the exact operation |
| arguments | JSON | |
| arguments_hash | text | hash of tool_name + arguments |
| status | text | `pending`, `approved`, `rejected`, `expired` |
| approver_id | integer, FK users | nullable until decided; must differ from requested_by |
| expires_at | datetime | |
| used_at | datetime | null until executed; set once (single use) |
| created_at, decided_at | datetime | |

Checked at execution time: same user, same tool and arguments hash, not expired,
not used before, approver is a different user with the right role.

### audit_logs (append-only)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| timestamp | datetime | |
| user_id | integer, FK users | the user the action was performed for |
| ticket_id | integer, FK tickets | nullable |
| actor | text | `agent` or `user` |
| tool_name | text | |
| decision | text | `allowed`, `denied`, `executed`, `failed` |
| reason | text | why it was denied or how it ended |
| approval_id | integer, FK approval_requests | nullable |
| details | JSON | |

## Relationships

```mermaid
erDiagram
    departments ||--o{ users : has
    users ||--o{ tickets : opens
    tickets ||--o{ investigations : has
    tickets ||--o{ approval_requests : has
    users ||--o{ approval_requests : "requests / approves"
    users ||--o{ audit_logs : "acts as"
    tickets ||--o{ audit_logs : relates
    approval_requests ||--o{ audit_logs : referenced
```

## Seed data (day 3)

50 users, 5 departments, 3 roles, 10 services, 20 tickets. The seed script is
idempotent and uses a fixed random seed.