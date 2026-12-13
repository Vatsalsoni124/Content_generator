# Private animation evaluation

The demo and test receipts remain in the ignored `.local/animation-test/` directory. The starting source was the existing Krea MCP LTX-2 19B sample. All derivatives are private and permanently unpublishable.

| Cut | Duration | What the test showed |
| --- | ---: | --- |
| Original | 5.04 s | Consistent rabbit, scarf and ball colors. The rabbit stays in its starting pose for most of the clip. The ball rolls near the end. The hop is unclear. |
| Half-speed comparison | 10.08 s | FFmpeg generated a 242-frame, 24 fps preview. Comparing the action frames with the original exposed extra warping around the rabbit's ears and feet. |
| *Rabbit and the Red Ball* | 8.54 s | A gradual push-in, an opening title, warm fades and an original stereo mallet score. The first 3.5 seconds of source run at half speed. The final 37 source frames play at native speed to preserve the ball roll and limit interpolation artifacts. |

FFmpeg decoded all 205 frames of the finished edit. ffprobe confirmed a square-pixel 896×504 H.264 picture at 24 fps and a stereo AAC track lasting within 2 ms of the picture. `rabbit-edit-report.json` records the file hashes and stream details. `rabbit-contact-sheet.jpg` provides sampled frames for comparison. The finishing script and original score are stored alongside the private MP4. The demo improves the presentation of one shot. Character action and continuity across newly generated shots require a separate test.

## Native 30-second test

Generate three 10-second clips through an eligible direct-video API. Keep the camera at rabbit eye level, preserve the soft paper texture and use the same original cream rabbit, teal scarf, red ball, garden path and left-to-right direction. Use a supported continuity reference where available. Evaluate each clip at native speed with `preview-video` before assessing the 30-second sequence. Check source audio separately from this silent preview.

| Shot | Action and continuity to verify |
| --- | --- |
| Establish | The rabbit takes two clear hops into frame from the left and stops beside the ball. End with both the rabbit and the ball fully visible. |
| Follow | Starting in the same pose, the rabbit nudges the ball with a front paw. Follow the rolling ball gently to the right. The rabbit follows with two readable hops, keeping the same scarf and proportions. |
| Resolve | The ball comes to rest by a low grassy edge. The rabbit comes to a stop beside it, settles and looks up. Hold the finished pose long enough to read it. |

Acceptance requires the requested action in the decoded picture, stable limb count and prop appearance, consistent continuity at both cuts, and zero visible safety or rights concerns. Scan opening, contact, peak motion, landing and ending frames. Record actual clip durations, frame rates, model version, settings, quota use, timing, recovery, visual scores and the exact media hashes. A longer file alone does not pass. Production audio, narration and safety need their own automated checks.

## Provider feasibility checked 2026-12-13

- LTX-2.5 Fast documents up to 20 seconds at 720p and 24 fps. Its hosted text-to-video API lists $0.09/s at that setting, or $2.70 for three 10-second clips before retries. It is a quality and duration benchmark with no verified zero-cost hosted entitlement. [Model limits](https://docs.ltx.io/models/ltx-2-5), [pricing](https://docs.ltx.io/pricing).
- Krea MCP draws on the signed-in workspace's compute. Its separately billed developer API requires API credit, and rights vary for some partner models. The prior private free clip does not satisfy the production launch gate. [Krea MCP](https://www.krea.ai/mcp), [API billing and rights](https://www.krea.ai/app/api/pricing).
- Runway Gen-4.5 lists 2–10 second text-to-video clips and requires Standard or higher. MCP uses credits. Free trial availability therefore does not establish access to that model. [Gen-4.5](https://help.runwayml.com/hc/en-us/articles/46974685288467-Creating-with-Gen-4-5), [Runway MCP](https://help.runwayml.com/hc/en-us/articles/51931843164691-Connecting-to-Runway-MCP).

The existing C01 candidate remains the capped self-hosted CogVideoX-2B API. Its shorter native durations require a revised shot count if selected. No fresh video generation or paid request was made during this evaluation. See the [production launch gates](DEPLOYMENT.md#production-launch-gates).
