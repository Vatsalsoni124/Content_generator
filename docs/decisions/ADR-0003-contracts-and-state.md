# ADR-0003: Typed scene, job, judge and final-publication state

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Pydantic v2 is the single source for versioned JSON hand-offs. Reject extra fields and invalid references, use UTC-aware timestamps, stable concept/variant/scene IDs and immutable hashed artifacts. Freeze model/host/prompt/schema/config versions per attempt. `hi`/`en` do not imply audience geography.

| Role/subgraph | Input | Output |
| --- | --- | --- |
| Trend Scout | RunRequest, ChannelConfig | TrendBrief |
| Topic Researcher | TrendBrief | ResearchBrief |
| Content Planner | ResearchBrief | ContentBundle: poem/story per locale, Script/Storyboard/ContinuityBible |
| Scene Prompt Compiler | ContentBundle, ProviderCapabilities, optional SceneReviewBundle/prior prompts | ScenePromptBundle |
| QA prompt judge | ScenePromptBundle | PromptValidationBundle with JudgeReport |
| Asset Generator | PromptValidationBundle | AssetBundle with SceneClip/GenerationJob/LicenceEntry |
| QA scene judge | AssetBundle | SceneReviewBundle with per-scene JudgeReport |
| Video Editor | SceneReviewBundle | RenderedBundle |
| QA final judge | RenderedBundle | ReviewBundle with JudgeReport |
| Draft/Scheduler | ReviewBundle | DraftBundle with VideoDraft/Reminder |
| Analytics Strategist | DraftBundle | StrategyBrief, never fictional draft views |

The table matches the Phase 0 registry and [PIPELINE.md](../PIPELINE.md). QA gates share JudgeReport rather than separate report types. Examples are in tests/fixtures/handoffs; exact current fields are in models/contracts.py. Bundles include prior typed data and references, never duplicate media bytes. CapacityReservation, asynchronous StepAttempt and expanded media/rights provenance are future production extensions; RetentionRecord currently exists only for a non-destructive policy example.

Validate one poem/story per selected locale, ordered scenes covering narration, positive provider-supported generation durations, and distinct requested clip duration versus final timeline duration. Never change a scene's educational meaning silently to fit a provider limit.

Phase 0 states: pending, running, waiting_quota, blocked_provider_unavailable, blocked_quality, blocked_capacity (reserved), failed, dry_run_complete. Production adds waiting_provider, ready_for_publish, published and per-variant partial status. A missing required sibling is not a complete pair. Technical retry, quota wait and semantic regeneration budgets remain separate.

Approval is **final-posting only**, binding media/captions/metadata/rights/disclosure digest and adult decision/time. QA records are automatic evaluations, not human approvals. No earlier creative approval queue. Any bound change revokes readiness and causes automatic revalidation. Dry-run variants cannot upload/publish. No public-publish graph node exists.

Provider receipts include opaque job/request ID, payload hash, status, known/unknown usage/quota and cost/currency. Reconcile unknown outcomes before resubmit. Signed URLs/secrets are not canonical object identities. Judge output is untrusted data and cannot choose commands, arbitrary paths or provider credentials.

## Alternatives / trade-offs

Pydantic/JSON adds schema evolution work but gives required runtime validation and readable fixtures. Free-form dict/chat hand-offs fail late on job, duration and evidence fields. Dataclasses plus hand parsing duplicate required validation/schema tooling. Protobuf/event-bus contracts add unnecessary compiler/broker scope. No framework supplies child-safety or final approval semantics automatically.
