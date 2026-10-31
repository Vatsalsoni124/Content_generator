# Data model

Implemented models: [contracts.py](../src/content_generator/models/contracts.py). Contract uses Pydantic v2, schema_version=1, extra=forbid and frozen top-level assignment. Nested mappings remain ordinary mappings; treat them as immutable and revalidate at boundaries.

| Entity | Fields and constraints |
| --- | --- |
| Run / RunRequest | UUID, aware creation/update times, status, redacted reason, next retry; dry_run=true, fixture, config/source hashes |
| Topic | ID, title, learning goal, evergreen/calendar/observed evidence type, sources |
| ContentPlan | Concept/variant IDs, en/hi locale, poem/story, title, goal, Script, Storyboard, ContinuityBible |
| Script | Nonempty narration/caption tuples equal to storyboard text |
| Storyboard / SceneSpec | Unique contiguous scenes starting at 0, positive duration, variant, action/camera, narration/caption, entry/exit |
| ScenePrompt | SceneSpec, semantic/negative prompts, supported generation duration, revision 0..2, template hash |
| Asset | ID, fixture kind, ArtifactRef, simulated=true; no production video kind |
| GenerationJob | Job/scene/request/provider IDs, retrieved/outcome_known=true for mock |
| LicenceEntry | Asset/source/author/licence, commercial/modification flags, attribution, evidence hash/date, simulated |
| JudgeReport | Subject digest, verdict, rule evidence, coverage, scores 0..4, confidence 0..1, simulated |
| VideoDraft | Variant, metadata, video/thumbnail, QA/licence hashes, made_for_kids=true, disclosure; dry_run=true, publishable=false |
| Approval | Exact draft digest, approve/reject, aware time, final_posting only; never authorizes a mock |
| Reminder | Draft, aware instant + timezone, rationale, simulated_not_sent |
| Metric | Concept/locale, observation_end, nullable views; no viewer identity |
| StrategyBrief | cold_start, draft IDs, recommendations, metrics empty in mock |
| UsageRecord | Provider/model/stage, elapsed time, fixture cost zero, tokens/quota nullable |

ContentBundle requires exactly one poem/story per selected unique locale and unique scene/variant IDs. ScenePromptBundle covers original scenes exactly with supported durations. AssetBundle covers every prompt. SceneClip checks job/scene and licence/video identity. Business gates additionally bind report digests, required hard rules, modalities and score thresholds. Schema validity alone is not clearance.

All handoff containers are named in [PIPELINE.md](PIPELINE.md).

## Offline layout

```text
<data-dir>/
  runs.sqlite3
  checkpoints.sqlite3
  runs/<UUID>/
    request.json
    config.snapshot.json
    state.json
    trace.jsonl
    stages/<stage>/<input-hash>.json
    jobs/<request-hash>.json
    artifacts/...json
    drafts/<variant>/manifest.json
```

ArtifactRef contains relative path, SHA-256 and bytes. LocalStore rejects absolute/traversal paths and verifies nested refs. Writes flush then atomically replace. Output key is (run_id, stage, input_hash); graph thread is run UUID. Source/prompt/config hashes prevent silent instruction changes.

DB/files are not one transaction; orphan files are harmless and output receipts allow reuse before graph transitions commit. state.json/trace.jsonl are mirrors; SQLite is authoritative. Completed runs are not automatically re-audited/pruned.

## Production extensions

Neon adapters need migrations plus entitlement snapshots, asynchronous job states, idempotency/reconciliation receipts, fenced leases, capacity reservations, artifact dependency edges and deletion outbox/tombstones. Add codecs, dimensions, timestamps, voice/model/font IDs and full rights/disclosure manifests before permitting a publishable type.

Final Approval binds media, captions, metadata, rights and disclosure digests; edits invalidate it. Compact evidence remains protected while published material references it. Export/publication receipts release appropriate live references. Do not reinterpret fixture types as real media.

