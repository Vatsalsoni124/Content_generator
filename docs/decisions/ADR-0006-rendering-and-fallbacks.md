# ADR-0006: CPU still-animation rendering as the primary video path

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: there is no verified renewable, zero-cost hosted video API suitable for the default path. UI video credits, noncommercial plans and large GPU models do not solve a CPU-only requirement. Hindi narration and shaped captions must remain first-class.

## Recommendation

Use deterministic scene rendering with FFmpeg/ffprobe/libass, Pillow for still composition/thumbnails, Noto Sans Devanagari for Hindi, and a separately ledgered Latin font. Build actual media only in Phase 2; Phase 0 emits clearly identified mock manifests and fixtures, not pretend MP4s.

Production path:

1. Validate storyboard, script, language, safe participation, asset rights and budgets before generation. Use original non-franchise characters and no real children's faces/voices.
2. Obtain still illustrations from the approved Cloudflare Free/schnell adapter, or a local curated original/CC0 pack. Use a stable original character/design brief and preserve model/seed/provenance. Generate visuals without written text; render text separately.
3. Synthesize scene utterances with local Kokoro adult voices. Evaluate Hindi and English separately. Licence-clear a Piper voice before use; if unavailable, permit explicitly imported licensed adult narration. A manual recording is not an automatic service fallback. Never silently change language or clone a child.
4. Obtain word/phrase timing through faster-whisper CPU INT8 and compare with the known narration text. If word timing/confidence fails, use phrase captions bounded by measured utterance WAV duration. Don't invent uniform word timestamps or accept mistranscriptions as canonical captions. WhisperX alignment is optional and model/licence-specific.
5. Render restrained pan/zoom, cutout motion, transitions, shaped captions and motion text to per-scene files, then concatenate/mix. Stream frames; do not retain an entire 1080p video in memory. Default 1080×1920, 30 fps, H.264/AAC is a project format target; ffprobe checks actual duration/codecs/dimensions/audio.
6. Mix only audited local CC0/original music/SFX at a speech-safe level, otherwise narration alone. Prevent startling sounds, flashing effects and frantic pacing.
7. QA the actual encoded artifact, audio intelligibility, caption timing, coherent educational value, age suitability, originality and complete licence/disclosure manifest. Unknown results block draft eligibility. Keep failed outputs quarantined.

Hindi effects animate a shaped word/phrase or grapheme cluster, never independent Devanagari code points. A build capability check verifies fonts, libass and necessary shaping support. Phase 2 includes visual samples containing matras, conjuncts and mixed Latin plus a native-speaker listening pass. Default English output cannot substitute for failed Hindi quality.

## Alternatives and trade-offs

| Stack | Setup / licences | Animation quality / CPU implications | Decision |
| --- | --- | --- | --- |
| **FFmpeg/libass + Pillow** | One Python app plus media binary; FFmpeg LGPL/GPL depends on build, font/asset licences separate | Efficient scene encoding; ASS styling/timed transforms adequate for initial captions, complex choreography requires care | Primary. Explicit adapter hides command/filter escaping. |
| MoviePy + FFmpeg | Python-native MIT composition; still needs FFmpeg and correct v2 APIs | Readable custom effects, more Python/NumPy frame movement | Alternative if filter construction becomes the dominant complexity. |
| Remotion | Node/React/Chromium plus Python boundary; free commercial eligibility currently up to 3 people | Strong component-based typography/caption animation and preview; browser-render memory/time must be measured | Later alternative when an approved sample requires it; no second runtime now. |
| Manim / Lottie bridge | Additional graphics/runtime dependencies and per-animation licences | Attractive vector scenes; Lottie is not a complete video/audio encoder | Optional specialized scenes, not the assembly backbone. |
| Blender headless | Larger binary, authoring workflow and CPU render time; precise current docs/licence review incomplete | Rich 3D and character animation | Not needed to meet initial motion/video requirements. |
| Hosted/local AI video | Quotas, entitlements/watermarks or substantial GPU needs | Potentially richer character motion, variable output/consistency/safety | Phase 7 only; `VideoGenProvider` cannot become a required dependency. |

## Consequences and revisit triggers

Still animation is a genuine animated video path, but it does not promise full character lip-sync or cinematic AI motion. Its quality depends on an original, varied storyboard and deliberate movement, not repeated stock slides. Repetition QA checks structure and educational purpose as well as hashes; a render template does not by itself satisfy originality.

GPU helps local image/video diffusion and ASR/TTS throughput. The guaranteed baseline uses no diffusion/GPU for the fallback scenes and software encoding. Actual RAM/render time is **UNVERIFIED** until benchmarked; use low-resolution previews and sequential model unloading if memory pressure requires it.

Revisit Remotion after a side-by-side approved bilingual caption sample shows FFmpeg cannot meet the motion bar economically. Revisit AI video only with an eligible, automatable zero-cost option or an explicit paid plug-in budget. Phase 2 exit includes a complete fallback render with network disabled after installation, rights evidence and manual QA.

Evidence checked 2026-10-31: [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html), [FFmpeg legal](https://ffmpeg.org/legal.html), [MoviePy](https://github.com/Zulko/moviepy), [Remotion licence](https://www.remotion.dev/docs/license/pricing), [Kokoro voices](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Noto Devanagari licence](https://raw.githubusercontent.com/google/fonts/main/ofl/notosansdevanagari/OFL.txt). Candidate-specific uncertainties are in the [research log](../RESEARCH_LOG.md).
