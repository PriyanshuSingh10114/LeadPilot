# Architecture and failure boundaries

```mermaid
flowchart TD
 A[Website or Instagram] --> B[Validate and normalize]
 B --> C{Event or identity match}
 C -->|Repeated event| X[Return existing ID]
 C -->|Conflict| H[Human review]
 C -->|New or shared identity| D[(CRM event and durable job)]
 D --> E{Safety}
 E -->|Stop| O[Opt out]
 E -->|Sensitive| H
 E --> F[Extract and validate]
 F -->|Invalid after repair| H
 F --> G[Store and score]
 G --> R{Route}
 R -->|Missing| Q[Clarification via outbox]
 Q -->|Reply or deadline| F
 R -->|Uncertain| H
 R -->|Hot| I[Invitation via outbox]
 I --> S{Slot valid and free}
 S -->|Yes| M[Simulated booking]
 S -->|No| H
 R -->|Warm| W[Follow-up via outbox]
 R -->|Cold| P[Park]
 F -->|Transient failure| T[Backoff and retry]
 W -->|Delivery failure| T
 T -->|Exhausted| Z[Error queue and controlled replay]
```

FastAPI checks the operator and records events and jobs atomically. A database advisory lock serializes writes and reads through the repository. PostgreSQL primary keys enforce source-event uniqueness, identity ownership and slot exclusivity. JSONB payloads hold changing fields behind relational IDs, references and timestamps. RLS denies access by default to ordinary roles. The backend uses the table owner.

The worker selects due records with row locks. LangGraph makes conditional safety, extraction, validation and booking decisions. Each reply or timeout starts another pass. Waiting persists in CRM, independently of process memory. Two question fields maximum. The worker commits outbox intent alongside scoring. Another transaction rechecks state and limits and writes the simulated message under a stable ID. All successful transitions create activities. Operator resolution closes the final review. Corrections persist as feedback only.

Savepoints isolate processing exceptions. Three attempts use exponential delay plus up to one second jitter. A crash before commit leaves the pending record intact. Connection failures outside the transaction use a three-second polling delay and cannot record an attempt until PostgreSQL returns. A real provider might accept a request before acknowledgement is stored. Pass the same idempotency key to that provider and reconcile uncertain outcomes before retrying. No exactly-once external guarantee.

The global transaction lock spans model calls and blocks dashboard reads and new opt-outs during extraction. Before scaling, separate inference from database transactions with leases, per-lead ordering and a version check before committing. Delayed retries can currently be overtaken by newer jobs. Traces cover completed passes. Failed attempts appear in job state and structured logs, with incomplete token accounting on rollback.
