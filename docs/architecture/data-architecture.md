# AURA — Data Architecture

**Project:** AURA — AI Unified Response & Automation  
**Document Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap:** M02 — System Architecture and Technology Selection  
**Task:** TASK 09 — Define Data Architecture

---

## 1. Purpose

This document defines how AURA stores, organizes, retrieves and manages application data.

It describes the proposed data entities, relationships, storage technologies, data lifecycle, integrity requirements, security considerations and backup strategy.

The objective is to establish a reliable data architecture that supports AURA's initial MVP while allowing future expansion.

This document defines the architecture. Database tables, SQL statements and application models will be implemented in later development phases.

## 2. Architectural Principles

AURA's data architecture follows these principles:

1. **Single source of truth:** PostgreSQL is the authoritative source for business data and application state.
2. **Data integrity:** Relationships and constraints must prevent inconsistent business data.
3. **Separation of concerns:** Structured data, flexible metadata, vector embeddings and binary files are stored using appropriate mechanisms.
4. **Traceability:** Important business operations and state transitions must be recorded.
5. **Reliability:** Database transactions and idempotent operations must protect against duplicate or inconsistent processing.
6. **Security:** Customer information and business documents must be protected through appropriate access controls.
7. **Extensibility:** The architecture must allow additional integrations, modules and storage providers without requiring major structural changes.

## 3. Database Technology

### 3.1 Primary Database

**Selected technology: PostgreSQL** (see [ADR-002](decisions/ADR-002-data-platform.md))

PostgreSQL will serve as the primary database for AURA.

It will store:

- Customer information.
- Incoming and outgoing communications metadata.
- Customer requests.
- Tickets and tasks.
- Approval requests and decisions.
- Workflow execution state.
- User accounts and permissions.
- AI execution metadata.
- Appointment information.
- Audit events.
- Knowledge document metadata.

PostgreSQL is selected because it provides relational data management, transaction support, JSONB storage, indexing and extensibility through extensions such as pgvector.

### 3.2 Vector Storage

**Selected technology: pgvector** (see [ADR-002](decisions/ADR-002-data-platform.md))

The pgvector extension will support vector storage and similarity searches for AURA's Retrieval-Augmented Generation (RAG) functionality.

It allows document embeddings to be stored and searched directly within PostgreSQL.

This avoids introducing a separate vector database during the initial MVP.

### 3.3 Database Migrations

Database schema changes will be managed through version-controlled migrations.

**Selected technology: Alembic** (see [ADR-002](decisions/ADR-002-data-platform.md))

Migrations will allow the database schema to evolve consistently across development, testing and deployment environments.

## 4. Data Entities

The following entities represent the main information managed by AURA.

| Entity | Description | Example Attributes |
|---|---|---|
| Customer | Represents a customer or business contacting AURA. | ID, name, email, phone, company |
| Communication | Represents incoming or outgoing messages. | ID, direction, sender, recipient, subject, body, timestamp |
| Attachment | Represents a file associated with a communication. | ID, filename, MIME type, storage key, checksum |
| Request | Represents a customer's service request. | ID, customer ID, category, priority, description, status |
| Ticket | Represents a tracked service issue or work item. | ID, request ID, ticket number, status, priority |
| Task | Represents an individual action required to resolve a ticket. | ID, ticket ID, description, assignee, due date, status |
| ApprovalRequest | Represents an action requiring human authorization. | ID, action type, risk level, proposed action, status |
| ApprovalDecision | Records a human approval or rejection. | ID, approval ID, user ID, decision, comment, timestamp |
| WorkflowInstance | Tracks an execution of a business workflow. | ID, request ID, workflow type, status, start time, completion time |
| AuditEvent | Records important system and business events. | ID, event type, actor, entity reference, timestamp |
| KnowledgeDocument | Represents a document available to the knowledge retrieval system. | ID, filename, source, storage key, status |
| DocumentChunk | Represents a text segment extracted from a knowledge document. | ID, document ID, content, embedding, chunk index |
| User | Represents an authenticated dashboard user. | ID, email, password hash, status |
| Role | Defines a user's permissions. | ID, name, description |
| AIExecution | Records an AI model execution. | ID, provider, model, execution status, token usage, latency |
| Appointment | Represents a customer appointment. | ID, request ID, external event ID, start time, end time, status |
| IntegrationEvent | Tracks incoming or outgoing integration events. | ID, provider, external event ID, event type, processing status |

The initial implementation should avoid unnecessary entities. Additional entities can be introduced when justified by actual application requirements.

## 5. Entity Relationships

The following diagram illustrates the proposed conceptual data model.

```mermaid
erDiagram
    CUSTOMER ||--o{ REQUEST : submits
    REQUEST ||--o{ COMMUNICATION : contains
    COMMUNICATION ||--o{ ATTACHMENT : includes
    REQUEST ||--o| TICKET : generates
    TICKET ||--o{ TASK : contains

    REQUEST ||--o{ WORKFLOW_INSTANCE : triggers
    WORKFLOW_INSTANCE ||--o{ APPROVAL_REQUEST : creates
    APPROVAL_REQUEST ||--o{ APPROVAL_DECISION : receives

    REQUEST ||--o{ AUDIT_EVENT : generates
    WORKFLOW_INSTANCE ||--o{ AUDIT_EVENT : generates

    KNOWLEDGE_DOCUMENT ||--o{ DOCUMENT_CHUNK : contains

    REQUEST ||--o{ AI_EXECUTION : triggers
    REQUEST ||--o{ APPOINTMENT : schedules

    USER ||--o{ APPROVAL_DECISION : makes
    USER ||--o{ AUDIT_EVENT : performs

    ROLE ||--o{ USER : assigned_to
```

This is a conceptual model. Exact cardinalities, constraints and optional relationships will be refined during database implementation.

For example:

- One customer can submit multiple requests.
- One request can contain multiple communications.
- One request can generate a ticket.
- One ticket can contain multiple tasks.
- One workflow can generate multiple approval requests.
- One approval request can have multiple recorded decisions.
- One knowledge document can contain multiple document chunks.

## 6. Data Storage Strategy

AURA will use different storage mechanisms depending on the type of information.

### 6.1 Relational Data

Structured business information will be stored in PostgreSQL relational tables.

Examples include:

- Customers.
- Requests.
- Tickets.
- Tasks.
- Approvals.
- Users and roles.
- Workflow instances.
- Appointments.

Relationships will use foreign keys to maintain referential integrity.

Important business states, such as request status and approval status, will be represented using explicit database fields rather than being hidden inside flexible metadata.

### 6.2 JSONB Data

PostgreSQL JSONB will store flexible information whose structure may vary between records.

Examples include:

- AI-extracted request information.
- Structured equipment details.
- Integration-specific metadata.
- Proposed action parameters.
- Flexible workflow execution context.

Example:

```json
{
  "service_type": "equipment_repair",
  "equipment": "Industrial pump",
  "location": "Building A",
  "urgency": "high",
  "preferred_date": "2026-12-10"
}
```

JSONB should be used selectively.

Important relationships, frequently queried fields and business states should remain relational columns whenever possible.

### 6.3 Vector Data

AURA will use pgvector to store embeddings generated from knowledge documents.

The RAG data processing workflow will be:

1. A business document is uploaded.
2. The document content is extracted.
3. Extracted text is divided into smaller chunks.
4. Each chunk is converted into an embedding using an embedding model.
5. The text chunk and its embedding are stored in PostgreSQL.
6. AURA performs similarity searches to retrieve relevant knowledge when processing customer requests.

Each embedding must be associated with its embedding model and version.

Embedding dimensions must remain consistent within a vector index. Changing the embedding model or its dimensions may require generating new embeddings and rebuilding the associated index.

### 6.4 File Storage

Binary files will not initially be stored directly in PostgreSQL.

Instead:

- PostgreSQL stores file metadata.
- The filesystem stores the actual files.
- Each file has a unique storage key.
- File checksums can be used to verify integrity and detect duplicates.

For the initial deployment, files will be stored in a persistent Docker volume on the Linux server.

The storage implementation should be abstracted to allow migration to S3-compatible object storage in the future.

## 7. Data Lifecycle

A typical customer request follows this lifecycle:

```text
Incoming Email
      |
      v
Communication Record
      |
      v
Customer Identification
      |
      v
Request Creation
      |
      v
AI Classification and Extraction
      |
      v
Knowledge Retrieval
      |
      v
Ticket Creation
      |
      v
Task Creation
      |
      v
Risk Evaluation
      |
      +----------------------+
      |                      |
      v                      v
Low-Risk Action        High-Risk Action
      |                      |
      v                      v
Automatic Execution    Approval Request
      |                      |
      |                 Human Decision
      |                      |
      |                 Authorized?
      |                   /     \
      |                 Yes      No
      |                  |        |
      v                  v        v
       Action Execution / Rejection
                  |
                  v
          Customer Communication
                  |
                  v
          Request Completion
```

The database must preserve the history of important state transitions, including:

- Request creation and updates.
- AI processing results.
- Ticket and task creation.
- Approval requests and decisions.
- External actions.
- Customer communications.
- Workflow failures and retries.

## 8. Data Integrity and Reliability

AURA must prevent inconsistent and duplicated business records.

The following mechanisms will be used.

| Requirement | Proposed Approach |
|---|---|
| Unique records | UUID primary keys |
| Referential integrity | Foreign key constraints |
| Duplicate email prevention | Unique external message identifiers within mailbox context |
| Duplicate webhook prevention | Unique provider event identifiers |
| Request consistency | Database transactions |
| Workflow traceability | Workflow instances and audit events |
| Approval traceability | Separate approval decision records |
| Concurrent updates | Transactions and appropriate locking |
| Schema evolution | Version-controlled database migrations |
| Timestamp consistency | UTC timestamps |

### 8.1 Idempotency

Idempotency is essential for reliable automation.

For example, if an email is received twice because of an integration retry or polling issue, AURA must not create duplicate customer requests.

External messages and webhook events should have stable identifiers and appropriate uniqueness constraints.

Operations should be designed so that retrying them does not unintentionally repeat their business effects.

### 8.2 Transactions

Database transactions will be used when multiple related business records must be created or updated together.

For example, creating a ticket and its initial tasks should be handled consistently.

If an operation fails partway through, the transaction should be rolled back where appropriate.

External operations, such as sending emails or creating Calendly bookings, cannot be made atomic with a PostgreSQL transaction. These operations will require reliable job execution, idempotency and error handling.

### 8.3 Audit History

Important business events must be recorded, including:

- Request creation and status changes.
- Ticket and task creation.
- AI processing results.
- Approval requests and decisions.
- External actions.
- Customer communications.
- Workflow failures and retries.

Audit records should be append-only through the application's normal operating interface.

Corrections should be recorded as new events rather than silently rewriting historical records.

## 9. Data Identification and Timestamps

### 9.1 Primary Identifiers

UUIDs will be used as primary identifiers for application entities.

This provides globally unique identifiers and reduces coupling between modules.

External identifiers, such as email message IDs and Calendly event IDs, will be stored separately.

### 9.2 Timestamps

All timestamps will be stored in UTC.

The application will convert timestamps into the appropriate local timezone when displaying them to users.

Important timestamp fields include:

- `created_at`
- `updated_at`
- `received_at`
- `started_at`
- `completed_at`
- `approved_at`
- `scheduled_at`

## 10. Security and Data Protection

The data architecture must support the following controls:

- Role-based access control for dashboard users.
- Least-privilege database access.
- Secure handling of customer information.
- Encryption in transit.
- Protected storage of credentials and secrets.
- Appropriate data retention policies.
- Controlled access to uploaded documents.
- Database and file-storage backups.

Sensitive information should not be unnecessarily copied into AI execution records, application logs or monitoring systems.

Passwords must be stored using secure password hashing, never as plaintext.

Credentials and API keys should be managed through secure configuration or a secrets-management mechanism rather than stored as ordinary database values.

## 11. Backup and Recovery

The initial deployment will use:

- PostgreSQL database backups.
- Backups of the persistent file-storage volume.
- Documented restoration procedures.
- Periodic backup verification.

Database backups and file backups must be coordinated so that metadata and referenced files can be restored consistently.

The recovery objectives defined in the Non-Functional Requirements remain the targets:

- **Recovery Point Objective (RPO):** 24 hours.
- **Recovery Time Objective (RTO):** 4 hours.

These are target values that must be validated through backup and recovery testing.

## 12. Architectural Decisions Summary

| ID | Decision | Status |
|---|---|---|
| DATA-001 | PostgreSQL is the primary business database. | Accepted — ADR-002 |
| DATA-002 | pgvector handles vector storage and similarity search. | Accepted — ADR-002 |
| DATA-003 | JSONB stores flexible AI and integration metadata. | Accepted |
| DATA-004 | Binary files are stored outside PostgreSQL. | Accepted — ADR-002 |
| DATA-005 | UUIDs are used for primary identifiers. | Accepted |
| DATA-006 | Timestamps are stored in UTC. | Accepted |
| DATA-007 | PostgreSQL is the source of truth for business state. | Accepted — ADR-002 |
| DATA-008 | Database schema changes are managed through migrations. | Accepted — ADR-002 |
| DATA-009 | Important business events are auditable. | Accepted |
| DATA-010 | Database and file storage are both included in backups. | Accepted |

The technology choices are recorded in the architecture decision records under `docs/architecture/decisions/`. Implementation-specific versions and deployment configuration will be pinned in the relevant environment and infrastructure tasks.

## 13. Scope and Future Considerations

The initial implementation will focus on:

- A single business environment.
- Relational business data.
- Basic document storage.
- Vector search using pgvector.
- Workflow and approval history.
- Reliable request processing.

Future improvements may include:

- Multi-tenant database architecture.
- S3-compatible object storage.
- Advanced data retention and anonymization.
- Database partitioning for large audit and event tables.
- Dedicated vector databases if scale justifies them.
- Advanced reporting and analytics.

These capabilities are outside the initial MVP scope.

---

## 14. Document Completion

**Deliverable:** Data Architecture  
**Version:** 1.0  
**Status:** Proposed Architecture Baseline  
**Roadmap Task:** M02 — TASK 09
