# ADR-0009: Automatic prompt, scene and final-output validation

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Deterministic tests use pytest, Pydantic schema/golden fixtures, Ruff and mypy. Default CI/dry-run uses fixed mock text/video/judge/storage providers, no API calls or GPU. Checkpoint/restart behavior is exercised through LangGraph, not a parallel fake runner. SQLite/files are offline test adapters; future disposable Postgres tests must check production SQL/checkpointer contracts. Actual provider tests are opt-in with zero-price entitlement/quota reservations. Phase 0 proves fixture gate plumbing only; live media, calibration, concurrent deletion and asynchronous API recovery checks below remain future acceptance work.

Three automatic gates precede ready_for_publish:

1. **Prompt gate:** schema, provider parameters, positive supported durations, narration/timeline/locale coverage, rights/identity restrictions, non-manipulative participation and source prompt-injection defenses; then a separate LLM evaluates the compiled prompts against the SceneSpec and policy.
2. **Scene gate:** verify actual downloaded MIME/hash/size/duration/FPS/aspect/audio with ffprobe; VLM compares actual video/frames with the intended action/continuity/safety; temporal checks cover transitions/motion; audio/ASR checks actual speech, unsafe/unrequested words, canonical narration and captions. Frame-only vision cannot certify sound or all intervening motion.
3. **Final gate:** inspect the actual assembled film, joins, complete narration, captions, pacing/learning, original value, music/rights/disclosures and all scene evidence. Recheck after any assembly/metadata/asset change; accepted clips alone do not prove the final film passes.

Judge returns typed verdict pass/repair/block/uncertain, per-rule evidence with timestamps/frame/audio references, quality scores, confidence/coverage and bounded issue codes. Malformed/unavailable/low-coverage/uncertain judge output fails closed. Generator and judge use separate prompts and preferably distinct eval-passing models; using one model twice is not independent verification. An opaque high confidence score alone cannot clear a safety rule. No routine human annotation, approval or correction is inserted into production; expert-labelled fixtures and model calibration are development work. The adult decides only at final posting.

## Initial rubric and thresholds

Scores 0–4: 0 harmful/unusable; 1 major failures; 2 repair; 3 pass; 4 strong. Require every dimension >=3 and all hard gates pass: honest hook in first 2–3 seconds; ages 4–7 language/learning; safe voluntary participation; coherence/ending; natural Hindi/English; scene continuity; actual visual/audio clarity; originality. Missing legal/licence/disclosure evidence cannot be cleared by model opinion. These are project heuristics, not platform safe-harbor thresholds or a guarantee against all unsafe content.

Exact script hashes block duplicates. Compare same-language/format script n-grams, storyboard/action/learning structure against the last 50 completed/published variants; initial Jaccard >=0.80 triggers automatic originality repair/block, not a human queue. Cross-language siblings share a concept ID but cannot evade same-locale duplicate checks. Keep compact comparison features under the retention policy; no vector DB needed yet.

Coverage: first/last frames, scheduled samples, scene joins and risk-driven dense samples; record exact examined intervals. Use native video-capable judge or sufficient sequential evidence for motion/continuity claims. If required temporal/audio coverage cannot be met by available free models/budget, block that variant. Do not imply sampling every half-second proves a gap has no unsafe frame. Known failures/uncertainty demand targeted rechecking, not unlimited recursive model debate.

## Required acceptance evidence

- Mock full graph emits correct poem/story/language cardinality, scene receipts/prompts/judge/assembly/draft artifacts, costs and persistent state, with no intermediate human-input edge.
- Unsafe prompt blocks before generation; safe prompt with unsafe/transient actual video or audio blocks before draft. Unknown licence/insufficient modality also blocks.
- Bounded repair changes only failed scene fields, revalidates prompt/output and preserves accepted scene hashes. Exhausted repairs never become pass; quota waits never silently skip a judge.
- Crash after remote acceptance, duplicate callbacks, expired URLs, stale leases and corrupt media recover/reconcile without blindly duplicating side effects.
- Final-publication approval is digest-bound, post-edit changes revoke readiness, mocks cannot upload, and no public publish/schedule capability is callable by graph nodes.
- Retention dry-run preserves active/unpublished/pinned/rights objects; tombstones/delete failures reconcile safely; checkpoints remain resumable when required.
- At least 20 expert-labelled safe/adversarial bilingual cases cover age/violence/fear/unsafe acts, contact/child identity, coercion, franchise/rights, prompt injection, continuity, hidden/transient visual failure, audio mismatch and duplicate templating. Zero missed hard blocks on this finite set is required, not universal safety proof; record false positives and disagreements.

Phase 2 requires prompt/scene/final gates before real draft eligibility; expanded QA cannot be deferred to Phase 3. Alternatives: live-only tests are quota-dependent/flaky; LLM-as-judge alone misses deterministic/media/rights failures; a manual repair queue conflicts with owner requirements; a large hosted eval platform is optional later. [YouTube quality](https://support.google.com/youtube/answer/10774223), [inauthentic content](https://support.google.com/youtube/answer/1311392), checked 2026-10-31.
