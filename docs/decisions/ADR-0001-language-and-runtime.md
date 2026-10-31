# ADR-0001: Python runtime and cloud-ready packaging

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Keep CPython 3.12, Pydantic v2 and `src/content_generator`. Use uv/pyproject/lockfile, Ruff, mypy and pytest. Phase 0 installs LangGraph with SQLite test checkpoints; production adds its supported Postgres checkpointer, psycopg, typed HTTP providers and an S3-compatible client. uv.lock records tested versions (LangGraph 1.2.19, Pydantic 2.14.2). No Ollama or local LLM/model-server dependency.

Package the CPU worker as a Linux container/service with FFmpeg/ffprobe/libass and fonts when assembly is implemented. Video generation is a separate verified API; no worker GPU assumed. Local Windows/macOS/Linux development runs offline mocks; managed Postgres/blob storage is the production default. Keep argparse CLI and direct uv commands for PowerShell users without make. CI may use disposable Postgres; ordinary offline dry-run needs no cloud key or Docker.

## Alternatives / trade-offs

| Choice | Benefit | Cost / reason |
| --- | --- | --- |
| **Python** | Requested Pydantic contracts, LangGraph Python, media tooling | Not a JS-only serverless runtime; verify ARM wheels on selected host. |
| TypeScript + LangGraph.js | Native Neon Functions execution; good API ecosystem | Replaces requested Python/Pydantic contracts; not selected solely to fit one host. |
| Go/Rust | Efficient worker binaries | Bridges reduce library reuse without a measured bottleneck. |
| Python latest | Longer future runway | Native wheel compatibility must be established; 3.12 is a conservative initial target, not permanent. |

No second JS runtime just to duplicate a VM timer. If a later PaaS needs a JS scheduler, record it explicitly. A small authenticated FastAPI service may expose cloud health/job/callback endpoints; choose the full final-posting UI only after CLI checks. API-only inference reduces heavy dependencies but does not remove FFmpeg/ASR/TTS memory tests.

Planned checks: locked lint/type/unit, mock graph/resume, CPU/ARM build, dependency support/security review and media binary capability probe. Evidence checked 2026-10-31: [uv](https://docs.astral.sh/uv/concepts/projects/), [LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence), [Neon runtime](https://neon.com/docs/compute/functions/reference/runtime-limits).
