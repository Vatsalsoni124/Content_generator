# ADR-0003: Typed scene, job, judge and final-publication state

Revision 2 · 2026-10-31 · **Proposed — approval pending**

## Recommendation

Pydantic v2 is the single source for versioned JSON hand-offs. Reject extra fields and invalid references, use UTC-aware timestamps, stable concept/variant/scene IDs and immutable hashed artifacts. Freeze model/host/prompt/schema/config versions per attempt. `hi`/`en` do not imply audience geography.

| Role/subgraph | Input | Output |
| --- | --- | --- |
| Trend Scout | RunRequest, ChannelConfig, prior StrategyBrief | TrendBrief: region/global scope, sources, freshness/evidence type |
| Topic Researcher | TrendBrief, ChannelConfig | ResearchBrief: one Topic, facts/sources/cultural constraints |
| Content Planner | ResearchBrief, locales | ContentBundle: poem/story per locale, Script/Storyboard/SceneSpec/ContinuityBible |
| Scene Prompt Compiler | SceneSpec, ContinuityBible, ProviderCapabilities, template | ScenePromptBundle: semantic prompt, supported payload, provenance |
| QA prompt judge | ScenePromptBundle, policy/rubric | PromptValidationReport: rule verdicts/evidence, allowed repair codes |
| Asset Generator | Validated prompts, quota/storage reservations | GenerationJob receipts, then SceneClip/AudioAsset/LicenceEntry |
| QA scene judge | Actual clip, SceneSpec, continuity/audio references | SceneJudgeReport: timestamp/frame/audio evidence, verdict, coverage/confidence |
| Video Editor | AcceptedSceneBundle, narration/captions | RenderedBundle: ordered movie, technical probe, captions/audio provenance |
| QA final judge | RenderedBundle, scene reports, originality history | FinalQAReport bound to actual output digest |
| Draft/Scheduler | Passed FinalQAReport, metadata/rights/disclosures, scheduling policy | DraftBundle: ready_for_publish variants and automated Reminder status |
| Analytics Strategist | DraftBundle, prior published aggregate Metrics | Next StrategyBrief, never fictional draft views |

Additional entities: GenerationJob, ScenePrompt, SceneClip, PromptValidationReport, SceneJudgeReport, ContinuityBible, CapacityReservation, RetentionRecord, StepAttempt and UsageRecord. Bundles reference prior immutable outputs without duplicating media/chat. Full examples/schemas follow after approval; the [scene design](../SCENE_GENERATION_AND_VALIDATION.md) gives the reviewable schema sketch now.

Validate one poem/story per selected locale, ordered scenes covering narration, positive provider-supported generation durations, and distinct requested clip duration versus final timeline duration. Never change a scene's educational meaning silently to fit a provider limit.

Run states: pending, running, waiting_quota, waiting_provider, blocked_provider_unavailable, blocked_quality, blocked_capacity, failed, ready_for_publish, published. Per-variant status exposes partial results; a missing required sibling is not a complete pair. Technical retry, quota wait and semantic regeneration budgets are separate.

Approval is **final-posting only**, binding media/captions/metadata/rights/disclosure digest and adult decision/time. QA records are automatic evaluations, not human approvals. No earlier creative approval queue. Any bound change revokes readiness and causes automatic revalidation. Dry-run variants cannot upload/publish. No public-publish graph node exists.

Provider receipts include opaque job/request ID, payload hash, status, known/unknown usage/quota and cost/currency. Reconcile unknown outcomes before resubmit. Signed URLs/secrets are not canonical object identities. Judge output is untrusted data and cannot choose commands, arbitrary paths or provider credentials.

## Alternatives / trade-offs

Pydantic/JSON adds schema evolution work but gives required runtime validation and readable fixtures. Free-form dict/chat hand-offs fail late on job, duration and evidence fields. Dataclasses plus hand parsing duplicate required validation/schema tooling. Protobuf/event-bus contracts add unnecessary compiler/broker scope. No framework supplies child-safety or final approval semantics automatically.
