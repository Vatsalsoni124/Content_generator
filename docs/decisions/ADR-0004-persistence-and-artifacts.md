# ADR-0004: Neon Postgres and private object storage

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

Context: free cloud execution makes local SQLite and worker disk unsuitable as production authority. Database records and large video objects need different storage and cleanup policies.

## Recommendation

Use **Neon Postgres** for run/domain state, graph checkpoints, jobs/leases, usage, rights, reminders and retention metadata; **private Neon Object Storage** for videos/audio/captions/reports. Use psycopg and ordered SQL migrations, plus LangGraph's supported Postgres checkpointer. No ORM/vector DB needed initially. Use an S3 client behind ObjectStore; Neon implements a subset, not every AWS feature.

Current pricing lists 1 GB DB / 100 CU-hours per project monthly and 5 GB objects. Supabase Free is a strong alternative with integrated auth/RLS/storage but currently smaller 500 MB DB / 1 GB blobs. Actual project region, egress/requests, auth and backup/restore allowances must be checked. Prefer this current evidence over old DB-only/0.5 GB Neon descriptions. No videos as SQL blobs; graph stores references/digests and bounded reports only.

Object layout: runs/<run_id>/variants/<variant_id>/scenes/<scene_id>/attempts/<attempt_id>/<artifact>; finals/<variant_id>/<revision>/; evidence/<licence_id>/. UUID-like validated IDs and immutable object keys prevent collisions. Each row records bucket/key/hash/MIME/bytes, revision/retention class and live-versus-historical dependency references. URLs are generated short-lived for judges/final download; no public bucket or permanent bearer URL. Worker disk is scratch only.

Upload temporary object → verify stored bytes/hash → commit manifest/domain state → advance graph. Blob and SQL/checkpoint writes are not one atomic transaction: a durable intent/outbox and reconciliation handle orphan objects, completed uploads with missing graph progress, and failed deletes. Checksum validation precedes reuse; stale provider download URLs are retrieved/reconciled automatically. Delete bookkeeping alone does not delete storage objects.

Use TLS, a dedicated application role, least-privilege storage credentials, tiny connection pools, deployment-time migrations and startup compatibility checks. Browser gets neither DB connection strings nor storage/service secrets. Check Neon pooler versus direct connection/checkpointer behavior before activation; do not implement a custom checkpointer without a demonstrated need. Backups/export must cover both DB and objects; a short free restore window is not an archival strategy.

Offline scaffold uses SQLite/checkpoint and filesystem fixture adapters for deterministic mocks only; no deployed mode exists yet. Postgres-specific migrations/recovery must be checked against disposable Postgres in CI and a test Neon project before live use. Those tests/adapters are not implemented in Phase 0.

## Alternatives and trade-offs

| Option | Benefit | Why not default |
| --- | --- | --- |
| **Neon DB + private objects** | Larger currently documented free DB/media capacity; standard Postgres/S3 APIs | New backend entitlement/region and S3 subset need verification; finite compute/egress. |
| Supabase | Mature integrated auth/RLS/Storage/cron | Smaller current file quota; viable if account capabilities/operations prove better. |
| Neon + separate blob vendor | Independent provider choices | More accounts, policies and transfer paths when integrated storage now exists. |
| SQLite/local media | Simple offline fixture path | Worker restart/reclaim/ephemeral disk cannot be production authority. |

Cleanup/capacity: [ADR-0012](ADR-0012-retention-and-capacity.md). Sources checked 2026-10-31: [Neon pricing](https://neon.com/pricing), [storage](https://neon.com/docs/storage/overview), [S3/Python support](https://neon.com/object-storage), [Supabase pricing](https://supabase.com/pricing).
