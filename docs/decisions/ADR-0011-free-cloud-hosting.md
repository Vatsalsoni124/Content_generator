# ADR-0011: Free cloud worker hosting and deployment boundaries

2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Use an **Oracle Always Free eligible CPU VM as the first worker-host candidate**, with a reproducible Python service/container, FFmpeg, automatic restart and a timer for due work. Durable state/media remain in Neon; local disk is bounded scratch. No local LLM or worker GPU. A separately verified remote video API does generation; the VM handles orchestration, media checks and editing.

The current primary resource page describes A1 allowance equivalent to 2 OCPUs/12 GB RAM, whereas older pages advertise 4/24. Verify the actual tenancy/region entitlement and only provision resources labelled Always Free eligible. Capacity can be unavailable and idle instances reclaimed. Signup/card/account eligibility, provisioning and ARM/Python/media compatibility are **UNVERIFIED**. No paid upgrade, trial-credit dependence or uptime guarantee is built into this recommendation.

## Alternatives / trade-offs

| Option | Advantages | Limits / decision |
| --- | --- | --- |
| **Eligible Oracle VM** | Fits Python, service timer and CPU media work on one host | More deployment/OS operations; allocation/reclamation risks. Best technical free worker candidate, not a verified available resource. |
| Render Free web | Easy Python deployment and TLS/control UI | Sleeps, ephemeral disk, no free worker/cron service. External API/blob traffic can trigger suspension; not the sole unattended render host. |
| Koyeb Free | Easy small web deployment | 512 MB/0.1 vCPU, sleep, no worker service/volumes; does not solve the media worker need. |
| HF ordinary compute Space | Advertised CPU Basic has generous RAM | Current docs require paid plan for ordinary compute creation, with an eligible personal ZeroGPU exception. Not generally free Docker hosting. |
| Neon Functions | Free JS/TS functions/schedules, 2048 MiB runtime | Cannot execute Python application directly; switching the core to LangGraph.js would be a new language/contracts decision. |

Render can host a lightweight final-posting control-plane preview later; that is not evidence of a free background worker. An owned ZeroGPU Space is a video API candidate, not an assumed replacement for the general worker. If VM capacity is unavailable, hosted worker activation blocks; no fake HTTP keepalives, abuse of CI runners, account multiplication or hidden billed service.

## Planned deployment acceptance

The preview release uses GitHub Actions for on-demand fixture runs and GitHub Container Registry for commit-tagged builds. Release checks run the media tools against generated test patterns. Only synthetic fixture records are exposed through the public workflow. The production VM, private objects and durable jobs retain the acceptance criteria below.

Verify account quotas/capacity; restrict provisioning limits; expose only authenticated adult-control/callback routes; keep model/DB/storage secrets server-side; use TLS and scoped credentials. Test clean restart after provider submission, due timer/quota recovery, bounded CPU/RAM/disk usage, ffmpeg build/fonts and private media access. Startup should reconcile jobs/cleanup automatically, not need the owner to resume each run.

An account outage or reclaimed VM can stop progress; persisted jobs survive and resume on a restored/reprovisioned eligible worker. Automatic recovery of application state is not a promise that the cloud will allocate replacement hardware. No host has been provisioned. Phase 0 documents/package-checks deployment; real resource creation follows the deployment step with configured accounts, not this architecture review.

Sources checked 2026-10-31: [Oracle current resources/capacity/reclamation](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [Render Free](https://render.com/docs/free), [Koyeb instances](https://www.koyeb.com/docs/reference/instances), [HF overview](https://huggingface.co/docs/hub/spaces-overview), [Neon runtime](https://neon.com/docs/compute/functions/reference/runtime-limits). See the [research update](../RESEARCH_UPDATE.md) for current quoted allowances and unresolved entitlement checks.
