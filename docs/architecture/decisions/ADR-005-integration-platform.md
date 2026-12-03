# ADR-005: External Integration Platform

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

The MVP must receive and send customer email, coordinate Calendly bookings, and support optional automation. Functional requirements specify IMAP, SMTP, Calendly, and n8n. Core business workflow state and action authorization remain AURA responsibilities.

## Decision

- Integrate generic email providers through IMAP for inbound polling and SMTP for outbound delivery, behind AURA email adapters.
- Integrate Calendly through its supported API and authenticated webhooks behind a Calendly adapter. Persist provider event identifiers and deduplicate inbound events.
- Use n8n only for non-critical supporting automation, notifications, scheduled support workflows, and prototypes via authenticated APIs/webhooks. AURA remains the source of truth and revalidates every callback/action.
- Persist inbound event identities and outbound operation intents in PostgreSQL before asynchronous processing; apply Task 11 idempotency, bounded retry, and reconciliation policy.

## Alternatives considered

- **Vendor-specific email API:** not selected because the requirements call for generic IMAP/SMTP compatibility.
- **n8n as the primary orchestrator:** rejected because it would move durable business state and authorization outside AURA.
- **Direct provider calls from domain modules:** rejected because it couples business rules to external protocols and makes replacement/failure handling inconsistent.

## Consequences

- IMAP polling latency and provider-specific message semantics need configuration and operational monitoring.
- SMTP cannot guarantee atomic delivery with a PostgreSQL transaction; ambiguous outcomes need reconciliation before a potentially duplicate resend.
- Calendly API/webhook capabilities and authentication details must be confirmed against the selected account/API during integration implementation.
- n8n outage may delay optional automations but must not block core request processing.

## References

- [Task 11 Integration and Workflow Architecture](../integration-and-workflow-architecture.md)
- [AURA functional requirements](../../requirements/functional-requirements.md)
