# Roles and Ticket States

## Roles

| Role | Who | Can do |
|---|---|---|
| `employee` | Regular TechCorp staff | Open tickets, view own tickets, read own account data only |
| `it_support` | IT help desk staff | View all tickets, read any user's status, update tickets, request sensitive actions |
| `it_admin` | IT administrators | Everything `it_support` can do, plus approve or reject sensitive actions |

Rules:
- Role is read from the `users` table in code, never from model output.
- The agent acts with the permissions of the ticket owner (`tickets.requester_id`).
- A user cannot approve an action they requested (separation of duties).

## Tool classification (preview)

Every MCP tool is classified, and the permission layer enforces it 
| Class | Meaning | Examples | Approval needed |
|---|---|---|---|
| `read_own` | Reads the requester's own data | `get_user_status`, `get_mfa_status` | No |
| `read_any` | Reads other users' data | `get_user_status` for another user | No, but only `it_support` and `it_admin` |
| `write` | Changes data or state | `update_ticket`, unlock account | Depends on the action |
| `sensitive` | High impact | disable MFA, reset password | Yes, always |

## Ticket states

| State | Meaning |
|---|---|
| `new` | Just created by the employee |
| `triaged` | Category and priority assigned by the Triage Agent |
| `investigating` | Diagnostic Agent is working on it |
| `awaiting_approval` | A fix was proposed and needs human approval |
| `resolving` | Approved action is being executed and verified |
| `resolved` | Fix applied and verified |
| `closed` | Confirmed and archived |
| `escalated` | Agent could not decide with confidence; handed to a human |

## Allowed transitions

```mermaid
stateDiagram-v2
    [*] --> new
    new --> triaged
    triaged --> investigating
    investigating --> awaiting_approval
    investigating --> resolved
    investigating --> escalated
    awaiting_approval --> resolving : approved
    awaiting_approval --> investigating : rejected
    awaiting_approval --> escalated
    resolving --> resolved
    resolving --> escalated
    escalated --> investigating
    resolved --> closed
    resolved --> investigating : reopened
    closed --> [*]
```

Any transition not listed is rejected by the backend (for example `closed` to
`investigating`).