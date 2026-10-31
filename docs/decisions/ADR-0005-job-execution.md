# ADR-0005: Unattended worker, durable jobs and bounded recovery

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

One CPU worker/service executes LangGraph with managed checkpoints and a Postgres job ledger. A host timer/startup recovery drives scheduled runs, quota resets, pending job retrieval, reminders and cleanup. No foreground laptop dependency, manual resume as the normal path, or Redis broker. CLI resume remains an operational/debug tool.

Job lifecycle: reserved → submit_intent → submitted(provider_job_id) → pending → retrieved → validated/failed. Persist intent and reservations before a side effect. Use a provider idempotency key where supported; after timeout/restart reconcile by receipt/idempotency ID before submitting again. A provider without recoverable outcomes cannot claim unattended retry safety; unknown outcomes stay blocked instead of spending duplicates. A graph checkpoint alone cannot solve this.

Use a lease owner token, expiry and heartbeat during active work; only one worker owns a run. Store UTC next_action_at for long API/quota waits, release worker slots, and exit/sleep without busy polling. On boot recover due work automatically, verify manifests and reuse accepted scenes. Short DB transactions, no locks while waiting/rendering. Adaptive polling and coarse idle ticks avoid burning Neon's limited CU-hours; include cleanup, checkpoint writes and reminder queries in the compute budget. No permanent connection/query heartbeat to defeat scale-to-zero.

Transient requests: at most 3 attempts with Retry-After/backoff/jitter and a total deadline. Schema/prompt repair: at most 2 revisions. Scene generation: at most 3 total attempts per scene including the first; final assembly: at most 2 passes. These limits are additionally constrained by run-level token/GPU/seconds/storage/egress reservations. A provider change creates a new version/key and requires new validation. Safety/rights failure is not a network retry; a quota reset is a wait, not a semantic attempt. Judge failure never becomes an automatic pass.

FFmpeg runs as an allowlisted binary with argument arrays, no shell, constrained temp paths, resource limits, progress and timeout/cancellation. Normalize/encode one scene at a time when needed; stream-copy compatible clips. On restart scratch is disposable, not authoritative. Untrusted prompts cannot contain executable filters/commands.

Structured logs/ledger include run/variant/scene/attempt/request IDs, stage/version hashes, timestamps/status/error category, latency, tokens/GPU-time/video-seconds, known/unknown remaining quota and cost even at zero. Do not log credentials, bearer URLs or arbitrary raw provider payloads. Log shipping is local/database summary plus bounded blobs; no mandatory paid tracing.

## Alternatives / trade-offs

Foreground execution remains useful for development but is superseded for unattended deployment. RQ/Celery adds a broker before it is needed. APScheduler alone does not replace checkpoints/job reconciliation. Temporal/Prefect can replace the executor when multi-host durable execution warrants their operating cost. Render Free cannot be assumed to provide this worker: see [hosting ADR](ADR-0011-free-cloud-hosting.md).

Required checks: restart after accepted submission before checkpoint; restart during polling/assembly; duplicate callback; stale lease; quota rollover; signed-link expiry; only failed scene retried; no intermediate human-input edge; no auto-publication.
