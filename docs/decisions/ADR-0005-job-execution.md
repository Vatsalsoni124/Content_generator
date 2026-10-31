# ADR-0005: One foreground executor with explicit resume

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: long video renders must survive application restarts without installing Redis, a server scheduler or a distributed worker system. A laptop cannot guarantee work continues while asleep or powered off.

## Recommendation

Run one foreground CLI process with a persisted run lease; resource-heavy stages are serial. FFmpeg is a child process with an argument list (`shell=False`), explicit executable, bounded paths, timeout, progress capture and cancellation. LLMs return scene instructions, never executable filter strings or shell commands. Keep SQLite transactions short; never hold one during a render/provider request. A dashboard later enqueues local work but does not run heavy jobs in HTTP request handlers.

Run/stage/item identity plus canonical input, prompt, config, provider/model and implementation versions form an idempotency key. Persist `StepAttempt` before work; successful output is reusable only after schema/hash validation. A process crash leaves running attempts stale; the next explicit resume reconciles the lease and artifacts before retrying. Use a lease owner token, process identity/host and expiry; do not steal an active local process merely because its stage is slow. Renew between steps and during long render progress. One run writer per data directory is the initial rule.

Retries: transient network/service errors get at most three attempts with jitter, `Retry-After` and a bounded total wait; exhausted daily quota pauses/fails with the reset time, never busy-loops. Invalid output gets at most one schema repair attempt before failure. Rights/safety blocks, credential/permission errors and invalid configurations are not transient retries. Provider changes produce a new attempt/key and invalidate dependent artifacts.

Remote timeout after request acceptance is `outcome_unknown`. Record provider request/upload session IDs and reconcile if supported. Do not promise exactly-once external generation, upload or reminder creation. A provider without reconciliation can require operator action rather than blindly repeating a side effect. Phase 0 mocks test this boundary without network calls.

Persist per-attempt run/stage/item/request IDs, start/end times, elapsed milliseconds, status/error category, provider/model/prompt/config versions, usage units, quota known/unknown and cost/currency. JSONL trace is redacted and correlated to these rows. Default zero budget rejects a paid call before sending it; downloaded local compute records monetary API cost zero with real elapsed usage, not invented token counts.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| Foreground serial executor | Fewest dependencies, clear failure/restart model, predictable RAM | Creator must keep process/laptop awake; restart/resume is explicit. |
| SQLite-backed worker daemon | Dashboard can submit durable jobs; continuous reminder polling | Additional process lifecycle, locking and startup management. Add when dashboard needs it. |
| RQ/Celery + Redis | Multiple workers, mature broker machinery | Broker service, retries and operating complexity exceed single-user need. |
| APScheduler alone | Time-triggered tasks | Not a substitute for stage checkpoints or side-effect idempotency; scheduling is Phase 4. |
| Temporal/Prefect | Rich durable/distributed execution | Service/framework burden; reconsider with [ADR-0002](ADR-0002-workflow-and-agent-boundaries.md). |

Phase 0 acceptance must demonstrate restart/resume, intact completed-artifact reuse, failure visibility, no safety-bypass retry and no duplicate local draft/reminder IDs. Live process kill/media timeout behavior is additionally tested before real rendering in Phase 2. This is an application design, not a claim that a foreground process runs while the laptop is asleep.
