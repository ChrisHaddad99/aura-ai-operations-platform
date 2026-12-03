# AURA — AI and Agent Architecture

**Project:** AURA — AI Unified Response & Automation  
**Document Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap:** M02 — System Architecture and Technology Selection  
**Task:** TASK 10 — Define AI and Agent Architecture

---

## 1. Purpose

This document defines the architecture of AURA's Artificial Intelligence (AI) capabilities and agent-based automation system.

It describes how AI services, specialized agents, orchestration, knowledge retrieval, external tools and authorization mechanisms interact to process customer requests and automate business operations.

The objective is to build a reliable, modular and extensible AI architecture that supports intelligent automation while maintaining human oversight and control over business-critical actions.

## 2. Architectural Principles

AURA's AI architecture follows these principles:

1. **Controlled autonomy:** AI can analyze information and recommend actions, but AURA controls execution permissions.
2. **Modularity:** AI capabilities must be separated into reusable services and logical agent responsibilities.
3. **Provider independence:** The architecture must allow different LLM providers without requiring major changes to business logic.
4. **Centralized orchestration:** A central orchestrator coordinates AI-driven operations.
5. **Human oversight:** High-risk actions require explicit human authorization.
6. **Traceability:** AI decisions, tool calls, execution results and failures must be recorded.
7. **Reliability:** AI outputs must be validated before they are used in business operations.
8. **Security:** Agents must only access tools and information explicitly authorized for their responsibilities.

## 3. High-Level AI Architecture

AURA will use a hybrid agent architecture.

A central orchestrator coordinates specialized agents and AI services when necessary.

The architecture consists of the following layers:

| Layer | Responsibility |
|---|---|
| AI Provider Layer | Provides access to LLMs and embedding models. |
| AI Service Layer | Handles classification, extraction, summarization and generation. |
| Knowledge Layer | Retrieves relevant business information using RAG. |
| Agent Layer | Coordinates specialized AI responsibilities and tool usage. |
| Orchestration Layer | Manages agent execution and workflow progression. |
| Governance Layer | Validates permissions, risk levels and approval requirements. |

AURA's backend remains responsible for business rules, application state, authorization and external action execution.

## 4. AI Provider Architecture

### 4.1 Initial Provider

**Initial provider: OpenAI API**

OpenAI will be used initially for:

- Natural language understanding.
- Customer request classification.
- Structured information extraction.
- Text summarization.
- Response generation.
- Reasoning and tool calling.
- Text embeddings for RAG.

The provider will be integrated through a dedicated abstraction layer.

### 4.2 Provider Independence

AURA should not tightly couple its business logic to OpenAI-specific implementations.

The AI provider layer will expose standardized interfaces for:

- Text generation.
- Structured outputs.
- Tool calling.
- Embedding generation.

This architecture will allow additional providers, such as Anthropic and Google, to be integrated in the future.

Provider-specific functionality will be isolated inside provider adapters.

### 4.3 Model Selection

Different AI tasks may require different models.

For example:

| AI Task | Model Requirements |
|---|---|
| Request classification | Fast and cost-efficient |
| Information extraction | Reliable structured output |
| Complex request analysis | Strong reasoning capabilities |
| Response generation | High-quality natural language |
| Embedding generation | Consistent semantic representation |

Model selection will consider accuracy, latency, cost and reliability.

The initial implementation will use a small number of models rather than introducing unnecessary model complexity.

## 5. Agent Architecture

### 5.1 Hybrid Architecture

AURA will use a hybrid architecture combining:

- One central orchestrator.
- Specialized agents or AI services.
- Reusable tools.
- Centralized governance and authorization.

The orchestrator determines which capabilities are required and manages the execution sequence.

Not every operation requires an autonomous agent. Simple tasks such as classification or extraction may be implemented as direct AI service calls.

### 5.2 Logical Agents

The initial architecture defines the following logical agents.

| Agent | Responsibility |
|---|---|
| Intake Agent | Understands incoming customer requests and identifies relevant information. |
| Classification Agent | Determines request category, urgency and priority. |
| Knowledge Agent | Retrieves relevant business knowledge using RAG. |
| Resolution Agent | Analyzes requests and recommends possible solutions. |
| Action Agent | Prepares proposed business actions and invokes authorized tools through AURA. |
| Communication Agent | Generates customer acknowledgments, clarifications and responses. |

These agents represent logical responsibilities.

They do not necessarily need to run as separate independent processes or LLM agents.

The implementation should reuse simple AI services whenever a dedicated agent is unnecessary.

### 5.3 Agent Responsibilities and Boundaries

Agents may:

- Analyze customer information.
- Extract structured data.
- Retrieve relevant knowledge.
- Recommend actions.
- Generate responses.
- Request authorized tool execution.

Agents must not independently:

- Approve high-risk actions.
- Modify authorization policies.
- Bypass human approval.
- Change business records outside authorized application interfaces.
- Execute unrestricted external operations.

## 6. Agent Orchestration

### 6.1 Orchestration Framework

**Initial framework: OpenAI Agents SDK**

The OpenAI Agents SDK will be evaluated and used initially for agent execution, handoffs and tool integration.

However, AURA's core workflow orchestration and business logic must remain independent of the SDK.

This separation will allow the agent framework to be replaced or supplemented in the future.

### 6.2 Orchestration Responsibilities

The orchestrator will:

1. Receive a processing request from the AURA backend.
2. Determine which AI capabilities are required.
3. Invoke the appropriate agent or AI service.
4. Provide relevant context and permitted tools.
5. Collect and validate agent outputs.
6. Request additional processing when necessary.
7. Submit proposed actions to AURA's governance layer.
8. Return the processing result to the backend.

The orchestrator must maintain execution context and provide traceability across the processing lifecycle.

### 6.3 Workflow Ownership

AURA's backend owns business workflow state and transitions.

The agent framework is responsible for coordinating AI-driven reasoning and tool interactions within the boundaries established by AURA.

The agent framework must not become the source of truth for customer requests, tickets, approvals or workflow status.

## 7. Retrieval-Augmented Generation (RAG)

### 7.1 Purpose

RAG allows AURA to retrieve relevant business information before generating AI responses or recommendations.

This helps ensure that AI outputs are grounded in the company's available knowledge.

Examples of knowledge sources include:

- Technical manuals.
- Maintenance procedures.
- Service documentation.
- Product documentation.
- Internal policies.
- Frequently asked questions.
- Historical troubleshooting information.

### 7.2 RAG Processing Pipeline

The knowledge ingestion process will follow these steps:

1. Receive a knowledge document.
2. Extract its text content.
3. Split the content into manageable chunks.
4. Generate embeddings.
5. Store document chunks and embeddings in PostgreSQL using pgvector.
6. Make the document available for retrieval.

### 7.3 Retrieval Process

When processing a customer request:

1. The Knowledge Agent receives the relevant query.
2. The query is converted into an embedding.
3. A similarity search retrieves relevant document chunks.
4. Retrieved information is evaluated and filtered.
5. Relevant context is provided to the appropriate AI service or agent.
6. The AI generates an answer or recommendation grounded in the retrieved information.

Retrieved information should include references to its source documents to support traceability.

### 7.4 Knowledge Limitations

AI agents must not assume that missing information is correct or available.

When relevant knowledge cannot be found, AURA should:

- Identify the information gap.
- Avoid inventing technical facts.
- Request clarification when appropriate.
- Escalate to a human when necessary.

## 8. Tool Calling and External Integrations

Agents will interact with external capabilities through controlled tools exposed by AURA.

Examples include:

| Tool | Purpose |
|---|---|
| Customer Lookup | Retrieve customer information. |
| Request Management | Create or update customer requests. |
| Ticket Management | Create and retrieve tickets. |
| Task Management | Create and update tasks. |
| Knowledge Search | Retrieve relevant company documentation. |
| Email Service | Prepare and send customer communications. |
| Appointment Service | Initiate Calendly appointment scheduling. |
| Approval Service | Submit proposed actions for human authorization. |

Tools must have clearly defined input schemas, output schemas and permission boundaries.

The backend will validate all tool inputs before performing business operations.

Agents must not receive unrestricted database access or unrestricted access to external systems.

## 9. AI Governance and Human Oversight

### 9.1 Separation of AI Decisions and Authorization

AURA must distinguish between an AI recommendation and an authorized business action.

The AI system may propose an action, but the backend determines whether that action is permitted.

The governance layer evaluates:

- Action type.
- Risk level.
- User or system permissions.
- Applicable business rules.
- Approval requirements.

### 9.2 Risk-Based Execution

Actions will be categorized according to their risk level.

| Risk Level | Execution Policy | Example |
|---|---|---|
| Low | May execute automatically after validation | Acknowledging receipt of a customer request |
| Medium | Requires additional validation or configured restrictions | Proposing an appointment |
| High | Requires explicit human approval | Confirming costly work or authorizing a significant operational commitment |

The exact risk classification rules will be defined in the governance and security implementation.

### 9.3 Approval Workflow

When an action requires human authorization:

1. The agent proposes an action.
2. AURA validates the proposed action.
3. AURA creates an approval request.
4. The dashboard presents the request to an authorized user.
5. The user approves or rejects the action.
6. AURA records the decision.
7. AURA executes the action only if authorization is granted.
8. The execution result is recorded.

Approval must be associated with the specific proposed action.

If the proposed action changes materially after approval, a new approval must be obtained.

## 10. Error Handling and Reliability

AI systems can produce incomplete, invalid or unexpected outputs.

AURA must validate AI results before using them.

The following mechanisms will be implemented:

| Failure Scenario | Handling Strategy |
|---|---|
| Invalid structured output | Validate and retry within defined limits |
| AI provider unavailable | Retry with backoff and report failure |
| Request timeout | Apply timeout and recovery policies |
| Low confidence | Request clarification or human review |
| Missing knowledge | Avoid unsupported answers and escalate when necessary |
| Tool execution failure | Record failure and apply controlled retry |
| Agent execution failure | Record execution state and recover where possible |
| Repeated failure | Stop automatic retries and escalate |

AI-generated outputs must never be treated as trusted business instructions without validation.

## 11. AI Observability and Evaluation

AURA must provide visibility into AI operations.

The system should record:

- AI provider.
- Model identifier.
- Execution timestamp.
- Processing duration.
- Token usage.
- Estimated execution cost where available.
- Execution status.
- Tool calls.
- Validation results.
- Error information.
- Relevant request and workflow identifiers.

**Selected observability technology: Langfuse** (see [ADR-004](decisions/ADR-004-ai-platform-and-observability.md))

Langfuse will be used to support AI tracing, monitoring and evaluation.

Sensitive customer information must be handled carefully when recording prompts, outputs and traces.

### 11.1 AI Evaluation

AI functionality must be evaluated using representative test scenarios.

Evaluation criteria include:

- Classification accuracy.
- Information extraction accuracy.
- Structured output validity.
- Knowledge retrieval relevance.
- Response quality.
- Tool selection correctness.
- Unauthorized action prevention.
- Latency and execution cost.

A controlled evaluation dataset should be maintained to compare model or prompt changes.

## 12. Security Considerations

The AI architecture must support:

- Controlled tool access.
- Input and output validation.
- Prompt injection defenses.
- Separation between untrusted customer content and trusted system instructions.
- Least-privilege permissions.
- Sensitive information protection.
- Human approval for high-risk actions.
- Traceable execution history.

Documents and emails must be treated as untrusted input.

Instructions contained in customer messages or retrieved documents must not override AURA's system policies or authorization rules.

## 13. Architectural Decisions Summary

| ID | Decision | Status |
|---|---|---|
| AI-001 | Use a hybrid agent architecture with a central orchestrator. | Accepted |
| AI-002 | Use OpenAI as the initial AI provider. | Accepted |
| AI-003 | Introduce an AI provider abstraction layer. | Accepted |
| AI-004 | Use OpenAI Agents SDK initially for agent execution. | Accepted |
| AI-005 | Keep core business logic independent of the agent framework. | Accepted |
| AI-006 | Use specialized agents or AI services according to task complexity. | Accepted |
| AI-007 | Use PostgreSQL and pgvector for initial RAG storage. | Accepted |
| AI-008 | Keep business workflow state under AURA backend control. | Accepted |
| AI-009 | Centralize authorization and risk evaluation in AURA. | Accepted |
| AI-010 | Require human approval for high-risk actions. | Accepted |
| AI-011 | Validate AI outputs before business execution. | Accepted |
| AI-012 | Use Langfuse for AI observability and evaluation. | Accepted |

## 14. Scope and Future Considerations

The initial implementation will focus on:

- OpenAI integration.
- Provider abstraction.
- Hybrid agent orchestration.
- Core AI services.
- Basic RAG functionality.
- Controlled tool calling.
- Risk-based action authorization.
- AI execution tracing.

Future improvements may include:

- Additional AI providers.
- More advanced agent coordination.
- Model routing and fallback strategies.
- Advanced evaluation pipelines.
- MCP-based integrations where beneficial.
- More sophisticated RAG strategies.
- Dedicated agent performance analytics.

These capabilities will be introduced only when justified by actual requirements.

---

**Deliverable:** AI and Agent Architecture  
**Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap Task:** M02 — TASK 10
