# Phase 0 acceptance report

Completed 2026-10-31 after the owner said **“ok stack approved”**. The revised stack and twelve ADRs are accepted. The original local-Ollama/still-animation architecture is superseded. Human involvement remains only at final posting.

## Delivered

All requested documentation, root agent instructions, nine role specifications with ten required sections each, twelve canonical policy/stage prompt files, validated channel TOML, typed contracts, provider Protocols/mocks and a real LangGraph offline workflow. Eleven nodes include QA prompt/scene/final gates. CLI supports dry run, history, inspection, frozen resume and a non-destructive retention example.

SQLite checkpoints/ledger and checksummed local JSON implement offline test persistence. Runs retain request/config snapshots, stage outputs, scene receipts, fixture media, draft manifests and redacted operational traces. Scene repair is bounded and preserves accepted jobs. No actual media engine, cloud service or platform is called.

Python 3.12, uv.lock, Ruff, strict mypy, pytest, Make targets, packaging and Windows/Linux GitHub Actions are configured. Schema snapshots cover SceneSpec/JudgeReport; thirteen complete context/handoff example JSON files are checked against actual models. Agent prompt copies are checked against canonical sources.

## Verification evidence

- Dependency lock check passes; 54 resolved packages. Local runtime: CPython 3.12.6, LangGraph 1.2.19, Pydantic 2.14.2, uv 0.13.6.
- Ruff lint and formatting pass; strict mypy passes for 17 source files.
- Offline pytest acceptance suite: **29 passed**. Socket connections are denied in tests. Coverage includes unsafe prompt blocking, no-API/uncertainty/quota gates, bounded targeted repair, persisted restart without regenerating accepted jobs, nested corruption detection, lease/path boundaries, opaque scene-ID membership, final mock-approval denial, protected retention and documentation/contract consistency.
- Wheel built successfully. An extracted wheel ran from outside the source working directory with its packaged resources: run a0b991dd-dc68-4f63-9785-89c67024d11a, dry_run_complete. Archive has 34 members and excludes credentials/tool/cache folders.
- CLI run/list/show/resume and retention-plan were exercised. Retention only reports fixed example eligibility; no storage was scanned or deleted.

| CLI fixture | Run ID | Distinct stages | Scene jobs | Drafts | Result |
| --- | --- | --- | --- | --- | --- |
| safe | 07196c70-323b-4238-a3b8-b77e8cb94701 | 11 | 12 | 4 | dry_run_complete |
| unsafe | d541c83e-6268-447f-9879-8eeb9af17c8d | 5 | 0 | 0 | blocked_quality |
| repair_once | 19aa606a-d8d4-4a3f-84ba-a22530bd3ca0 | 11 | 13 | 4 | dry_run_complete |
| no_api | 8de9d8d6-2808-44f8-814c-55e4451c2222 | 5 | 0 | 0 | blocked_provider_unavailable |

These ignored local artifacts live under .local/acceptance/runs/<UUID>. Reproduce with the README commands; fresh runs get new UUIDs. Every media artifact is JSON, not MP4. Every draft is permanently simulated and publishable=false. Reminder delivery is simulated_not_sent. Zero cost and null token/quota fields describe mocks, not a measured live service budget.

The unsafe fixture asks for a home address. Its authored judge response blocks privacy at the prompt gate; the deterministic checker verifies that response and stops before video submission. This proves gate wiring, not independent semantic detection or live VLM safety performance.

## Unverified and deliberately outside this phase

Phase 0 exercised no live direct-video generation. A user-provided OpenRouter key passed authentication and was marked free-tier, but the live `/api/v1/videos/models` catalog contained no zero-priced models and did not include the advertised `google/veo-3.1-lite:free` ID. No OpenRouter generation request was submitted and the credential was not saved. The later [Krea MCP feasibility test](RESEARCH_UPDATE.md#mcp-video-feasibility-2026-11-26) produced one private sample. OpenRouter role-specific text/VLM models, actual quotas/output rights, temporal/audio VLM coverage, voice/font/model licences and multilingual quality remain unverified. Oracle allocation, Neon region/object semantics, Postgres recovery, live reservations/deletion/wakeup/reminders and platform OAuth/private/disclosure handoffs are not implemented or tested. Hosted CI has been configured but not run on GitHub; macOS/Linux execution is not claimed by Windows checks.

The five-minute fixture lease has no heartbeat; hard crashes wait for expiry. Completed/blocked resume returns stored status rather than auditing all artifacts. No asynchronous API reconciliation, production cleanup or scheduled notification guarantee is inferred from the offline graph. These limitations are documented rather than hidden behind fake adapters.

## Top five risks

1. **Direct-video feasibility:** no renewable free, commercially eligible API verified; real generation must remain blocked until C01 passes.
2. **Finite free capacity:** model requests, GPU seconds, DB compute, media/egress and host availability may not sustain four variants plus retries/judging.
3. **Judge blind spots:** frame-only VLMs cannot establish temporal/audio safety; confidence/rubric thresholds need multilingual calibration and adversarial testing.
4. **Retention/recovery correctness:** deleting live dependencies or retrying unknown submissions could lose work or duplicate jobs; production reservations, fenced leases and reconciliation are mandatory.
5. **Rights/platform changes:** voice/model/font permissions, child-content rules, disclosure fields, OAuth reviews and native-draft behavior require current account-specific verification before release.

## Exact next step for Phase 1

Run **C01** from [ROADMAP.md](ROADMAP.md): check whether this account can host an owned HF ZeroGPU API; its current Space screen showed Gradio/Docker locked. If unavailable, evaluate an authenticated Modal Starter/T4 API running CogVideoX-2B. GPU use requires a valid payment method, so verify the $30 workspace usage cap and $0 net spend limit before submitting any generation. Record Apache-2.0/model and output rights, English-only prompt scope, 6-second output specs, measured cost/runtime, queue recovery and one sample clip. If quality is insufficient, compare LTX-2.5 with its 32GB+ GPU and custom-license requirements. Alibaba is excluded by the owner. If neither bounded route passes, retain `blocked_provider_unavailable`; no manual scene upload, UI automation, paid default, or animated-still workaround.

Then C02 selects pinned free writer/prompt/media-judge models with English/Hindi structured-output and safety evals. Phase 2 requires actual video, automatic prompt/output/final QA and assembly before any real draft can become ready_for_publish.

## Deliverable commits

- 021e7a5 — accepted stack/ADRs, documentation, nine agent specs and canonical prompts.
- 73fa5d2 — runnable offline scaffold, CLI, contracts, tests, CI and portable line-ending policy.
- The following acceptance-report commit records this evidence and normalizes documentation final newlines. All commits are local; no remote push or deployment was performed.
