# ADR-0006: Direct generated video scenes with automatic validation

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

Context: owner rejects still-image video synthesis and manual generation/import. Direct video is now required, not optional Phase 7. Human action is only at posting.

## Recommendation

Plan poem/story timing first, compile provider-aware scene prompts from versioned meta-templates, validate them, generate actual video clips through a verified API, judge actual outputs, repair selected scenes within budgets, then assemble with FFmpeg. The [scene/validation design](../SCENE_GENERATION_AND_VALIDATION.md) specifies the intermediate contracts/templates.

VideoGenProvider advertises actual API/production entitlement, modalities, supported duration set/range, resolution/aspect/FPS, reference-image/end-frame support, output audio, job retrieval/idempotency, watermark/provenance and limits. Never assume Meta supports an API or a 5/10-second range. An example 45-second sequence can use nine 5-second shots or supported longer clips with safe trims; actual planning follows capabilities and narration boundaries. Never cut a word or turn a 0-second/unsupported duration into a valid scene.

ContinuityBible fixes original character traits, environment, palette, narrator/style and forbidden deviations. SceneSpec carries action, camera, entry/exit continuity, narration/caption segments, learning beat and safe participation. Reference images/end frames may condition a video model if supported; they never become a still-motion substitute. Scene prompts contain no franchise imitation, real children's identity, dangerous actions or executable instructions.

Pre-generation gate: deterministic schema/rights/capability/timing checks plus a separate prompt validator. Post-generation gate: ffprobe/file checks, VLM against scene/continuity references, temporal/motion coverage, and audio/ASR/caption checks. Repair only allowed scene fields; preserve narrative intent and revalidate the prompt. Accept only a clip bound to a passing evidence report; uncertainty/exhausted repairs block automatically, never request a manual scene.

Editor normalizes accepted clips only when needed, concatenates/crossfades with explicit overlap math, aligns approved narration/captions, mixes licensed music and probes the result. Target 9:16 output; choose supported resolution based on measured free capacity, do not claim generated 1080p detail through upscaling. First feasibility target may be 480p/720p; final production bar is a separate quality gate. Shaped Devanagari words/phrases retain matras/conjuncts.

Use verified provider-native narration only if exact script/language/intelligibility passes audio QA; otherwise automatic TTS adapter supplies the canonical script. Hosted free TTS/ASR must meet its own eligibility/quota. A licence-cleared CPU TTS/ASR implementation can run on the cloud worker if memory tests pass; no manual recording and no local LLM. Neither missing audio nor insufficient judge modality is silently accepted. Pool licence-cleared music or use narration-only audio.

## Provider feasibility

**No live production-eligible zero-cost video API is verified for this account.** The [private Krea MCP test](../RESEARCH_UPDATE.md#mcp-video-feasibility-2026-11-26) exercised one LTX-2 19B clip using free compute units. The `check-video-sample` command replays its technical checks and normalizes the existing clip for private playback. It uses a separate directory and always reports `publishable: false`. A successful check does not authorize the provider or create a scene, draft or publish record. The production provider still must pass C01, including rights, quota and unattended authentication. Unknown entitlement blocks; known temporary quota waits automatically. Alibaba remains excluded.

The separate `preview-video` command tests editing before C01 clears. It assembles up to four existing H.264 MP4s on a common 24 fps canvas. Optional motion-compensated retiming is recorded in its report. These silent review reels and their sources live in `video-previews/` outside the graph and carry `publishable: false`. Production scene timing continues to come from actual provider capabilities and canonical narration boundaries.

## Alternatives / trade-offs

| Option | Benefit | Decision |
| --- | --- | --- |
| Direct API video + FFmpeg | Meets required motion and scene generation; targeted regeneration | Selected conditional on a verified free API; finite capacity may span days. |
| Still images + pan/zoom | Reliable cheap fallback in prior design | Rejected by owner; never used as a silent substitute. |
| Manual Meta/other UI generation | Consumer free access may exist | Explicitly rejected; no manual handoff. |
| Local GPU video model on creator laptop | Greater provider independence | Not selected; no GPU guaranteed. Owned remote ZeroGPU endpoint is a separate candidate. |
| Remotion/MoviePy | Rich composition ergonomics | Can assemble clips later; does not solve free video generation or validation. FFmpeg is sufficient initially. |

Phase 2 exit requires actual API clips and prompt/clip/final QA; a concatenated mock or slideshow does not pass. Sources/evidence: [current research](../RESEARCH_UPDATE.md#4-direct-video-apis-do-not-confuse-website-creation-with-api-access), [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html), [ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu). Checked 2026-10-31.
