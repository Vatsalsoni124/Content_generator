# Proposed tech stack — approval checkpoint

Date: 2026-10-31. **Status: PROPOSED; owner approval pending.** This is the decision package required before scaffolding. Recommendations are not installed dependencies or working features yet. Research evidence and unresolved claims: [RESEARCH_LOG.md](RESEARCH_LOG.md).

## Confirmed constraints and working defaults

- Audience: ages 4–7, Hindi and English, India; adult-operated creator tool.
- Reference laptop: CPU only, 16 GB RAM; Windows/macOS/Linux. No GPU, Docker, Redis, database server, paid subscription or cloud hosting required.
- Original scripts/prompts may go to explicitly enabled free cloud APIs; never children's data. Local mode remains available after initial dependency/model downloads.
- One topic produces an original poem concept and an original short-story concept. A run selects `hi-IN`, `en-IN`, or both; the proposed default is both, producing two concepts with four localized draft variants. Localization must preserve meaning and rhyme appropriately, not mechanically translate.
- Proposed media baseline: 9:16, 1080×1920, 30 fps, MP4 H.264/AAC; short scene-by-scene encoding limits memory. Poem 30–45 seconds and story 45–60 seconds are initial editorial targets, not platform limits.
- No child-facing service, contact collection, viewer profiling, real children's faces/voices, franchise imitation, or manipulative engagement. Human verifies the final video, rights and platform fields and performs the final publish click.

## Decision table

| Area | Recommendation | Reason / boundary | ADR |
| --- | --- | --- | --- |
| Language/runtime | Python 3.12; `src/content_generator` package | AI/media ecosystem with mature CPU tools; avoid latest-runtime wheel churn. Revisit support floor when locking dependencies. | [0001](decisions/ADR-0001-language-and-runtime.md) |
| Dependencies/tooling | uv + `pyproject.toml` + committed `uv.lock`; Ruff, mypy, pytest; Makefile with direct Windows-compatible equivalents | Small reproducible Python project; no global installs required for dry-run. | [0001](decisions/ADR-0001-language-and-runtime.md) |
| Orchestration | Explicit typed state machine; eight bounded role modules; no agent framework initially | Deterministic order and approval gates; LLMs make content judgments, not workflow or publication decisions. | [0002](decisions/ADR-0002-workflow-and-agent-boundaries.md) |
| Contracts/state | Pydantic v2, versioned JSON hand-offs, immutable validated outputs | One schema definition per hand-off, no free-form inter-agent chat or hidden shared memory. | [0003](decisions/ADR-0003-contracts-and-state.md) |
| Persistence | stdlib SQLite + ordered SQL migrations; hashed artifact files on local disk | Single-user durability without a server or ORM; no vector database. Keep live state outside OneDrive/iCloud/network shares. | [0004](decisions/ADR-0004-persistence-and-artifacts.md) |
| Execution | One foreground runner, serial resource-heavy work, FFmpeg child process; explicit resume | Supports long renders/retries without a task broker. Run stops while laptop sleeps or process exits; resumes from checkpoints. | [0005](decisions/ADR-0005-job-execution.md) |
| LLM | Phase 0 mocks; Phase 1 Ollama + pinned quantized Qwen3-4B; optional approved free Groq adapter | Stable zero-service-cost local path. Quality/CPU performance must pass bilingual evals; no guaranteed model quality. Gemini remains conditional on terms review. | [0002](decisions/ADR-0002-workflow-and-agent-boundaries.md), [0009](decisions/ADR-0009-testing-and-evals.md) |
| Images | Phase 2 Cloudflare Free/schnell candidate; audited local original/CC0 pack fallback | Free image API can disappear; local scenes must still render without diffusion or a GPU. | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Narration | Kokoro local Hindi/English adult narrator; approved Piper voice or licensed adult recording fallback | No service quota. Hindi quality is a release gate; a manual recording is an explicit degraded fallback. | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Captions/rendering | faster-whisper CPU INT8; measured phrase-caption fallback; FFmpeg/libass + Pillow; Noto Devanagari | Entire video can be assembled programmatically from stills. Remotion is a later option for richer animation. | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Music/SFX | Curated CC0/original local pool; narration-only fallback | Per-file rights evidence, no scraped music or implicit cross-platform rights. | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Interface | stdlib argparse CLI first; local review dashboard decision deferred until CLI exit checks pass | Requested commands work without a web server. No frontend scaffold now. | [0007](decisions/ADR-0007-cli-and-review-interface.md) |
| Config/prompts | `.env` secrets only; versioned TOML channel settings and Markdown prompts | Reproducible brand/language/safety rules with prompt/config hashes per run. | [0008](decisions/ADR-0008-config-and-prompts.md) |
| Safety/approval | Pre-generation checks + post-render QA + blocking rights/originality checklist + digest-bound human approval | QA pass means awaiting review. Approval cannot grant a publishing capability or override a hard safety block. | [0003](decisions/ADR-0003-contracts-and-state.md), [0009](decisions/ADR-0009-testing-and-evals.md) |
| Observability | stdlib structured JSONL logs; SQLite StepAttempt/Usage records; CLI run history | Per-run trace, model/prompt/version/quota/cost even at zero, redacted secrets; no hosted tracing needed. | [0003](decisions/ADR-0003-contracts-and-state.md), [0005](decisions/ADR-0005-job-execution.md) |
| Scheduling/analytics | ICS + persisted due list; conservative IST priors, then own-channel aggregates | Reminders never schedule public posts. Explicit minimum data threshold and low-confidence estimates. | [0010](decisions/ADR-0010-analytics-and-scheduling.md) |
| Publishing later | Canonical local draft; optional explicit YouTube private upload in Phase 5; Meta export unless safe draft semantics are verified | No v1 API public/unlisted upload, publish call, or automatic publish-time field. Current YouTube audit docs conflict; Meta native drafts are not assumed. | [0007](decisions/ADR-0007-cli-and-review-interface.md) |

## Planned component flow

```mermaid
flowchart LR
    C[Versioned channel config] --> T[Trend Scout]
    H[Prior aggregate history] --> T
    T --> R[Topic Researcher]
    R --> P[Content Planner: poem and story]
    P --> G[Preflight safety and rights gate]
    G --> A[Asset Generator]
    A --> V[Video Editor]
    V --> Q[QA and Safety Reviewer]
    Q -->|blocked| B[Quarantined artifacts]
    Q -->|pass| D[Local Draft and Scheduler]
    D --> S[Analytics Strategist: next-run brief]
    D --> U[Await human review]
    U --> M[Human uses platform UI to publish]
    DB[(SQLite and artifact manifests)] -. checkpoints .- T
    DB -. checkpoints .- Q
    DB -. checkpoints .- D
```

The reasoning roles remain separately documented as requested; they do not run independent autonomous loops. Asset Generator, Video Editor and Draft/Scheduler are principally deterministic services. Analytics consumes prior authorized channel aggregates; in Phase 0 it uses a cold-start mock and does not claim generated-but-unpublished videos have views.

## Provider contract boundary

Every external capability gets a narrow typed interface: `LLMProvider`, `ImageProvider`, `VideoGenProvider`, `TTSProvider`, `AlignmentProvider`, `MusicProvider`, `CalendarProvider`, `PlatformDraftProvider`, `TrendProvider`, and `MetricsProvider`. Local/mock adapters implement the same contracts. A renderer contract isolates the FFmpeg implementation. Unused optional adapters need no implementation beyond a capability contract in Phase 0.

Every response includes output/provenance, provider/model version, request ID, usage units, known/unknown quota remaining, elapsed time and cost currency/amount. Unknown usage is not zero. A default zero monetary budget rejects paid providers before the call; no hidden paid failover. Supported capabilities distinguish `local_export`, `private_upload`, `native_draft`, `unpublished_container`, and disclosure-field support.

External sources and model outputs are untrusted data, never instructions for tool execution. Agents cannot create subprocess command text, modify paths outside the run folder, access secrets directly, or enable new providers. Download adapters and renderers validate paths, payload limits and file types; FFmpeg uses argument arrays, no shell.

## What Phase 0 will and will not contain after approval

Phase 0 will contain the full requested document set, eight agent specs/prompts, typed entities/hand-offs, mock providers, SQLite state and artifacts, offline dry-run runner, `run --dry-run`, `list-runs`, `show-run <id>`, resume support, tooling and CI. Mock renders are clearly labelled manifests/text fixtures, **not fake production-ready MP4 files**. Mocks cannot yield a publishable approval.

Real model/trend calls start in Phase 1; actual images, narration and video encoding in Phase 2; comprehensive multimodal QA and the review dashboard in Phase 3; reminders in Phase 4; platform adapters in Phase 5; measured analytics in Phase 6. Safety/rights gates exist from the first runnable scaffold and expand before real drafts are eligible. No feature logic or provider credentials are added at this checkpoint.

Phase 0 checks after approval: schemas and localized pair cardinality; complete mock artifacts/state; unsafe input blocked; resume does not redo completed steps; digest changes invalidate approval; cost/quota trace preserves zero versus unknown; lint/type/tests on CI. Full media rendering and real-provider calls are not necessary to pass the offline scaffold checks.

## Approval record

**Pending.** After an explicit owner response approving this table, record the approval and any requested changes here and mark adopted ADRs Accepted. Only then create the application scaffold and remaining documentation. Permission to research or answer clarification questions is not stack approval.
