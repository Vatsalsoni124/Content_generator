# Providers and eligibility

The Python pipeline uses mocks. [Protocols](../src/content_generator/providers/interfaces.py) isolate vendor code. Cloud free models are selected per role, not by arbitrary availability. Studio has an independent [opt-in paid Replicate preview](decisions/ADR-0013-paid-preview.md) with a fixed video model, separate credentials and no publication or pipeline handoff.

| Protocol | Operations | Mock / live direction |
| --- | --- | --- |
| TrendProvider | discover -> TrendBrief | Authored evergreen / lawful official sources |
| LLMProvider | research, plan, compile | MockText / eligible OpenRouter allowlists |
| ImageProvider | reference(SceneSpec) -> bytes | JSON / optional direct-video conditioning only |
| VideoGenProvider | capabilities, submit, retrieve | MockVideo / verified direct-video API |
| TTSProvider | synthesize(SceneSpec) -> bytes | JSON / cleared English+Hindi voices |
| AlignmentProvider | align(SceneSpec) -> bytes | JSON / measured alignment |
| MusicProvider | select -> identifier | No music / optional cleared music |
| JudgeProvider | evaluate(hash, stage, instructions, revision, item_id) | Authored reports / actual evidence access required |
| Renderer | assemble(variant, clip refs) -> bytes | JSON / FFmpeg |
| CalendarProvider | remind(VideoDraft) -> Reminder | simulated_not_sent / authenticated upsert |
| PlatformDraftProvider | prepare(VideoDraft) -> VideoDraft | Local manifest / verified private/export flow |
| MetricsProvider | strategy(drafts) -> StrategyBrief | Empty cold-start metrics / own-channel aggregates |

JudgeProvider currently receives a digest, not actual media. Before live judging it needs read-only access to exact frames, video, audio and timestamps. Job/render/alignment contracts likewise need production media fields. These are minimal scaffold interfaces, not complete vendor payloads.

## Free-tier matrix

Checked 2026-10-31; account entitlements unverified. [Current research](RESEARCH_UPDATE.md) overrides historical choices.

| Capability | Primary candidate | Fallback / boundary |
| --- | --- | --- |
| Text | OpenRouter Free advertises 50 requests/day | Eligible Groq/Gemini after terms/quota/evals; no local Ollama. [Pricing](https://openrouter.ai/pricing), [limits](https://openrouter.ai/docs/api_reference/limits) |
| VLM | Separate free allowlist with verified inputs | Image-only cannot certify temporal/audio coverage; missing judge blocks. [Video inputs](https://openrouter.ai/docs/guides/overview/multimodal/videos) |
| Direct video | Krea MCP with LTX-2 19B produced one private test clip using free compute units. Modal Starter + self-hosted CogVideoX-2B remains the candidate for commercial use within included compute: $30/month compute credits, a valid payment method, and verified spend limits. CogVideoX-2B uses Apache-2.0 weights, with 6s 720×480 output at 8 fps and English prompts. LTX-2.5 is a quality follow-up (32GB+ GPU, custom community license). HF ZeroGPU depends on account eligibility. Alibaba is excluded. | **Commercial use remains blocked**. The Krea test verified submit, status, download and decode. C01 still requires billing limits, rights, unattended auth, sustained quota, automated quality checks and job recovery. OpenRouter's live video catalog had no free SKU. [MCP test results](RESEARCH_UPDATE.md#mcp-video-feasibility-2026-11-26), [Modal](https://modal.com/pricing), [budgets](https://modal.com/docs/guide/budgets), [CogVideoX](https://github.com/zai-org/CogVideo), [LTX](https://docs.ltx.io/models/ltx-2-5/), [ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) |
| NVIDIA-hosted Catalog | Trial API and output terms exclude production | Evaluation only under trial terms; other hosts have separate licences. [Terms](https://assets.ngc.nvidia.com/products/api-catalog/legal/NVIDIA%20API%20Trial%20Terms%20of%20Service.pdf) |
| DB/media | Neon: current 1 GB DB, 100 CU-hours/month, 5 GB objects/project | Supabase 500 MB DB/1 GB objects if needed. [Neon](https://neon.com/pricing), [Supabase](https://supabase.com/pricing) |
| Host | Oracle Always Free CPU candidate, current A1 2 OCPU/12 GB | Actual allocation unverified; Render preview only. [Oracle](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [Render](https://render.com/docs/free) |
| Audio | Voice-specific commercial Hindi/English evaluation; CPU allowed if host fits | Eligible free cloud TTS; silence valid for music only. [Survey](RESEARCH_LOG.md#4-narration--tts) |
| Reminders | Google Calendar after OAuth/quota verification | Durable retry; ICS export alone is not unattended notification. [Quota](https://developers.google.com/workspace/calendar/api/guides/quota) |

## Admission and fallback

Bind provider/model/version, date/evidence, account/region, renewable free quotas, commercial/output/weight/voice terms, modalities, durations, watermarks, recovery and eval version. Reserve the entire variant plus bounded repairs/judging. Unknown price/rights/quota is ineligible.

Eligible same-role primary -> verified compatible free fallback -> known-reset wait/provider block. Never silently use paid credits, trial-restricted output, someone else's demo, UI endpoints, unsupported modalities or weaker QA. No eligible video API means no real generation.

Live adapters require deadlines, bounded backoff, submission idempotency or ambiguous-outcome reconciliation, bounded downloads and short-lived URLs. A lost response never justifies blind resubmission. Paid adapters, if added later, remain outside the default zero-dollar path and need a separate budget decision.
