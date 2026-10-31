# Pipeline and handoffs

Source of truth: [registry.py](../src/content_generator/agents/registry.py) and [contracts.py](../src/content_generator/models/contracts.py). Common context is RunRequest + ChannelConfig. Complete schema-valid examples live in tests/fixtures/handoffs/.

| Stage | Input | Output | Owner |
| --- | --- | --- | --- |
| trend_scout | RunRequest + ChannelConfig | TrendBrief | Trend Scout |
| topic_researcher | TrendBrief | ResearchBrief | Topic Researcher |
| content_planner | ResearchBrief | ContentBundle | Content Planner |
| scene_prompt_compiler | ContentBundle + ProviderCapabilities + optional SceneReviewBundle | ScenePromptBundle | Scene Prompt Compiler |
| prompt_validation | ScenePromptBundle | PromptValidationBundle | QA & Safety |
| asset_generator | PromptValidationBundle | AssetBundle | Asset Generator |
| scene_validation | AssetBundle | SceneReviewBundle | QA & Safety |
| video_editor | SceneReviewBundle | RenderedBundle | Video Editor |
| qa_safety_reviewer | RenderedBundle | ReviewBundle | QA & Safety |
| draft_scheduler | ReviewBundle | DraftBundle | Draft & Scheduler |
| analytics_strategist | DraftBundle | StrategyBrief | Analytics & Strategy |

The compiler also loads its prior ScenePromptBundle during repair. First pass has no SceneReviewBundle. QA owns three gates; there are nine role specs and eleven nodes. Future StrategyBrief feeds subsequent runs, not a rewrite of current accepted content.

## Stage behavior

1. Scout distinguishes observed popularity, calendar relevance and evergreen topics; its mock supplies an authored rain-counting evergreen.
2. Research selects one topic with factual claims and a learning objective.
3. Planner produces one poem and story per language: four default variants, each with three 5-second fixture scenes. Script/storyboard text must agree.
4. Compiler produces intermediate semantic video prompts from scene specs, continuity and supported durations.
5. Prompt QA binds a report to the exact bundle. Hard-rule failure stops before generation.
6. Asset generation submits/retrieves scenes through VideoGenProvider, with narration/alignment and licence evidence. Mock bytes are JSON labelled NOT A VIDEO FILE.
7. Scene QA checks each exact SceneClip. Named repair IDs loop to compilation; accepted prompts/clips are reused.
8. Editor assembles each variant and thumbnail through Renderer. Today this writes JSON; future FFmpeg consumes real generated clips.
9. Final QA inspects the assembled result and package evidence.
10. Draft/Scheduler repeats final clearance/rights gates and saves unpublishable fixture manifests and simulated reminders. No notification is sent.
11. Analytics returns a cold-start strategy with empty metrics; drafts have no invented engagement.

## Failures and retry

| Failure | Phase 0 behavior | Required live behavior |
| --- | --- | --- |
| Invalid schema, missing/corrupt artifact | failed; CLI exit 2 | Quarantine; bounded safe schema repair where appropriate |
| Unsafe/unknown rule, low confidence, missing modality | blocked_quality; no draft | Same fail-closed gate |
| Repairable scene quality | Compiler -> prompt QA -> generation -> scene QA | Allowed patch fields only; preserve accepted scenes |
| Three total scene attempts exhausted | blocked_quality | Same; no unlimited retries |
| No eligible API | blocked_provider_unavailable | Capability recheck; no still/manual fallback |
| Quota | waiting_quota + next_action_at; exit 3 | Durable scheduler resumes at verified reset |
| Unhandled mock exception | failed, checkpoint saved, category redacted | Retry by class/deadline; reconcile unknown external outcomes |
| Storage capacity | Status reserved; fixed retention example only | Reserve bytes, cleanup eligible objects, block if protected storage fills |

Revision 0 is attempt one; revisions 1/2 are repairs. Hard-rule failures never enter a quality-repair loop. Mock repair reports retain passing hard rules.

Resume requires unchanged config/source/prompts. Live submit must persist intent/idempotency key, record the job ID, poll with deadlines and reconcile unknown outcomes before resubmission. Phase 0 has no in-flight provider state and does not prove exactly-once live submission.

## Readiness and traces

Success is dry_run_complete, never ready_for_publish. A completed output event means computation finished; its following gate may still block. Run status records the gate outcome. Trace usage is simulated, cost zero, unknown tokens/quota null.

Production ready_for_publish will require actual media QA, rights, disclosures and capacity evidence before final human posting. No timer or analytics recommendation authorizes publication.

