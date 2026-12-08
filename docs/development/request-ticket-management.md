# Request, Ticket, and Task Management

**Roadmap:** M04 — Backend and Database Development  
**Task:** TASK 24 — Implement Request and Ticket Management

Request and ticket business operations are implemented in `aura.modules.requests` and `aura.modules.tickets`. HTTP routes validate input and delegate to those services. Each service owns its database transaction.

## API

All endpoints are under `/api/v1`:

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/requests` | Register a request using source account and external message ID |
| `GET` | `/requests` | List recent requests |
| `GET` | `/requests/{id}` | Retrieve a request |
| `PATCH` | `/requests/{id}` | Update customer association, classification, or extracted data |
| `PATCH` | `/requests/{id}/status` | Change request lifecycle status |
| `POST` | `/tickets` | Create the unique ticket associated with a request |
| `GET` | `/tickets` | List recent tickets |
| `GET` | `/tickets/{id}` | Retrieve a ticket |
| `PATCH` | `/tickets/{id}` | Update ticket priority or description |
| `PATCH` | `/tickets/{id}/status` | Change ticket lifecycle status |
| `GET` | `/tickets/{id}/history` | Read append-only ticket and task audit events |
| `POST` | `/tickets/{id}/tasks` | Create a task using an idempotency key |
| `GET` | `/tickets/{id}/tasks` | List a ticket's tasks |
| `PATCH` | `/tickets/tasks/{id}` | Update task status, assignment, or description |

Request creation is idempotent on `(source_account, source_external_id)` and reports whether the request already existed. A request can reference a known customer; unknown customer IDs return HTTP 404. One ticket can be associated with each request; ticket creation retries return the existing ticket. Task idempotency keys are unique and retries with the same key return the existing task. Reusing that key for a different ticket returns HTTP 409.

Requests and tickets support `new`, `processing`, `awaiting_information`, `awaiting_approval`, `scheduled`, `in_progress`, `resolved`, `closed`, and `failed`, with lifecycle transitions checked by the service. Tasks support `pending`, `in_progress`, `completed`, `cancelled`, and `failed`, also with checked transitions. Invalid transitions return HTTP 409. Creation and state changes are written to `audit_events`; audit payloads avoid storing request or task descriptions.

Ticket numbers default to a stable value derived from the originating request UUID. Ticket priority and description default to the request's values when those fields are not supplied.

Authentication and authorization are scheduled for Task 26. Until then, these management endpoints must remain restricted to trusted development environments and must not be exposed as an unauthenticated production interface.
