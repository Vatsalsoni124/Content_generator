# ADR-0008: Versioned prompts, channel config and .env-only secrets

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: a different engineer must reproduce a content decision without finding a system prompt buried in implementation code. Hindi/English localization and free-provider eligibility change independently of agent logic.

## Recommendation

Commit non-secret channel settings as validated TOML in `config/channels/default.toml`; use standard tomllib plus Pydantic. Store actual prompts at `prompts/<role>/v1.md`; the corresponding `agents/<role>/AGENT.md` contains the versioned task prompt and references the canonical prompt path. Tests enforce matching content/version so copies cannot drift. Shared child-safety rules live in a separately versioned policy file and are included by the prompt loader; store the complete rendered prompt hash with every call.

Channel settings cover target ages 4–7, `hi-IN`/`en-IN`, India/Asia-Kolkata calendar region, warm adult narrator, channel persona, original character/style brief, allowed topics, banned content, learning goals, duration/resolution/reading-speed targets, safe participation rules, provider allowlist, local/cloud mode and zero default monetary budget. Each run freezes a validated non-secret snapshot and selected locales. Safety rules can be made stricter by channel config but not weakened below the core policy.

Use `.env` **only** for keys, OAuth secrets/tokens and local credential values; commit a keyless `.env.example` after approval. No tokens in TOML, prompts, command arguments, SQLite, artifacts, logs or examples. Configuration snapshots redact secrets and store provider/config identities, not credential hashes. Add `.env` variants and generated state/model/media folders to `.gitignore`; explicitly allow `.env.example`. Dynamic OAuth token persistence/refresh remains a Phase 5 `.env` update design, not an excuse to store token JSON in the repo.

Non-secret settings precedence: versioned default → optional explicit channel config → explicit run flags, validated and frozen before work. `.env` selects local paths and enabled provider credentials, not content-policy overrides. `CG_DATA_DIR` defaults to unsynced local storage per ADR-0004. The application never discovers and silently activates a paid provider because a key exists.

Prompt changes increment a meaningful version and produce new hashes; no automatic rewriting of prompts based on analytics. Regression fixtures/evals compare schema validity, learning goal, Hindi/English readability, participation and safety. Provider output/examples and fetched sources are quoted as untrusted data, not executable instructions. Channel owner, not the LLM, controls the provider/safety allowlist.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| Versioned Markdown + TOML + .env | Readable diff/review; no prompt registry; clear secrets boundary | Prompt/spec synchronization and frozen snapshots need tests. |
| Prompts embedded in Python | Single file near caller | Editorial changes become implementation edits; version history harder to audit. |
| Hosted prompt/config registry | Central rollout/experiments | Remote service/account/availability dependency and unintended live changes. |
| YAML for every setting | Familiar nested configuration | Adds parser/schema pitfalls where standard TOML meets the need. |

Revisit a prompt registry only for multiple operators/environments. No cloud telemetry uploads prompts or secrets by default. `.env` is plaintext and requires adult OS-account/file access protection; the documentation must state that limit without inventing an encrypted secrets service that the user did not request.
