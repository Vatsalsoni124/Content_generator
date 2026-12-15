# Content Generator

[![Checks and deployment](https://github.com/Vatsalsoni124/Content_generator/actions/workflows/ci.yml/badge.svg)](https://github.com/Vatsalsoni124/Content_generator/actions/workflows/ci.yml)

An adult-operated system for original animated poems and stories for ages 4–7 worldwide, initially in English and Hindi. The revised stack was approved on **2026-10-31**: Python 3.12, LangGraph, free cloud model APIs, Neon and direct video generation. Human involvement occurs only at final posting.

**Preview release.** The pipeline uses authored examples to produce JSON records, four simulated drafts and simulated reminders. A separate FFmpeg command assembles private MP4 previews. Production generation remains blocked pending provider rights, reliable quota, durable storage and automated media validation.

## Paid video preview

For the separate paid video preview, use Node 24 and run `npm --prefix studio run serve` from the repository root. Open [Generate a clip](http://127.0.0.1:8788/studio.html#generate). Read the [paid preview guide](docs/decisions/ADR-0013-paid-preview.md) before using a token. This optional preview generates a single private clip. The Python pipeline and GitHub simulation never spend credits.

## Run on GitHub

Repository maintainers can open [Run preview](https://github.com/Vatsalsoni124/Content_generator/actions/workflows/preview.yml), select **Run workflow** on `main` and choose a scenario. Use `safe` for a complete run, `repair_once` for targeted recovery or `unsafe` to check the safety block. After the workflow finishes, download the `preview-<number>` artifact for the saved history and stage outputs.

The hosted job accepts fixture names only. Logs and scenario artifacts are public. Keep real videos and credentials outside the repository. See the [deployment runbook](docs/DEPLOYMENT.md) for the release checks and local playback options.

## Animation archive

Open [website/index.html](website/index.html) locally. Both **Open Generator** buttons lead to [Studio](website/studio.html). Choose Canyon or Reef to review a storyboard in English or Hindi. **Load example** copies the selected story into the form. Save a draft in the current tab, download JSON, or follow the hosted preview link. The CLI remains the offline generator.

The static site uses HTML, CSS and JavaScript. To build the local gallery, put the original MP4s under `.local/` as listed in `SAMPLES` in [scripts/prepare_showcase.py](scripts/prepare_showcase.py). With Python 3.12 and FFmpeg including ffprobe and libwebp, run the following from the repository root.

```sh
uv run python scripts/prepare_showcase.py
uv run python -m http.server 8765 --bind 127.0.0.1 --directory website
```

Visit [the local archive](http://127.0.0.1:8765/). Change the sample list to swap sources, titles, accessible descriptions, poster times or the featured opening, then rerun the preparation script. It copies each MP4 unchanged and generates WebP stills and a browser catalog with measured durations and dimensions. Use arrow keys, Home, End, the print thumbnails or a horizontal swipe to select a sample. Press Play to load the video.

On a desktop, move the pointer over the introduction to tilt the layered title and prints. The orange dot marks the pointer position. The ring trails behind it, and outlined buttons move slightly toward it. Click either neighboring film title to switch samples. Touch and reduced-motion users keep standard controls. The [Big Shoulders variable font](website/BigShoulders-OFL.txt) is bundled locally.

The current clips are **private, unpublishable previews**. Keep the generated `website/reels/` directory out of public deployments and source control. A clean checkout without those files offers the sample storyboards instead.

## How it works in plain words

The system chooses a topic, plans a poem and story in each language, and turns their scenes into video prompts. Automatic checks inspect prompts, scenes and the assembled film. Scenes needing repair loop back through the compiler within a fixed attempt limit; accepted scenes are reused. Finally it packages drafts and reminders for the adult's final posting action.

Today labelled examples exercise that workflow without credentials or a GPU. Twelve example scenes represent four variants. Their 5-second durations are fixture capabilities, not a claim about Meta AI.

## Quickstart

Install Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/), then:

```sh
uv sync --locked
uv run content-generator run --dry-run --data-dir .local/demo
uv run content-generator list-runs --data-dir .local/demo
uv run content-generator show-run RUN_ID --data-dir .local/demo
uv run content-generator run --dry-run --resume RUN_ID --data-dir .local/demo
```

Replace RUN_ID with the printed UUID. Dependencies need network access during installation; the pipeline is offline. Python is pinned in .python-version. On this workstation uv was installed at `.tools/uv/bin/uv.exe` (ignored by Git).

Exit codes: **0** complete/read success, **2** invalid input or execution failure, **3** blocked or waiting. Completed runs return their saved status on resume; failed runs use persisted checkpoints. Source, prompts and config are frozen per run; changes require a new run. A hard crash can retain the five-minute fixture lease until expiry.

## Private Krea sample check

With `ffmpeg` and `ffprobe` on PATH, run the technical check against a private sample already retrieved from Krea MCP:

```sh
uv run content-generator check-video-sample .local/mcp-video-feasibility/krea-ltx-rabbit.mp4 --data-dir .local/mcp-video-feasibility
```

This offline check accepts one silent, roughly five-second H.264 MP4 up to 20 MiB. It snapshots the input, decodes both copies, and normalizes to a square-pixel 896×504 canvas without cropping. It records frame counts, duration and file hashes in `video-samples/<UUID>/report.json` under the data directory. Use the normalized clip for private playback tests. It is permanently unpublishable, and technical success does not establish visual quality or safety. The sample directory is separate from fixture runs and draft storage. See the [Krea feasibility results](docs/RESEARCH_UPDATE.md#mcp-video-feasibility-2026-11-26).

## Longer private previews

With FFmpeg and ffprobe on PATH, run the offline editor on the existing Krea clip:

```sh
uv run content-generator preview-video .local/mcp-video-feasibility/krea-ltx-rabbit.mp4 --speed 0.5 --data-dir .local/animation-test
```

Pass up to ten ordered local H.264 MP4s, each 0.5–20.1 seconds, up to 64 MiB and at most 1920 pixels along either axis. The editor rounds cuts on a continuous timeline so ten 5.9-second clips span exactly 59 seconds. `--speed` between 0.5 and 1 enables optional motion-compensated slow motion. The editor pads to 896×504, outputs a 24 fps silent reel, and records source checksums, frame ranges and an output checksum in `video-previews/<UUID>/report.json`. Source audio is omitted. Inspect motion-sensitive shots at native speed when the interpolation distorts edges. All previews are permanently private and unpublishable.

The [animation evaluation](docs/ANIMATION_EVALUATION.md) describes the scored rabbit edit and the next native-generation test. The [deployment runbook](docs/DEPLOYMENT.md) covers the private preview image and the production launch gates.

## Failure examples and verification

```sh
uv run content-generator run --dry-run --fixture unsafe --data-dir .local/demo
uv run content-generator run --dry-run --fixture repair_once --data-dir .local/demo
uv run content-generator run --dry-run --fixture no_api --data-dir .local/demo
uv run content-generator retention-plan --dry-run
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Other fixtures include safe, repair_always, uncertain and quota. Unsafe prompts block before video generation. One repair preserves eleven accepted scenes. Missing API, uncertainty or exhausted repairs produce no drafts. Quota records a retry time. Retention-plan evaluates fixed examples without scanning or deleting storage. `make check` runs equivalent checks where Make is installed. Tests deny networking. GitHub Actions checks Windows, Linux and the installed container before releasing from main.

## Artifacts and settings

`--data-dir` overrides CG_DATA_DIR; otherwise data lives in the user's local application-data directory. Use an explicit workspace path for development. Each `runs/<UUID>/` contains request/config snapshots, state, stage JSON, scene receipts, fixture media JSON, draft manifests and an operational trace. SQLite ledgers/checkpoints sit beside runs/. Mock JSON cannot be uploaded as video.

[Channel TOML](config/channels/default.toml) sets languages, global audience, tone, timezone and maximum three scene attempts. [Canonical prompts](prompts/policy/v1.md) are versioned. [.env.example](.env.example) documents future keys; Phase 0 ignores provider credentials. Keep .env out of Git.

## Read next

- [Approved stack](docs/TECH_STACK.md), [architecture](docs/ARCHITECTURE.md), [pipeline](docs/PIPELINE.md), [data model](docs/DATA_MODEL.md).
- [Providers](docs/PROVIDERS.md), [scene generation](docs/SCENE_GENERATION_AND_VALIDATION.md), [safety](docs/SAFETY_AND_COMPLIANCE.md), [agent specs](agents/scene_prompt_compiler/AGENT.md).
- [Testing](docs/TESTING_AND_EVALS.md), [roadmap](docs/ROADMAP.md), [acceptance report](docs/PHASE_0_REPORT.md).
- [Current research](docs/RESEARCH_UPDATE.md) supersedes the historical choices in [the original survey](docs/RESEARCH_LOG.md).

Production cloud adapters, actual media judges, FFmpeg assembly, automatic cleanup/reminders and platform integrations belong to later phases. Local SQLite/files are test adapters. There is no Ollama, manual scene-upload step, paid default or still-image substitute.
