# ADR-0012: Automatic retention before free capacity is exhausted

2026-10-31 · **Accepted — owner approved 2026-10-31**

Context: media, graph histories and repeated judging can exhaust free DB/blob/disk/egress quotas. Cleanup must be automatic, but age alone cannot prove an artifact is unnecessary.

## Recommendation

Maintain Artifact/RetentionRecord/CapacityReservation metadata in Postgres. Track actual bytes, usage class, created/last-used/expiry times, pinned flag, deletion state and live resume/render/export dependencies. Distinguish historical lineage from a live dependency: a finalized movie can retain provenance for a deleted old clip without pretending that clip is still resumable.

Reserve projected generation/output/scratch/transfer costs **before** accepting a job, including all configured attempts and final validation. Reconcile against actual sizes after retrieval. Relative to each verified account quota: 70% warn, 80% run eligible cleanup, projected 90% stop new admission until headroom returns. These are conservative project thresholds, not vendor behavior. Incomplete/unknown quota telemetry requires a configured conservative cap; unknown is not unlimited.

Capacity classes are separate: DB bytes/compute, blobs, scratch disk, bandwidth/requests, text/VLM tokens/requests and GPU/video seconds. Deleting video does not refund egress/API/GPU compute. Quota-reset waits resume automatically; insufficient protected storage causes blocked_capacity. Never auto-upgrade a plan.

## Initial TTL policy (configurable, automatic)

| Class | Eligible after | Conditions |
| --- | --- | --- |
| Judge frame extracts, previews, temporary samples | 24 hours | Report/evidence summary and source hash saved; no active evaluation/reference |
| Failed/superseded generation attempts | 72 hours | No running job, unknown provider outcome, retry or pin requires them |
| Accepted raw clips/audio/intermediates | 7 days after final validation | Final stored/hash-verified; no pending render/repair/resume/export/live dependency |
| Published final media | 30 days after confirmed publication or durable export | Publication/export receipt stored; no active platform upload, pin or legal hold |
| Completed graph histories | 7 days after published/failed terminal state | Compact terminal summary/prompt versions/usage/rights retained; no active resume required; prune with supported checkpointer operations |
| Debug trace blobs | 14 days | Keep compact run/usage/error summary; no secrets or essential rights evidence |
| Unpublished final drafts, active runs, pinned items | No automatic expiry in default policy | Protect from routine cleanup; block new generation if they consume safe capacity |
| Compact rights/disclosure/final approval/publication evidence | Protected while referenced content is retained/published | Never erase proof just to claim the system has unlimited free space |

TTL expiration is not unconditional deletion. Never delete an object held by a current worker/lease, a required job receipt or an unverified final. A frozen generation is not safely resumable after its dependencies were intentionally expired; mark that historical revision non-resumable and create a new validated revision if needed.

## Reference-safe deletion protocol

1. Select expired, unpinned candidates scoped to the correct project/run namespace; lock records and check live references/leases.
2. Atomically mark eligible candidates delete_pending and prevent new live references without a guarded state transition. Append a deletion intent to the audit/outbox. Do not perform network deletes while holding a DB transaction.
3. Delete by exact bucket/key/version through the object API; already-absent is idempotent. Confirm deletion and then tombstone metadata. If the API fails, retain delete_pending and retry with backoff; do not report reclaimed bytes prematurely.
4. Reconcile unknown deletes, orphan uploads and provider URL expiry on a scheduled sweep/startup. Keep compact lineage/evidence even after media TTL. Do not mutate managed blob metadata tables as a substitute for API deletion.
5. Prune graph threads/history through the installed checkpointer's supported interface at a safe terminal boundary. Hand-written deletion of arbitrary checkpoint rows can corrupt resume/delta state. Verify the selected library's pruning semantics.

A concurrent downloader/render/GC race must not resurrect a deleted reference or remove an in-use object. A final download does not need to pin forever, but its short lease protects the transfer. Never recursively delete a computed workspace/scratch path outside a validated run namespace. No real deletion has occurred in this phase.

Postgres DELETE may free reusable pages without reducing allocated/quota-reported disk immediately. Use normal maintenance and actual provider telemetry, never destructive VACUUM FULL or schema deletion in a routine request. Snapshot/history/branch retention can also retain storage after logical deletion; validate capacity recovery against the specific provider. Use one production branch initially, not 100 branches to multiply free quotas.

## Alternatives / consequences

Delete-everything-at-100% can fail when the DB becomes read-only and loses important outputs. Keep-everything-forever violates finite free storage. Provider lifecycle rules alone cannot see live graph dependencies. Application TTL plus protected classes and supported lifecycle/delete APIs is selected. If protected records/media eventually fill the allowance, automatic admission stops rather than silently deleting an unpublished draft or its rights proof.

Acceptance: dry-run inventory and projected reservations; expired unreferenced files removed; active/pinned/unpublished/rights objects survive; concurrent rendering/export safe; failed network deletes retry; accounting reconciles actual bytes; terminal history pruning leaves current graph resumable. Sources checked 2026-10-31: [Neon storage](https://neon.com/docs/storage/overview), [Neon pricing](https://neon.com/pricing), [LangGraph checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers).
