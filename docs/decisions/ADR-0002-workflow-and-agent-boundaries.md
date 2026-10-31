# ADR-0002: LangGraph orchestration and bounded scene subgraphs

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

Context: owner requires a proper orchestrator, direct-video APIs, prompt/VLM validation and targeted regeneration. This replaces the plain-state-machine recommendation.

## Recommendation

Use **LangGraph OSS Python**, a supported Postgres checkpointer on Neon, stable run/thread IDs and scene-specific subgraphs. Pydantic validates node inputs/outputs. Store artifact references, never media bytes in graph state. Hosted LangSmith/Agent Server is optional, not required.

Keep the original eight roles; add Scene Prompt Compiler. QA/Safety owns prompt and scene/final judge subgraphs; Asset Generator owns API submission/poll/retrieval and narration assets. Planner owns story, educational goal, localization and timeline. Compiler turns those plans plus a continuity bible into provider-specific prompts. Judges return structured evidence/repair codes, never executable instructions.

Deterministic edges enforce budgets, capability/rights checks, scene/locale cardinality, retry limits and readiness. Successful scenes remain cached while failed scenes regenerate. Default concurrency is one generation/assembly job, limited further by role-specific quotas. No intermediate human approval/manual scene step; only final posting is human.

Submit → persist receipt → scheduled poll/retrieve → validate are separate durable operations. Graph checkpoints cannot make remote side effects exactly-once. Domain job ledger tracks attempts/receipts; checkpoints track progression. Persist an intent/outbox, use provider idempotency/reconciliation, and repair mismatched graph/ledger state after crashes; do not assume separate commits are atomic.

## Alternatives examined

These are fit judgments, not benchmarks. All need application-level idempotency and capacity controls.

| Option | Resume/control and gates | Fit / trade-off |
| --- | --- | --- |
| **LangGraph** | Explicit graphs/checkpoints, conditional validation/repair loops | Closest fit for auditable scene subgraphs and provider independence. |
| Google ADK | Resumable agents and workflow/loop patterns; eval/human tooling | Strong alternative; equivalent job/checkpoint tests still required. Not rejected for lacking persistence. |
| CrewAI Flows | Typed state, routing and persistence/checkpoint tools | Readable roles; conversational crews add little to exact media transitions. |
| OpenAI Agents SDK | Agent loops/handoffs/sessions, guards/traces | Possible reasoning harness; whole media-job durability still ours. No need to layer it over LangGraph. |
| Microsoft AutoGen / AG2 | Separate frameworks with state/cooperation/trace primitives | Wider conversation surface; don't conflate namespaces or imply persistence absent. |
| Temporal | Durable execution/replay/activity retries | Strong distributed upgrade; larger service/operating burden. |
| Prefect / Dagster | Workflow/job/asset execution and operational UI | Good alternatives for scheduled jobs; scene judgment/repair still domain logic. |
| Plain typed state machine | Smallest dependency footprint | Superseded: explicit framework requirement and added branch/repair complexity. |

A separate timer/job wakeup drives due work; LangGraph is not an always-on scheduler. Revisit Temporal for actual multi-host durable execution needs; do not add two agent frameworks merely for role names.

Checked 2026-10-31: [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers), [ADK resume](https://adk.dev/runtime/resume/). Other primary comparisons remain in the [historical survey](../RESEARCH_LOG.md#12-engineering-stack-research).
