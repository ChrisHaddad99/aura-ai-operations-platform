# Customer Management

**Roadmap:** M04 — Backend and Database Development  
**Task:** TASK 23 — Implement Customer Management

Customer operations live in `aura.modules.customers`; the versioned API is an HTTP adapter. Services own transactions and use the database session dependency from `aura.infrastructure.database.session`.

## API

All endpoints are under `/api/v1`:

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/customers` | Create a customer |
| `GET` | `/customers?limit=50&offset=0` | List customers (limit 1–100) |
| `GET` | `/customers/by-email?email=...` | Identify a known customer by sender email |
| `GET` | `/customers/{customer_id}` | Retrieve a customer |
| `PATCH` | `/customers/{customer_id}` | Update supplied fields |
| `GET` | `/customers/{customer_id}/history` | Retrieve request, ticket, and communication summaries |

Inputs and outputs use Pydantic schemas. Email addresses are validated and matched case-insensitively. The database enforces case-insensitive uniqueness; a duplicate create or update returns HTTP 409. Unknown email and customer IDs return HTTP 404. Invalid payloads return FastAPI's HTTP 422 response.

History includes prior requests, tickets, and communication headers associated through the customer's requests. Communication bodies and attachment data are excluded from this response. Unknown sender addresses are not automatically attached to another customer.

Authentication and authorization are scheduled for Task 26. Until then, these management endpoints must remain restricted to trusted development environments and must not be exposed as an unauthenticated production interface.
