# Architecture

Accepted 2026-10-31. [ADR-0002](decisions/ADR-0002-workflow-and-agent-boundaries.md) compares orchestration alternatives. Approval covers the Phase 0 scaffold, not live resources.

## Components

```mermaid
flowchart LR
  CLI[CLI / future automatic trigger] --> G[Deterministic LangGraph workflow]
  C[Channel config + versioned prompts] --> G
  G --> R[Bounded reasoning roles]
  R --> P[Provider Protocols]
  G --> V[Deterministic gates]
  G --> L[(Phase 0 SQLite + local JSON)]
  P --> M[Authored mock providers]
  G -. future .-> N[(Neon Postgres + private objects)]
  P -. eligibility gates .-> A[Free text / video / judge APIs]
  V --> D[Validated draft bundle]
  D --> H[Human final posting]
```

Nine documented responsibilities map to eleven nodes: QA owns prompt, scene and final-film gates. These are bounded graph roles, not unrestricted chat agents. Selection, prose, prompt composition and judgment can later use LLMs; hashing, retries, accounting, jobs, editing and packaging remain code.

Phase 0 implements mocks, SQLite checkpoints/ledger and JSON artifacts. Neon and Oracle Always Free CPU hosting are production candidates subject to entitlement/capacity checks. No vector store, Redis, dashboard or hosted LangSmith is required.

## Sequence and repair

```mermaid
sequenceDiagram
  participant W as Workflow
  participant P as Planner / compiler
  participant S as Ledger
  participant V as Video adapter
  participant Q as QA gates
  W->>P: Research -> content -> scene prompts
  W->>Q: Validate exact prompts
  Q-->>W: pass or block
  W->>V: Submit eligible scenes
  V-->>W: Job receipts + outputs
  W->>S: Persist checksummed artifacts
  W->>Q: Inspect video/audio/temporal evidence
  Q-->>W: Repair named scene only
  W->>P: Recompile within attempt budget
  W->>V: Regenerate changed scene
  W->>Q: Revalidate scenes and final assembly
  Q-->>W: pass
  W->>S: Unpublished draft + reminder
```

All calls are simulated today. A mock pass is not live media/safety clearance.

## Reliability

Run UUIDs identify graph threads. Handoffs are immutable JSON with SHA-256/byte-length references. Node keys bind upstream refs, config and source/prompt hashes. Scene keys bind compiled prompts, preserving accepted clips through repair. The sync LangGraph checkpointer retains refs and repair IDs; larger bundles stay in artifact storage.

SQLite is authoritative for run/output/event records; state.json and trace.jsonl are inspectable mirrors. Output receipts precede graph transition completion, so restart reuses completed work. Active resume verifies nested file references. Completed/blocked runs return their terminal status; resume is not an audit of completed artifacts.

The five-minute fixture lease prevents concurrent same-run execution and has no renewal. Caught failures release it; hard crashes wait for expiry. Live jobs require renewable fenced leases, submit intents/outbox and ambiguous-outcome reconciliation. LangGraph alone supplies neither exactly-once external effects nor a due-job scheduler.

## Security and boundaries

The CLI has no public-publish operation. Final-posting approval will bind exact media/metadata/rights/disclosure digests; mock drafts can never be authorized. No intermediate human creative queue exists.

Secrets stay outside Git. Traces contain allowlisted stage/status/timing/usage fields, not provider payloads or exception messages. Local files are not an encrypted multi-user vault. Future storage needs private buckets, least privilege, short-lived URLs and authenticated adult access.

Unsafe/unknown QA blocks; missing API blocks; quota stores a future retry; protected full storage blocks admission. Production retries known transient conditions automatically. [Deployment](DEPLOYMENT.md) and [retention](decisions/ADR-0012-retention-and-capacity.md) specify future work.

