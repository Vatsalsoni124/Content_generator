# Repository instructions

## Scope and map

Phase 0 is an offline scaffold for adult creators of global kids' videos (ages 4–7; English/Hindi). The revised stack was approved on 2026-10-31. Read docs/TECH_STACK.md and docs/ROADMAP.md before expanding scope. src/content_generator contains models, providers, agents/registry.py, pipeline, storage and cli.py. prompts/ holds canonical versioned instructions; agents/*/AGENT.md documents each role. docs/RESEARCH_UPDATE.md supersedes historical choices.

## Setup and verification

Use Python 3.12 and uv: `uv sync --locked`. Run `uv run content-generator run --dry-run --data-dir .local/demo`; inspect with list-runs/show-run. Run `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`, `uv run pytest` (or make check). Keep local artifacts ignored. Never commit credentials, .env or private data.

## Change rules

Use strict types, Pydantic contracts (extra fields forbidden), pathlib, aware timestamps and provider interfaces. Keep reasoning bounded inside deterministic LangGraph nodes. No feature work without updated documentation; update/add an ADR when architecture changes.

To add a role: define contracts, register stage/dependencies, add a versioned prompt and AGENT.md, connect graph transitions and validate example handoffs/tests. To add a provider: implement its Protocol, verify current API/free/production/licence/modality terms and quotas, document capability/failure behavior and mock its boundaries. Do not invent API fields or silently substitute modalities/models.

## Safety and publication

No child accounts/data, real child faces/voices, cloning, dangerous acts, frightening/sexual/violent material, franchise imitation or coercive engagement. Unknown rights, safety or required modality evidence blocks automatically. Direct video API generation is required; no manual generation or animated-still fallback. Human intervention is only at final posting. No background timer or agent may publicly publish. Fixtures remain simulated and permanently unpublishable.

## Definition of done

Docs, prompts, contracts, examples and callers agree; relevant offline tests, formatting, lint and typing pass; no secrets/network side effects; run history/artifacts remain inspectable; limitations are reported honestly. Preserve user edits and use deliverable-group commits. No live deployment/provider activation is implied by an offline test.

