# Approved tech stack

Revision 2 · 2026-10-31 · **Accepted.** Owner: “ok stack approved”, before scaffolding. This replaces the local-first proposal. Evidence: [research update](RESEARCH_UPDATE.md); [historical survey](RESEARCH_LOG.md). Phase 0 implements offline mocks/local test adapters; production cloud services and live media generation are not implemented or deployed.

## Confirmed requirements

Global audience ages 4–7; initial Hindi/English support remains. Fully automatic topic → script/storyboard → scene prompts → direct video API → validation/repair → editing → QA → drafts/reminders. **Human intervention is only at final posting.** No Ollama, manual scene generation/upload/recording, or still-image video fallback. API/hosting/storage defaults must be free and commercially eligible. Unavailable capability means durable wait/block, never a hidden paid fallback or skipped safety check.

One topic yields one poem and one story concept, localized into both languages when requested. Global region and language are independent; a Hindi variant does not imply an India-only audience. Scene duration is discovered per provider, not assumed to be Meta's 5/10 seconds. The creator application remains adult-only and collects no child data.

## Revised decisions

| Area | Recommendation | Reason / boundary | ADR |
| --- | --- | --- | --- |
| Runtime | Python 3.12, uv, Pydantic v2, Ruff/mypy/pytest | Preserve typed contracts and media tooling; no local LLM dependencies | [0001](decisions/ADR-0001-language-and-runtime.md) |
| Orchestration | **LangGraph OSS Python + Postgres checkpointer** | Durable scene subgraphs, conditional repairs and restart recovery; no required hosted control plane | [0002](decisions/ADR-0002-workflow-and-agent-boundaries.md) |
| Hosting | **Oracle Always Free VM candidate** | Fits Python/FFmpeg jobs; actual free allocation and capacity unverified. Render Free is suitable for a control-plane preview, not the sole durable worker | [0011](decisions/ADR-0011-free-cloud-hosting.md) |
| Persistence | **Neon Postgres + private Neon Object Storage** | Current published free limits: 1 GB DB and 5 GB objects; larger than Supabase's 500 MB/1 GB. Confirm account limits/region | [0004](decisions/ADR-0004-persistence-and-artifacts.md) |
| Retention | Automatic TTL, reference checks and projected-byte reservations | Clean before full; protect active work, unpublished drafts and compact rights evidence | [0012](decisions/ADR-0012-retention-and-capacity.md) |
| LLM/VLM | OpenRouter free-model allowlists per writer, validator and judge role; other eligible free APIs optional | Exact model, host terms, modalities, quality and quotas must pass checks. NVIDIA trial keys are not presumed production-eligible | [0008](decisions/ADR-0008-config-and-prompts.md), [0009](decisions/ADR-0009-testing-and-evals.md) |
| Direct video | Typed video adapter; Krea MCP/LTX-2 19B for private feasibility samples | **No free production video API verified.** The local sample check verifies and normalizes the test MP4 outside the draft pipeline. | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Meta-prompts | Versioned poem/story → SceneSpec → provider prompt templates | Continuity bible, action, camera, duration/audio and safety constraints | [scene design](SCENE_GENERATION_AND_VALIDATION.md) |
| Validation | Deterministic gates + prompt judge + actual-video/VLM/audio judges + final-film QA | Bounded targeted retries; uncertain/missing coverage blocks readiness | [0009](decisions/ADR-0009-testing-and-evals.md) |
| Editing/audio | FFmpeg/ffprobe/libass CPU worker; narration/TTS/ASR behind adapters | Assemble actual generated clips; captions/music/normalization, no slideshow substitute | [0006](decisions/ADR-0006-rendering-and-fallbacks.md) |
| Jobs/trace | Leases, persisted job IDs, attempt/usage ledger, scheduled wakeup, structured logs | LangGraph alone is neither a scheduler nor an exactly-once external API guarantee | [0005](decisions/ADR-0005-job-execution.md) |
| Interface | CLI first; authenticated final-posting UI later | No intermediate human approval queue; select dashboard framework after CLI checks | [0007](decisions/ADR-0007-cli-and-review-interface.md) |
| Analytics/reminders | Global cohort-aware aggregates, creator timezone and automatic reminders | No universal global best time; calendar time never becomes an automatic publish timer | [0010](decisions/ADR-0010-analytics-and-scheduling.md) |

## Flow

```mermaid
flowchart TD
    A[Automatic trigger] --> B[Trend / research / plan / localization]
    B --> C[Meta-template compiles scene prompts]
    C --> D[Schema, safety and prompt-judge gate]
    D -->|pass| E[Video API submit / poll / retrieve]
    E --> F[Technical, VLM, temporal and audio judge]
    F -->|bounded repair| C
    F -->|accepted clips| G[FFmpeg assembly and captions/audio]
    G --> H[Final automated QA]
    H -->|pass| I[Draft package and reminder]
    I --> J[Ready for publish]
    J --> K[Human final publish click]
    D -->|exhausted / unsafe| X[Blocked]
    F -->|exhausted / unsafe| X
    H -->|exhausted / unsafe| X
    E -->|quota / availability| W[Durable wait or provider block]
    W -->|eligible capability restored| E
    DB[(Neon graph state and job ledger)] -.-> C
    DB -.-> E
    S[(Private video objects)] -.-> F
```

Keep the original eight role specs and add **Scene Prompt Compiler**. QA/Safety owns prompt and scene/final output judge subgraphs; Asset Generator owns direct-video/TTS API jobs. These are bounded graph responsibilities, not uncontrolled agent conversations. Analytics uses prior authorized published aggregates; new drafts have no invented engagement.

`waiting_quota`/`waiting_provider` resume automatically at known reset/availability times. Unverified entitlement → `blocked_provider_unavailable`; exhausted unsafe/uncertain output repairs → `blocked_quality`; inadequate safe capacity → `blocked_capacity`. None asks the owner to generate or repair scenes. Infrastructure/account maintenance is separate from routine content decisions.

Automated QA yields `ready_for_publish`, never a human approval/public post. Approval is final-posting only and binds exact media/metadata/rights/disclosure digests. No earlier human creative gate. Changes trigger automatic revalidation. No scheduled node has a public-publish capability.

## Feasibility gates and next deliverables

Before claiming production readiness: verify eligible free host capacity; verify direct-video API entitlement/output rights and a real sample; reserve text/VLM/video/storage/egress/DB budgets including retries; pass temporal/audio/unsafe-output and cleanup/restart tests. Both languages may take multiple quota windows. A VLM cannot certify perfect child safety.

Phase 0 supplies docs, nine agent specs/prompts, a minimal LangGraph mock pipeline, typed scene/job/judge contracts, mock providers, persistent offline test adapters, CLI history/resume, CI and deployment/retention specifications. SQLite/files are test adapters only. Mock media is labelled simulated and upload-ineligible. The production flow/statuses above are design targets; actual Phase 0 success is dry_run_complete. No live host provisioning or API activation is claimed by an offline test.

Roadmap revision: Phase 1 includes API capability/terms/quota and metaprompt/text evals; Phase 2 requires direct-video scenes, automatic prompt/output judges and actual assembly before real draft eligibility. QA cannot wait until Phase 3. Phase 3 adds final-posting UX/expanded evals; subsequent phases retain reminders, safe platform integration and analytics. AI video is required now, not optional Phase 7.

## Approval record

Owner confirmed revised requirements, API-only generation and human intervention only at posting, then approved with “ok stack approved” on 2026-10-31. The checkpoint is satisfied. The prior local/still-motion proposal is superseded. This approval does not establish live provider eligibility or authorize paid resources.
