# ADR-0001: Python runtime and project tooling

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: a single adult operates this AI/media pipeline on Windows, macOS or Linux with a 16 GB CPU laptop. Most expensive work belongs to inference engines or FFmpeg, not Python bytecode. Phase 0 must run with mocks and no native media dependencies.

## Recommendation

Use CPython 3.12 with a `src/content_generator` package, Pydantic v2, and stdlib argparse, sqlite3, logging, subprocess and tomllib. `python-dotenv` loads a local `.env`; no agent reads it directly. Use uv, `pyproject.toml`, a committed `uv.lock`, Ruff formatting/lint, mypy and pytest. Keep media/inference SDKs in optional dependency groups introduced with their phases. A Makefile delegates to the same direct uv commands documented for PowerShell users without make.

Pin the exact Python patch/dependency resolutions only after approval and verify available wheels. Do not install every research candidate. No Node runtime, web framework, ORM, queue broker, hosted tracing SDK or model SDK is necessary for the initial dry-run.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| Python 3.12 + uv | Shared language for schema, ASR/TTS and media orchestration; lockfile; mature package ecosystem | Python doesn't eliminate FFmpeg/eSpeak native packaging; test those separately in Phase 2. |
| Python latest runtime | New language/runtime improvements and longer future runway | Native AI dependency compatibility must be proven; no benefit needed by this scaffold. |
| TypeScript/Node | Strong schemas/web UI and Remotion composition | Requires Python bridges for several preferred local models; two runtimes before a dashboard is needed. |
| Go or Rust | Efficient standalone CLI/process control | Less direct reuse of Python inference ecosystem; introduces bridges without a measured bottleneck. |
| pip + venv + requirements files | Familiar, little extra tooling | Lock/reproducibility and dev groups need more conventions; acceptable fallback if uv cannot be installed. |

## Consequences and revisit trigger

The core is small and offline once dependencies are installed; model/media setup is separate. uv installation itself requires a lawful initial download. Direct equivalents for planned tasks: `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src`, and `uv run pytest`. These are **planned commands**, not runnable at this checkpoint.

Revisit runtime on dependency compatibility/security changes or loss of upstream support. Choose a second rendering runtime only after a sample demonstrates a real need. Reference: [uv projects](https://docs.astral.sh/uv/concepts/projects/), [Pydantic](https://docs.pydantic.dev/latest/concepts/strict_mode/), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Kokoro](https://github.com/hexgrad/kokoro). Sources checked 2026-10-31.
