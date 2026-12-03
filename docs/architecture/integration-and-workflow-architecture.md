# AURA — Integration and Workflow Architecture

**Document:** Integration and Workflow Architecture  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap:** M02 — System Architecture and Technology Selection  
**Task:** TASK 11 — Define Integration and Workflow Architecture

**Related documents:**
- `docs/architecture/system-architecture.md`
- `docs/architecture/component-design.md`
- `docs/architecture/data-architecture.md`
- `docs/architecture/ai-and-agent-architecture.md`
- `docs/requirements/functional-requirements.md`
- `docs/requirements/non-functional-requirements.md`
- `docs/requirements/use-cases-and-user-stories.md`
- `docs/requirements/project-scope-and-constraints.md`

---

## 1. Purpose and Scope

This document defines how AURA coordinates business workflows and communicates with external systems. It establishes workflow ownership, integration boundaries, event handling, reliability controls, and the initial end-to-end request-processing flow.

The design covers the MVP integrations: email over IMAP/SMTP, Calendly API and webhooks, the initial AI provider through the AI abstraction, and selective supporting automation through n8n. It defines architecture and behavior; provider-specific configuration and implementation details belong to later implementation tasks and technology decision records.

## 2. Architectural Principles

1. **AURA owns business state.** PostgreSQL and AURA application services are the source of truth for requests, tickets, approvals, workflow state, and audit history.
2. **Integrations are adapters.** Application and domain logic call AURA-defined interfaces; provider protocols and SDKs remain inside integration adapters.
3. **Persist before acting.** Inbound events and requested external actions are recorded before asynchronous processing or delivery begins.
4. **Assume at-least-once delivery.** Polling, webhooks, queues, and retries can deliver duplicates; handlers must be idempotent.
5. **Separate decisions from effects.** Workflow policy and authorization determine whether an action is allowed; adapters only perform an authorized operation.
6. **Make progress observable and recoverable.** Each workflow and integration operation has a durable status, correlation identifiers, timestamps, and a defined failure path.
7. **Keep the MVP operable.** Use the modular monolith and its database as the durable coordination boundary; introduce additional infrastructure only when technology evaluation justifies it.

## 3. Logical Architecture

```text
External systems
  Email server (IMAP / SMTP)       Calendly (API / webhooks)       n8n (webhooks / API)
              \                           |                            /
               \                          |                           /
                v                         v                          v
        Integration adapters <----> API / webhook ingress <----> n8n adapter
                     |                         |
                     +------ Application services / workflow coordinator
                                             |
                 +---------------------------+----------------------+
                 |                           |                      |
          Domain services              AI services          Approval policy
                 |                           |                      |
                 +---------------------------+----------------------+
                                             |
                               PostgreSQL: business state,
                               workflow records, inbox/outbox,
                               integration events, audit events
                                             |
                                    Background workers
```

The diagram shows logical responsibilities. The API, workflow coordinator, adapters, and workers may run in the same deployable application initially. Long-running work runs outside the request-response path. A durable job mechanism is required; its concrete technology is an ADR/technology-selection decision and is intentionally not fixed here.

## 4. Workflow Ownership and Boundaries

### 4.1 AURA workflow coordinator

The workflow management component coordinates application services and owns workflow progression. It:

- Creates and advances workflow instances and executions.
- Applies explicit state transitions and determines the next step.
- Persists progress and schedules asynchronous work.
- Checks business preconditions and requests authorization where required.
- Handles retries, timeouts, recovery, and terminal failure states.
- Records business and operational events for audit and support.

Domain modules remain authoritative for their entity rules and transitions. For example, the ticket module validates ticket changes; the approval module decides whether an approval is valid. The coordinator composes these capabilities without duplicating their rules.

### 4.2 External systems

External systems own their own data and execution outcomes. AURA stores the external identifiers and normalized result needed to relate those outcomes to AURA records. External systems do not own AURA workflow status or authorization.

### 4.3 n8n

n8n is optional supporting automation for non-critical notifications, scheduled support tasks, and integration prototypes. AURA may send it a narrowly scoped event or command. n8n may call back through authenticated AURA endpoints, but all callbacks are validated and deduplicated. AURA rechecks permissions and business state before any consequential action. n8n must not directly update AURA's database, decide approval outcomes, or become the only record of a business operation. Critical workflow progression must remain possible when n8n is unavailable.

## 5. Integration Contracts

Each adapter exposes application-level operations and normalized results. Provider-specific payloads are validated and mapped at the boundary; internal modules do not consume provider SDK objects directly.

| Adapter | AURA-facing responsibility | Inbound path | Outbound path |
|---|---|---|---|
| Email | Retrieve messages, normalize sender/content/attachments, send approved messages | IMAP polling or retrieval job | SMTP send job |
| Calendly | Create or retrieve scheduling links as required; normalize booking lifecycle | Authenticated webhook endpoint | Calendly API |
| AI provider | Classification, extraction, retrieval assistance, and response generation through the provider abstraction | None | Background AI operation |
| n8n | Dispatch explicitly scoped supporting events and receive validated callbacks | Authenticated callback/webhook endpoint | Webhook/API request |

Adapter operations should receive an AURA operation or correlation ID and return a normalized success, retryable failure, or permanent failure result. Secrets and provider credentials are supplied through protected configuration, never stored in ordinary workflow payloads or logs.

### 5.1 Inbound email

An email polling job retrieves candidate messages and submits each to an intake service. The intake service validates and normalizes the message, records the provider mailbox/message identifier under a uniqueness constraint, preserves the original message and allowed attachment metadata/content, and creates or associates the request. Only after durable registration does it schedule request processing. Re-reading a message is safe and must not create another request or repeat downstream actions.

### 5.2 Outbound email

The workflow coordinator requests a communication through the communication service after the relevant business state is committed and authorization is satisfied. The system records an outbound operation with a stable idempotency key before dispatching it. SMTP delivery is not transactionally atomic with PostgreSQL; the operation state must distinguish pending, sending, sent, retryable failure, and needs-review/failed. Retries must avoid creating duplicate business communications where provider capabilities permit; ambiguous delivery outcomes are surfaced for reconciliation rather than blindly resent.

### 5.3 Calendly webhooks

Webhook ingress verifies authenticity using the configured provider mechanism, validates the event shape, records the raw/normalized event reference, and deduplicates on the stable provider event identifier. It acknowledges a valid event after durable acceptance and schedules business processing asynchronously. Processing associates the booking or cancellation with the relevant request, applies allowed state transitions, and records the external event ID. Invalid or unverifiable events are rejected and logged without changing business state.

### 5.4 n8n messages

Outbound messages include only the data required for the named supporting automation and a stable event/operation identifier. Inbound callbacks are authenticated, schema-validated, correlated to a known operation, and deduplicated. Callback data is treated as untrusted input. A callback can report an outcome but cannot grant authority or bypass AURA application services.

## 6. Core Request Workflow

The initial customer request workflow is:

1. **Acquire:** An IMAP job retrieves a message. The intake adapter normalizes it and persists the inbound event using mailbox and message identity for deduplication.
2. **Register:** Request and customer services create or associate the customer request and preserve its source communication. A workflow instance is created in the same durable business operation where practical.
3. **Acknowledge:** After successful registration, an outbound acknowledgement operation is recorded and queued. Delivery failure does not erase the request.
4. **Analyze:** A background execution invokes AI classification and extraction, then validates the structured result. Low confidence or invalid output routes to clarification, retry within limits, or human review.
5. **Retrieve knowledge:** The knowledge service retrieves relevant documents and references. Missing evidence is represented as such; it does not authorize an invented answer.
6. **Create operational records:** Application services create a ticket and appropriate tasks idempotently and advance the workflow.
7. **Choose next action:** AURA evaluates business rules, action risk, and permissions. Low-risk actions may proceed within configured policy. Actions requiring approval create an approval request and suspend the relevant execution until a decision is recorded.
8. **Communicate or schedule:** Authorized email operations and Calendly link generation/API operations are recorded and dispatched through adapters. Booking/cancellation webhooks return through the inbound event path.
9. **Complete or recover:** AURA records each outcome and advances, retries, escalates, or marks the workflow for manual recovery. The dashboard can trace the request from intake through the final outcome.

Each step is a durable transition. A process restart must resume from persisted state rather than relying on in-memory execution context.

## 7. Workflow and Integration State

The data model should represent, at minimum:

- **Workflow instance:** business correlation (for example request ID), workflow type, current status, and lifecycle timestamps.
- **Workflow execution/step:** step name, attempt number, status, start/end timestamps, and safe error classification.
- **Integration event/inbox:** provider, external event/message ID, received time, processing status, and normalized reference; unique provider identity prevents duplicate intake.
- **Outbound operation/outbox:** operation type, idempotency key, destination/provider, status, attempt count, scheduled/last-attempt timestamps, and external result ID when available.
- **Audit event:** actor/system, business entity, transition/action, outcome, and timestamp.

Persisted records should carry request/workflow correlation IDs. Raw customer content and credentials must not be copied into operational logs. Store only the information needed for processing, audit, and recovery, with access and retention controls consistent with the data architecture.

## 8. Delivery, Idempotency, and Transactions

PostgreSQL transactions protect AURA-owned state. They cannot atomically commit an SMTP send, Calendly operation, or n8n call. The design therefore uses a transactional outbox pattern for dispatchable external work: commit the business transition and pending operation together, then let a worker deliver the operation and persist its result. For inbound events, persist the inbox/event identity before asynchronous handling.

Workers may deliver more than once. Every operation must have a stable idempotency key derived from the business intent (not the retry number), and handlers must check whether the intended effect is already recorded before repeating it. Use provider idempotency features when available. Where a provider cannot guarantee idempotency and the delivery result is ambiguous, mark the operation for reconciliation/manual review instead of assuming failure and repeating a potentially consequential action.

Database uniqueness constraints are required for external event identities and business-level duplicate prevention. State transitions use conditional updates or equivalent concurrency control so concurrent workers cannot both advance or execute the same step.

## 9. Retry and Failure Policy

Failures are classified at the adapter boundary:

| Failure class | Handling |
|---|---|
| Transient network error, rate limit, or temporary provider outage | Retry asynchronously with bounded exponential backoff and jitter; respect provider retry guidance. |
| Invalid credentials or configuration | Stop repeated retries, mark blocked/failed, alert an operator, and preserve the operation for recovery after configuration is corrected. |
| Invalid payload or rejected business request | Do not retry unchanged input; record a safe error and route to correction or review. |
| Timeout with unknown external outcome | Reconcile using provider state/idempotency where possible; otherwise require review before a side-effecting retry. |
| Repeated transient failure beyond configured limit | Move to an explicit exhausted/dead-letter or needs-review state; retain a controlled operator retry path. |

Retry limits and delays are configuration/policy, not unbounded loops. Retries must preserve the workflow and operation identity, increment attempt metadata, and create audit/observability events. A failed integration step must not silently mark the overall business workflow complete.

## 10. Security and Trust Boundaries

- Authenticate and authorize API and webhook ingress; verify provider signatures/tokens where supported.
- Apply request-size limits, schema validation, and safe parsing to external payloads and attachments.
- Treat email bodies, attachments, webhook fields, retrieved documents, and n8n callbacks as untrusted data.
- Keep credentials in protected environment/secret configuration and grant each integration the narrowest required access.
- Enforce risk checks and approval requirements in AURA immediately before a protected action executes, including after a delay or callback.
- Do not let AI agents or n8n access the database directly or alter approval state outside authorized application services.
- Redact secrets and minimize customer data in logs, traces, and outbound n8n payloads.

Detailed roles, risk classification, approval rules, and security controls are specified by the security architecture and TASK 13.

## 11. Observability and Operations

Every intake, workflow, step, and external operation should be traceable using a correlation ID plus its request/workflow IDs. Record structured status transitions, attempt counts, duration, provider, normalized error category, and external reference identifiers. Avoid logging message bodies, credentials, or unnecessary personal data.

Operators need to identify queued, running, delayed, failed, exhausted, and needs-review work; inspect a safe error summary; and trigger a controlled retry or reconciliation through an authorized application path. Health reporting should distinguish application availability from integration connectivity. Alerts should focus on sustained queue delay, repeated provider failures, exhausted retries, and workflows waiting unusually long for approval or external completion.

## 12. Decisions and Open Technology Selection

| ID | Decision | Status |
|---|---|---|
| WF-001 | AURA owns core business workflow state and transitions. | Accepted |
| WF-002 | External systems are accessed through provider-specific adapters behind AURA interfaces. | Accepted |
| WF-003 | Durable workflow and integration state is persisted in PostgreSQL. | Accepted |
| WF-004 | Inbound events are deduplicated by stable provider identity before processing. | Accepted |
| WF-005 | External side effects are dispatched from durable outbound operations using idempotency and reconciliation controls. | Accepted |
| WF-006 | n8n is supporting automation and cannot authorize actions or own business state. | Accepted |
| WF-007 | Long-running integration and workflow work runs asynchronously and supports bounded retries and recovery. | Accepted |
| WF-008 | Concrete worker/job technology and deployment topology are deferred to technology evaluation and ADRs. | Open — TASK 12 |

The architecture deliberately selects behavior and boundaries without prematurely selecting a queue product. TASK 12 should compare viable job execution options against durability, operational simplicity, retry visibility, deployment constraints, and the MVP timeline, then record the choice in an ADR.

## 13. Acceptance Criteria for This Architecture Deliverable

- The owner of business state, workflow progression, authorization, and external effects is explicit.
- Email, Calendly, AI, and n8n boundaries and message paths are defined.
- The end-to-end request workflow and approval pause point are documented.
- Duplicate delivery, transactional gaps, retries, ambiguous outcomes, and recovery have defined handling.
- Security and observability requirements apply to inbound and outbound integrations.
- Unresolved technology selections are identified for ADR follow-up.

---

**Deliverable:** Integration and Workflow Architecture  
**Roadmap Task:** M02 — TASK 11
