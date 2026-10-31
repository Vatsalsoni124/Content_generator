# Free-cloud deployment specification

**Nothing has been deployed.** Phase 0 runs offline on CPU through the CLI. No account/resource has been created.

Oracle Always Free CPU is the selected worker candidate for Python/LangGraph/FFmpeg. Current A1 limits are 2 OCPU/12 GB; actual home-region capacity, account/card eligibility and reclamation recovery remain unverified. [Oracle, checked 2026-10-31](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm).

Neon will hold durable Postgres state/private objects. Bound connections and polling so DB scale-to-zero remains useful. Verify actual region and S3-compatible operations. [Storage](https://neon.com/docs/storage/overview), [pricing](https://neon.com/pricing).

Render Free sleeps after 15 minutes, has ephemeral files and no free worker/cron. External API/blob traffic can also trigger suspension. It is a preview/control-surface option, not the sole unattended worker. No fake keepalive or paid worker is implied. [Render](https://render.com/docs/free).

## Live deployment exit criteria

1. Verify actual Always-Free account allocation; restrict eligible resource sizes and prevent paid spillover.
2. Install a locked release including prompts/config; unprivileged worker, bounded scratch paths, TLS, private objects, least-privilege secrets and authenticated adult UI.
3. Implement Neon repositories/Postgres checkpoints with migrations and startup reconciliation.
4. Add one due-job timer, supervisor and renewable fenced leases. Resume quota waits automatically; no public-publish capability.
5. Implement [retention/reservations](decisions/ADR-0012-retention-and-capacity.md), object deletion reconciliation and scratch limits before media jobs.
6. Prove restart during submit/poll/render, expired URLs, exhausted quotas, protected full storage and delayed reminder delivery; observe actual zero-cost usage.

Current five-minute fixture leases have no heartbeat and cannot protect long live jobs. Retention-plan is a fixed non-destructive example. A deployable service/container manifest follows verified host/media requirements; a web-server wrapper would not make this scaffold a durable Render worker.

