# ADR-0002: Deterministic workflow with bounded reasoning roles

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: eight role names describe responsibilities, not eight independent chatbots. Most work is validation, media processing, file IO or state transitions. A general multi-agent conversation adds uncertainty to steps that must be resumable and auditable.

## Recommendation

Implement a plain typed state machine, persisted in SQLite, with one foreground executor. Keep all eight requested role specs: Trend Scout, Topic Researcher, Content Planner, Asset Generator, Video Editor, QA/Safety Reviewer, Draft/Scheduler, Analytics Strategist. Researcher verifies evidence/topic suitability; Planner owns original scripts/storyboards and localized engagement. Keep these responsibilities distinct but use the same LLM adapter and schema-validation code. No merger or extra agent is needed.

Reasoning ends at validated recommendations: topic ranking, story/poem writing, scene planning, qualitative review and strategy suggestions. Deterministic workflow code owns ordering, budgets, schema/rights validation, retries, disk paths, FFmpeg invocation, approvals, reminder creation and provider selection. No role may initiate an open-ended tool loop, alter safety policy or publish. Asset/editor/draft roles use deterministic implementations by default.

Initial LLM: local Ollama with a pinned, licence-recorded Qwen3-4B quantization. Optional Groq free adapter after term/quality checks; Gemini remains conditional on adult-only API-client eligibility. Neither API gateway nor a framework gets authority to choose a paid fallback.

## Alternatives examined

Ratings below are project-fit judgments, not benchmarks. “Needs integration” is not “feature absent.” Model calls are nondeterministic regardless of framework; replay must reuse stored outputs.

| Option | Determinism / resumability | Human gates / observability | Learning, coupling and local fit |
| --- | --- | --- | --- |
| **Plain state machine** | Explicit transitions; application-owned checkpoint/retry logic | Explicit approval rows + JSONL/usage; we test crash behavior | Lowest conceptual surface, provider-neutral; best fit for eight mostly fixed steps. |
| LangGraph | Explicit graphs/checkpointers; good checkpoint/restart primitives | Interrupt/checkpointer workflows; telemetry integration available | Best upgrade if branching/replanning becomes complex; graph/checkpointer abstractions add a dependency today. |
| CrewAI | Flows can combine deterministic routing, typed state and persistence | Checkpoints/human feedback require matching chosen flow path | Role-oriented authoring fits names; crews/conversations unnecessary for renders. Medium abstraction/coupling. |
| OpenAI Agents SDK | Agent loop/handoffs/sessions; whole render-job durability still needs an app design | Guardrails, approvals and traces documented | Useful reasoning harness; model/trace plumbing not a reason to replace fixed media workflow. SDK is distinct from hosted Agents API. |
| Microsoft AutoGen | Agent/team save/load; application defines safe media/job resumption | Human-in-loop and tracing documented | Conversation/team abstraction is a larger surface; avoid confusing its packages with AG2. |
| AG2 / AG2 Classic | Current AG2 describes typed channels and WAL; Classic is separate | Human hooks/audit primitives documented | Multi-agent cooperation focus; version/namespace distinctions and full durable semantics need a spike if adopted. |
| Google ADK | Workflow graphs, sessions and multiple runtimes available | Human input/trace integration; exact selected-store recovery needs evaluation | Broad model/hosting ecosystem, medium setup/coupling; avoid adding because a cloud LLM is selected. |
| Temporal | Strong durable deterministic execution with external activities | Durable waits/signals, history and UI | Excellent distributed durability, but service/worker/replay operational burden exceeds one laptop. |
| Prefect | Python flows/tasks; exact current cache/retry semantics need a spike (docs fetch incomplete) | Operational workflow tooling; approval pause integration must be proven | Reasonable alternative for growing scheduled jobs; server/control-plane choices add surface. |
| Dagster | Run/step-oriented orchestration and retries | Execution history/UI; editorial approval remains domain state | Strong data/assets platform; heavier vocabulary/setup than this media CLI. |

At least two practical upgrade options remain: LangGraph for dynamic content branches; Prefect/Temporal for independently deployed jobs. None eliminates idempotent providers, rights gates or a domain approval record.

## Consequences

We own the small runner and its failure/resume tests. We do not promise exactly-once remote generation: provider timeouts can leave unknown side effects; reconcile rather than blindly repeat. Each stage consumes frozen typed input and returns a typed artifact; the workflow alone commits success. LLM semantic retries are bounded and cannot turn a safety rejection into a network retry.

Revisit when parallel workers, multi-machine jobs, durable overnight service execution or genuinely dynamic planning are demonstrated requirements. Do not turn this into a reusable workflow framework for hypothetical users.

## Evidence

Checked 2026-10-31: [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [CrewAI Flows](https://docs.crewai.com/en/concepts/flows), [official OpenAI SDK overview](https://developers.openai.com/tracks/building-agents), [OpenAI approval guidance](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), [AutoGen state](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/state.html), [AG2](https://github.com/ag2ai/ag2), [ADK](https://adk.dev/), [Temporal](https://docs.temporal.io/workflow-execution), [Prefect](https://github.com/PrefectHQ/prefect), [Dagster retries](https://docs.dagster.io/deployment/execution/run-retries).
