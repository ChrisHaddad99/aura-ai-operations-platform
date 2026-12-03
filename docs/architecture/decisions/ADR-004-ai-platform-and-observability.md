# ADR-004: AI Provider, Agent Runtime, and Observability

**Status:** Accepted  
**Date:** 2026-12-03  
**Task:** 12

## Context

AURA requires classification, extraction, response generation, embeddings, and limited tool-enabled agent work. The AI and agent architecture already calls for an initial provider, framework abstraction, validated outputs, human authorization, and traceability.

## Decision

- Use the OpenAI API as the initial LLM and embedding provider behind AURA-owned provider interfaces.
- Use the OpenAI Agents SDK only for agent execution, tool schemas, handoffs, and agent traces where agent orchestration is warranted. Use direct AI service calls for simple classification/extraction tasks.
- Keep business workflows, database access, risk evaluation, approval enforcement, and external side effects in AURA application services. Agents receive narrow tools and validated input/output schemas.
- Use Langfuse as the project-level AI tracing and evaluation platform, instrumenting the Agents SDK and direct model calls as needed. Do not retain duplicate trace streams by default.
- Minimize or redact personal/customer data in traces. Configure SDK tracing so data is sent only to the approved observability destination and consistent with the project's data policy.

## Alternatives considered

- **Provider-neutral framework from day one:** increases abstraction work before a second provider is required; the provider boundary preserves a practical migration path.
- **Agents SDK for every AI call:** unnecessary orchestration overhead for simple one-step calls.
- **OpenAI dashboard tracing alone:** convenient for initial debugging but less suitable as the unified, provider-independent project evaluation history.
- **No external AI observability:** reduces data sharing but weakens the planned trace inspection and evaluation capability; sensitive data minimization is required.

## Consequences

- The MVP depends on OpenAI availability, model behavior, API pricing, and data-processing terms; provider abstraction and evaluation fixtures reduce migration cost but do not make behavior identical across providers.
- Model names, limits, and cost are volatile and must be configured and reviewed during implementation, not hard-coded by this ADR.
- Langfuse provides a common trace/evaluation view; its hosting mode, retention, access, and redaction settings remain deployment/security decisions.
- AI output remains untrusted and cannot independently authorize execution.

## References

- [OpenAI Agents SDK quickstart](https://openai.github.io/openai-agents-python/quickstart/)
- [OpenAI Agents SDK tracing](https://openai.github.io/openai-agents-python/tracing/)
- [Langfuse OpenAI Agents integration](https://langfuse.com/integrations/frameworks/openai-agents)
- [AURA AI and Agent Architecture](../ai-and-agent-architecture.md)
