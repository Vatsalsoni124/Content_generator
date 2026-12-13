# Deployment runbook

The hosted preview runs a one-shot CLI job on GitHub Actions. The production worker remains blocked by the launch gates below.

## Hosted preview

Pushes to `main` run the Windows and Linux checks, build the Docker image and test the installed CLI against synthetic MP4s. The deploy job pushes the tested image to `ghcr.io/vatsalsoni124/content_generator` with the full Git commit ID as its tag. Inspect the [checks](https://github.com/Vatsalsoni124/Content_generator/actions/workflows/ci.yml) and wait for the deployment of that commit before dispatching it.

The [Run preview workflow](https://github.com/Vatsalsoni124/Content_generator/actions/workflows/preview.yml) pulls that tag, runs the selected fixture with networking disabled and checks the saved status using a second container. Safe and repaired runs must complete. Unsafe, uncertain, unavailable and quota scenarios must return their corresponding block or wait state. An unexpected status fails the job. Each dispatch starts a new run. Download the public fixture records within seven days. Each runner discards its scratch database after the job.

The deploy job retries a failed registry push twice after 10 and 30 seconds, then checks that the remote manifest is readable. If the job still fails, inspect the failed step and rerun it for a transient error. A dispatch for a missing image fails at pull time. For a code regression, revert the faulty change through Git and let the checks deploy the corrected commit. Private media stays on the operator's machine.

## Private preview release

Use Docker on a Linux host (or Docker Desktop). Building the image requires access to the base image registries, Debian packages and the Python package index. Runtime can operate offline. The image installs the locked Python dependencies and FFmpeg, runs as UID/GID 10001, and contains the bundled prompts and channel config. The build context excludes local videos, run history, Git state and environment files. [Docker build guide for uv](https://docs.astral.sh/uv/guides/integration/docker/)

```sh
docker build -f deploy/preview.Dockerfile -t content-generator-preview:local .
docker volume create content-generator-preview-data
docker run --rm --network none --read-only \
  --mount type=volume,src=content-generator-preview-data,dst=/data \
  content-generator-preview:local run --dry-run
docker run --rm --network none --read-only \
  --mount type=volume,src=content-generator-preview-data,dst=/data \
  content-generator-preview:local list-runs
```

For a media preview, use a fresh, private working directory containing the source MP4s and writable by UID/GID 10001. Mount it at `/data` in place of the named volume and invoke `preview-video /data/first.mp4 /data/second.mp4`. The command prints the video and report paths under the same mount. Keep the directory private and copy out the report, output and source clips for offline playback. Use `show-run RUN_ID` for persisted fixture runs. For a failed update, use the previous image with the associated data snapshot; fixture resume checks its frozen code, prompts and config. GitHub Actions builds and smoke-tests the image with synthetic MP4s and networking disabled at runtime.

## Production worker and storage candidates

Oracle Always Free CPU is the selected worker candidate for Python/LangGraph/FFmpeg. Current A1 limits are 2 OCPU/12 GB; actual home-region capacity, account/card eligibility and reclamation recovery remain unverified. [Oracle, checked 2026-10-31](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm).

Neon will hold durable Postgres state/private objects. Bound connections and polling so DB scale-to-zero remains useful. Verify actual region and S3-compatible operations. [Storage](https://neon.com/docs/storage/overview), [pricing](https://neon.com/pricing).

Render Free sleeps after 15 minutes, has ephemeral files and no free worker/cron. External API/blob traffic can also trigger suspension. It is a preview/control-surface option, not the sole unattended worker. No fake keepalive or paid worker is implied. [Render](https://render.com/docs/free).

## Production launch gates

1. Verify actual Always-Free account allocation; restrict eligible resource sizes and prevent paid spillover.
2. Install a locked release including prompts/config; unprivileged worker, bounded scratch paths, TLS, private objects, least-privilege secrets and authenticated adult UI.
3. Implement Neon repositories/Postgres checkpoints with migrations and startup reconciliation.
4. Add one due-job timer, supervisor and renewable fenced leases. Resume quota waits automatically; no public-publish capability.
5. Implement [retention/reservations](decisions/ADR-0012-retention-and-capacity.md), object deletion reconciliation and scratch limits before media jobs.
6. Prove restart during submit/poll/render, expired URLs, exhausted quotas, protected full storage and delayed reminder delivery; observe actual zero-cost usage.
7. Clear a renewable direct-video provider under C01, verify output rights and spend caps, and automate exact-output prompt, motion, safety, audio and Hindi/English localization gates. Prove the stage submits, resumes, and assembles a playable native multi-shot sequence.
8. Keep jobs and previews private. Require the exact approved bundle and authorized adult action for final posting. Platform OAuth, private upload, and visibility/disclosure readback remain separate release gates.

Current five-minute fixture leases have no heartbeat and cannot protect long live jobs. Retention-plan is a fixed non-destructive example. Service supervision, durable cloud persistence, verified live adapters and platform integration are specified in the [roadmap](ROADMAP.md).
