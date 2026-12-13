# Roadmap and exit criteria

The owner approved the revised stack on 2026-10-31. Direct-video API generation and automatic QA are required before real drafts; the former image-animation fallback and optional-video Phase 7 are superseded. Human action occurs only at final posting.

| Phase | Scope | Exit criteria |
| --- | --- | --- |
| 0 | Architecture/research, 12 ADRs, nine agent specs, canonical prompts, contracts, offline graph/CLI, CI | Requested docs present, lint/types/tests pass, all stage artifacts saved, unsafe fixture blocks, honest acceptance report |
| 1 | Provider feasibility + real cloud text/research/planning/meta-prompts | C01–C04 evidence recorded; zero-cost eligible text model and per-language evals; poem/story pairs; live video feasibility proven or explicitly blocked |
| 2 | Direct video scenes + TTS/alignment + automated prompt/scene/final QA + FFmpeg | Actual playable clips/films; strict coverage/rights gates; bounded targeted repairs; recoverable jobs; measured free quota/capacity; no draft if unsafe/uncertain |
| 3 | Final-posting authenticated UI and expanded evals | Exact-bundle final approval, edit invalidation, private access; no intermediate human workflow; anti-repetition/localization regression set |
| 4 | Automatic reminders/scheduling | Durable upsert/due queue, timezone tests, delivery receipts/retries, cold-start priors labelled; no scheduled publish |
| 5 | YouTube private upload then independently verified Meta route | OAuth/entitlement/visibility/read-back/disclosure tests; resumable reconciliation; no callable public-publish timer; fallback export for final posting only |
| 6 | Real aggregate analytics | Cohort/sample gates, observation windows, missingness/uncertainty, no child identities; evidence-driven future strategy within policy |

Storage/hosting work is a prerequisite for live cloud jobs, not postponed until space fills: Neon/Postgres/checkpoints, safe object TTL, reservations, fenced leases and wakeups must be tested alongside Phase 2.

## Spikes and decisions still open

| ID | Exact question / evidence required |
| --- | --- |
| C01 | Can the account run a documented T2V API with no out-of-pocket charge? Check owned HF ZeroGPU only if the account UI enables it; otherwise test self-hosted CogVideoX-2B on Modal Starter/T4. Confirm payment/account eligibility, $30 monthly credit, $30 workspace usage cap plus $0 net spend limit, model license and English-only 6s 480x720/8fps support, API auth, one valid clip, measured cost/latency, and recovery. Compare LTX-2.5 only if CogVideoX quality fails and its 32GB+ GPU/custom license are acceptable. Keep `blocked_provider_unavailable` until it passes. Alibaba is excluded by the owner. |
| C02 | Which exact OpenRouter free writer/prompt-judge/media-judge models pass language/modality/production/zero-price checks? Record model+host terms, quotas, real structured responses and rubric results. No arbitrary free-model routing. |
| C03 | Can the owner actually allocate eligible Oracle resources and Neon region/buckets within free limits? Verify restarts, credentials, object API subset and quotas. |
| C04 | Which cleared English/Hindi voices, alignment engine, fonts and optional music fit CPU/rights limits? Record licences, pronunciation/alignment/assembly results. |
| C05 | Can live VLM plus temporal/audio checks inspect exact outputs with sufficient free quota? Calibrate seed evals and fail closed on unknown coverage. |
| C06 | Can cleanup/reservations survive concurrent render/export and failed deletes while preserving active/unpublished/rights objects? Prove accounting and supported checkpoint pruning. |
| C07 | What private/native handoffs, OAuth review, upload quota/audit and AI disclosure fields actually apply to the owner's YouTube/Meta accounts? Read-back tests before integration. |
| C08 | Which regional calendars and later aggregate cohorts are relevant? Source/region/year/licence; no country inferred from language. |

## Exact next step

The private preview release has an offline editor and Linux image recipe. The [animation evaluation](ANIMATION_EVALUATION.md) defines a 30-second native-motion test for an eligible video provider. Use the [deployment runbook](DEPLOYMENT.md) for the private preview and production launch gates.

Use the [Krea MCP sample](RESEARCH_UPDATE.md#mcp-video-feasibility-2026-11-26) for private technical checks and playback. Keep its sample report separate from fixture runs and draft records. For production **C01**, owned HF ZeroGPU depends on account eligibility; the account screen showed Gradio/Docker locked. The remaining candidate is CogVideoX-2B behind our own Modal Starter/T4 HTTP endpoint. GPU use requires a valid payment method. Verify both workspace and net spend limits, model rights, cost, timing, unattended authentication and recoverable jobs before production use. Alibaba is excluded by the owner.

In parallel development (no runtime human creative step), prepare C02 structured text/scene-prompt evals using public/synthetic fixtures. If C01 fails, Phase 1 can still deliver text plans but the production direct-video path stays blocked. Do not claim end-to-end generation or invent a manual/still workaround.
