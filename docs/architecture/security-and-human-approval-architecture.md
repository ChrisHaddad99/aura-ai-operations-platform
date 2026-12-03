# AURA — Security and Human Approval Architecture

**Document:** Security and Human Approval Architecture  
**Project:** AURA — AI Unified Response & Automation  
**Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap:** M02 — System Architecture and Technology Selection  
**Task:** TASK 13 — Define Security and Human Approval Architecture

**Related documents:**
- `docs/architecture/system-architecture.md`
- `docs/architecture/component-design.md`
- `docs/architecture/data-architecture.md`
- `docs/architecture/ai-and-agent-architecture.md`
- `docs/architecture/integration-and-workflow-architecture.md`
- `docs/architecture/decisions/ADR-006-operations-dashboard.md`
- `docs/requirements/functional-requirements.md`
- `docs/requirements/non-functional-requirements.md`
- `docs/requirements/acceptance-criteria-and-definition-of-done.md`

---

## 1. Purpose and Scope

This document defines the initial MVP security boundaries, user permissions, action-risk policy, approval lifecycle, and security controls. It turns the requirements for authentication, authorization, risk-based execution, human approval, and auditability into an architecture for later implementation tasks.

This is a single-business deployment. It does not define tenant isolation, enterprise identity federation, compliance certification, or a full incident-response program. Authentication and authorization implementation is tracked in TASK 26; risk classification and approval implementation is tracked in TASKS 50–55.

## 2. Security Principles

1. **Deny by default:** Access and action execution require an explicit permission or policy rule.
2. **Enforce on the server:** The API and application services authorize every protected operation; UI visibility is not an access control.
3. **Separate proposal, approval, and execution:** AI, integrations, and workflow code may propose actions. AURA policy decides whether they may execute.
4. **Least privilege:** Human and machine identities receive only the permissions needed for their work.
5. **Bind approval to the exact action:** Approval authorizes one immutable action version with a defined target and parameters.
6. **Fail closed:** Unknown actions, missing policy, stale approvals, or authorization errors block execution.
7. **Trace security decisions:** Authentication, authorization, approval, rejection, and execution outcomes are auditable without copying secrets or unnecessary customer content into logs.

## 3. Trust Boundaries

```text
Customer email / attachments     Calendly webhooks       n8n callbacks
            |                         |                      |
            +---------- untrusted external input -----------+
                                      |
                             HTTPS ingress / validation
                                      |
 Browser -- HTTPS --> Reverse proxy --> AURA API and dashboard
                                           |       |
                              policy / approvals   |--> AI provider (minimized context)
                                           |       |--> Integration adapters
                                           |             email / Calendly / n8n
                                           +--> PostgreSQL, inaccessible publicly
                                                business state, sessions, approvals,
                                                integration events, audit events
```

Email, attachments, webhook bodies, n8n callbacks, AI output, and retrieved knowledge are untrusted data. AURA application services are the only path for changing business records, approval state, or executing protected actions. Agents, the browser, and n8n receive no direct database access.

## 4. Identity and Authentication

### 4.1 Human accounts

- The MVP uses individually assigned accounts; public self-registration is disabled. An administrator provisions, disables, and assigns roles to users.
- Passwords are verified using a modern adaptive password hash (Argon2id); plaintext passwords are never stored. Parameters are tuned for the deployment host and reviewed against current password-storage guidance during implementation.
- Login attempts are rate-limited and failures are recorded without revealing whether a username exists. Password reset or recovery must use a single-use, time-limited mechanism; if that flow is not implemented, recovery is administrator-managed rather than a predictable or reusable link.
- Disabled users lose access immediately, and their active sessions are revoked.

### 4.2 Browser sessions

The same-origin server-rendered dashboard uses opaque, random, revocable server-side sessions. The browser receives only the session identifier in a cookie configured `Secure`, `HttpOnly`, and `SameSite=Strict`, with a host-only scope and root path. Session identifiers are rotated after authentication and privilege changes; logout, account disablement, password reset, and administrative revocation invalidate them. Idle and absolute expiry limits are configured during TASK 26.

State-changing browser requests use a server-validated CSRF token in addition to the session cookie. `GET`, `HEAD`, and `OPTIONS` handlers do not perform state changes. Approval decisions are POST operations and require CSRF validation, authorization, and an audit event.

### 4.3 API and service identities

Dashboard API routes use the authenticated session and the same permission checks as their corresponding page actions. Any future machine-to-machine API uses a distinct service identity with narrow scopes, credential rotation, and no shared human credentials. Credentials are not placed in URLs or browser storage.

Integration webhooks are authenticated with the provider's supported signature/token mechanism. n8n callbacks use a dedicated secret or signature, timestamp/replay checks where supported, payload validation, and event deduplication. A webhook identity can report an integration event; it cannot approve an action or inherit a human permission.

## 5. Authorization and Role Model

Authorization is role-based for the initial single-business MVP. The backend checks both the requested capability and the target resource on every operation. Roles are assigned explicitly; unrecognized roles or missing permission mappings deny access.

| Role | Permitted capabilities | Restrictions |
|---|---|---|
| **Administrator** | Manage user accounts, role assignments, integration configuration, and approved policy configuration; inspect operational records and audit history. | Administrative status alone does not grant approval of a user's own proposed action. No policy edit may retroactively authorize an already queued action without re-evaluation. |
| **Operator** | View and update assigned operational requests, tickets, and tasks; prepare action proposals; inspect relevant workflow state. | Cannot change roles or security policy, or approve/reject actions unless separately granted the Approver capability. |
| **Approver** | Review approval requests and approve/reject eligible actions within the approver's operational scope. | Cannot approve an action they proposed or materially changed. Cannot change risk policy or grant themselves approval permission. |
| **Read-only** | View operational records and permitted history. | Cannot create, modify, execute, approve, reject, or administer. |

For the MVP, a user may hold more than one role only through explicit administrator assignment. Separation-of-duties checks still apply: an actor cannot approve their own proposal even if they also hold the Approver role. If no eligible approver is available, the action remains pending or expires; the system does not lower its risk or auto-approve it.

## 6. Action Risk Classification and Execution Policy

Risk is assigned to the **proposed action**, not just the originating request. A deterministic, versioned AURA policy evaluates the action type, target, impact, reversibility, and relevant business constraints. AI-provided risk labels are advisory input only; AURA policy computes the effective classification. Policy and allowlist changes are restricted to administrators and audited.

| Risk | Policy | MVP examples |
|---|---|---|
| **LOW** | May execute automatically only when the exact action type and parameters are allowlisted, validated, and within configured limits. | Record a classification; create an internal ticket/task; send a fixed receipt acknowledgement after request registration; send an internal notification. |
| **MEDIUM** | Apply explicit per-action policy. Default to approval for a customer-visible or materially state-changing action; automation is permitted only for narrowly constrained, pre-approved templates or bounded operations. | Send a standard clarification or scheduling link; change a non-critical priority; update a routine appointment detail. |
| **HIGH** | Always requires explicit approval from an eligible human before execution. No configuration or AI output may bypass this rule. | Confirm cost-bearing or binding work; commit to a service date outside approved policy; order/purchase; disclose sensitive customer information; delete records; change security settings or permissions. |
| **UNKNOWN / UNCLASSIFIED** | Block execution and route to an authorized human for classification or correction. | New action type, malformed proposal, unavailable policy, or contradictory risk signals. |

The high-risk examples are conservative defaults for the maintenance-company scenario. The precise business thresholds and action allowlist are implemented and versioned under TASK 50. If evaluation fails, policy is missing, or a proposed action changes type/target/parameters after evaluation, execution is blocked pending fresh evaluation.

## 7. Human Approval Lifecycle

```text
Proposed action
      |
  Validate schema and target; compute risk under policy version
      |
  +--- Allowlisted LOW (or explicitly permitted MEDIUM) --> record decision --> execute
  |
  +--- Approval required --> create immutable pending request --> wait
                                      |
                         authorized Approver decision
                              /              \
                         REJECTED          APPROVED
                            |                  |
                       terminal block   revalidate and execute once
```

1. **Propose:** A workflow, operator, or AI tool submits a typed action proposal through an AURA application service. The proposal identifies action type, target entity, parameters, originating request/workflow, rationale, and proposer.
2. **Evaluate:** AURA validates the schema and business preconditions, computes risk using a versioned policy, and records the result. The AI's risk label or rationale cannot grant authority.
3. **Automate or pause:** An allowlisted low-risk action may proceed and receives an authorization record. Otherwise, AURA creates a pending approval request and holds the side effect. High-risk always pauses for approval.
4. **Present context:** The dashboard shows the proposed action and exact target/parameters, relevant request/ticket context, rationale, risk, policy version, and any warnings. Sensitive fields are minimized according to the approver's permission.
5. **Decide:** An eligible Approver submits approve or reject with an optional comment. AURA checks session validity, permission, scope, separation of duties, request status, and CSRF protection. The decision is stored with user ID and server timestamp. Only one terminal decision can win under concurrent requests.
6. **Execute:** Approval releases the same action version only. Immediately before execution, AURA checks that the approver and action remain valid, the approval has not expired or been revoked, the action hash still matches, the target remains in the required state, and current policy still permits it. A changed action or tightened policy requires a new approval.
7. **Record outcome:** The external/internal execution uses a stable idempotency key. AURA records success/failure and correlates it to the approval, request, workflow, and actor. Ambiguous side-effect outcomes enter reconciliation/manual review; they are not blindly repeated.

Approval requests have a configurable expiry; the MVP default is 24 hours. Expiry, cancellation, rejection, or material proposal change blocks the associated action. Timeout never implies approval. An expired action may be re-proposed and re-evaluated, creating a new approval record rather than reopening the old one.

### 7.1 Approval state model

`PENDING` may transition to exactly one of `APPROVED`, `REJECTED`, `EXPIRED`, or `CANCELLED`. An approved request may transition to `EXECUTING`, then `EXECUTED` or `EXECUTION_FAILED`/`NEEDS_REVIEW`. Rejected, expired, and cancelled requests are terminal. An execution retry does not create another approval and must use the existing idempotency key; a changed action requires a new proposal and approval.

The approval record should retain: action type and version, canonical action-payload hash, target, request/ticket/workflow references, proposer, computed risk and policy version, rationale/context reference, status, expiry, decision actor/time/comment, execution identity/key, and execution result reference. Store only data needed to explain and recover the decision; avoid duplicating entire emails or attachments.

## 8. Sensitive-Action Safeguards

- All protected effects pass through a single authorization/execution service or equivalent application boundary; adapters cannot be called directly from AI or HTTP routes.
- Authorization is checked on every request and immediately before delayed work executes. A prior approval is not a permanent capability token.
- The approval service uses conditional state transitions/transactions to prevent concurrent approval, double execution, or a race between cancellation and dispatch.
- Approval records are immutable after a decision. Corrections are new events/records, not silent edits.
- No bulk “approve all” operation is provided in the MVP. Each approval is a conscious decision tied to its exact action.
- Low-risk automation uses an explicit allowlist with parameter constraints, not a general “low risk means run anything” rule.
- AI and n8n can prepare proposals or report results, but cannot create user sessions, set roles, change policy, decide an approval, or directly invoke protected adapters.
- External side effects use the Task 11 outbox and idempotency controls. Unknown delivery outcomes are placed in reconciliation/review rather than retried without checking.

## 9. Data, Secrets, and Audit Protection

### 9.1 Data and secrets

- PostgreSQL is not exposed to the public network. Application and migration identities are separate; the runtime identity receives only required table/operation privileges.
- Integration and AI credentials are delivered through protected configuration/secrets management (implementation in TASK 18), excluded from source control, logs, prompts, and workflow payloads, and rotated when exposure is suspected.
- TLS protects browser, integration, and database traffic where it crosses a host or network boundary. Production proxy headers are trusted only from the configured reverse proxy.
- Validate and size-limit API, webhook, and attachment inputs. Parse attachments in an isolated processing path and store files outside PostgreSQL as defined by the data architecture.
- Minimize customer content passed to AI and observability providers. Treat retrieved documents and all customer-provided content as untrusted; prompt instructions cannot change policy or permissions.
- Apply documented access, retention, backup, and restoration controls to business data and audit records. Operational logs and AI traces omit raw messages and credentials by default.

### 9.2 Audit events

The audit trail is append-only through normal application paths. Record authentication success/failure, session revocation, role and policy changes, access denials for sensitive operations, action proposal and risk decision, approval/rejection/expiry/cancellation, execution attempts and outcomes, and relevant administrator recovery operations.

Each event carries event ID, server timestamp in UTC, actor identity/type (human, system, or integration), action, target entity, outcome, and request/workflow/correlation references. Approval events also include policy version and action hash. Do not record passwords, session tokens, API keys, full attachment content, or unredacted message bodies. Access to audit history is restricted and audit access is itself logged.

## 10. Responsibilities and Implementation Mapping

| Concern | Architecture owner | Implementation roadmap |
|---|---|---|
| Login, password verification, sessions, account lifecycle | Core Security / API | TASK 26 |
| Role checks and authorization dependencies | Core Security / application services | TASK 26, TASK 53 |
| Action taxonomy and versioned risk rules | Governance / domain policy | TASK 50 |
| Pending approval, decisions, expiry, state transitions | Approval Management | TASKS 51–52 |
| Exact-action binding, idempotency, revalidation, execution gate | Workflow + Approval + Integration services | TASKS 39–42, 54 |
| Audit event capture and review controls | Audit/Observability | TASKS 42, 55 |
| Secret delivery, rotation, environment isolation | Infrastructure / deployment | TASKS 18–19 |
| Approval dashboard presentation | Dashboard | TASK 66 |

The tasks above implement this architecture; they do not transfer the approval decision or security boundary to the frontend, AI provider, or n8n.

## 11. Security and Approval Verification Criteria

The architecture is satisfied when the implementation can demonstrate that:

- Unauthenticated requests cannot access protected dashboard/API functions; disabled/revoked users lose access.
- Authenticated users cannot perform operations outside their role and resource scope; the backend denies by default.
- CSRF-protected state changes reject missing/invalid tokens; read methods do not cause state changes.
- A user without approval permission cannot decide an approval, and an approver cannot approve their own proposal.
- Low-risk automation is limited to the explicit allowlist; medium-risk behavior follows configured policy; high-risk, unknown, and unclassified actions do not execute without the required review.
- Pending, rejected, expired, cancelled, modified, or stale-policy actions cannot execute. Approval applies only to the same action payload and target.
- Concurrent/retried approval or execution requests cannot create duplicate decisions or unintended duplicate side effects.
- Authentication, policy, approval, and execution events can be audited without exposing credentials or unnecessary customer content.
- AI output, webhook data, and n8n callbacks cannot create permissions or bypass the AURA authorization service.

These criteria align with the existing security acceptance criteria SEC-001–SEC-008 and approval criteria AC-027–AC-039; implementation tests belong to the relevant development and testing tasks.

## 12. Architecture Decisions

| ID | Decision | Status |
|---|---|---|
| SEC-ARCH-001 | Use server-side authorization with deny-by-default role checks. | Accepted |
| SEC-ARCH-002 | Use individual human accounts and revocable opaque server-side browser sessions. | Accepted |
| SEC-ARCH-003 | Hash passwords with Argon2id; never store plaintext credentials. | Accepted |
| SEC-ARCH-004 | Use CSRF tokens for cookie-authenticated state-changing browser requests. | Accepted |
| SEC-ARCH-005 | Use Operator, Approver, Administrator, and Read-only capabilities with separation of duties. | Accepted |
| SEC-ARCH-006 | High-risk actions always require explicit approval; unknown actions fail closed. | Accepted |
| SEC-ARCH-007 | Bind approval to an immutable action version and revalidate immediately before execution. | Accepted |
| SEC-ARCH-008 | Record security and approval events in an append-only application audit trail with data minimization. | Accepted |
| SEC-ARCH-009 | External service identities and webhooks are separate from human identities and cannot approve actions. | Accepted |

## 13. References

- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) — deny by default and validate permissions on requests.
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) — secure session handling and cookie attributes.
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) — adaptive password hashing, including Argon2id.
- [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) — synchronizer tokens and safe-method guidance.
- [AURA Acceptance Criteria and Definition of Done](../requirements/acceptance-criteria-and-definition-of-done.md)

---

**Deliverable:** Security and Human Approval Architecture  
**Roadmap Task:** M02 — TASK 13
