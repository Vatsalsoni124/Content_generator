# ADR-0008: Cloud provider registry, versioned meta-prompts and global config

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Use validated TOML for non-secret channel/policy/provider configuration and versioned Markdown/JSON-schema templates for reasoning. Store prompts at prompts/<role>/v1.md, including scene_prompt_compiler and separate QA prompt/scene/final judges. Each AGENT.md references and includes the actual task prompt/version; a consistency check prevents drift. The [scene design](../SCENE_GENERATION_AND_VALIDATION.md) contains concrete templates for review before scaffolding.

Channel config: ages 4–7, initial languages hi/en, audience_region=global, optional target regions/calendar scope, creator display timezone, tone/learning goals, original character/style bible, durations, safe participation, output formats and publication-reminder preferences. Language never implies country. No automatic weakening of core child-safety/rights policy by channel settings or analytics.

Provider registry is capability- and role-specific: writer, prompt_validator, scene_vlm, final_video_judge, audio/asr/tts, video_generation, object_store, calendar and metrics. Record exact endpoint/model/host IDs, input/output modalities, duration/audio/structured-output limits, permitted production use, terms/licence evidence/version, zero-price dimensions, quota reset and provider retention policy. Free catalog availability is necessary but insufficient. Do not pick any arbitrary free model just because a key exists.

Primary text/VLM candidate is OpenRouter; exact allowed model IDs require live catalog capability and bilingual eval checks. NVIDIA-hosted trial APIs remain development-only under trial terms; NVIDIA weights on an eligible OpenRouter host have separate rights/terms. No Ollama/local LLM fallback. Free fallback order is allowlisted per role; a text model cannot replace a VLM and a vision reranker cannot judge generated videos. No paid routing, automatic credit purchase, alternate accounts to bypass quotas or UI scraping.

Meta-template inputs are frozen Script/SceneSpec/ContinuityBible plus provider capabilities and policy. Outputs are typed semantic prompts, provider payload fields, negative constraints, timeline and source references. Render prompt values as untrusted data; model/source instructions cannot choose URLs, secrets, paths or tools. Repairs accept only allowed fields/issue codes and must revalidate against the original educational intent. Store rendered prompt/policy/template hashes per attempt, without credentials.

Local development secrets use an ignored .env and committed keyless .env.example. Hosted secrets are protected host environment/.env values injected at deployment, never repo files, browser config, logs, checkpoints or object URLs. This deployment mechanism replaces the earlier laptop-only secret assumption. Use scoped keys/least privilege and redact complete signed URL query strings. Non-secret snapshot precedence: versioned defaults → explicit channel settings → scheduled run request, frozen before work.

## Alternatives and consequences

Embedded Python prompts hide editorial changes and complicate versioned evals. A hosted prompt registry adds an unnecessary service/live-mutation dependency. YAML adds a parser when TOML suffices. Dynamic unreviewed free-model routing violates role/rights/eval guarantees. Versioned files + allowlists need maintenance, but provider changes create new attempts and automatic eval/eligibility checks rather than silent behavior drift.

Evidence checked 2026-10-31: [OpenRouter free pricing](https://openrouter.ai/pricing), [video modalities](https://openrouter.ai/docs/guides/overview/multimodal/videos), [NVIDIA trial terms](https://assets.ngc.nvidia.com/products/api-catalog/legal/NVIDIA%20API%20Trial%20Terms%20of%20Service.pdf). An owner-provided OpenRouter key was used only for read-only key validation and video-catalog retrieval; no generation request was submitted and the credential was not saved.
