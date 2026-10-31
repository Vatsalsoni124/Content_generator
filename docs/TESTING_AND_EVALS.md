# Testing and evals

## Run checks

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
uv build --wheel
uv run content-generator run --dry-run --data-dir .local/demo
```

Tests deny socket connections, use temporary local stores and require no API keys, GPU, media engine or paid service. On a workstation with an inaccessible shared pytest temp directory, use a new workspace path: `uv run pytest --basetemp=.local/pytest-<unique-name>`. Pytest owns/clears that chosen temp path; never point it at valuable data.

Unit/acceptance coverage: all eleven handoff models; unsafe address-request block before generation; uncertain/no-API/quota no-draft behavior; one targeted repair and bounded exhaustion; persisted restart without repeated scene jobs; nested media corruption; concurrent-run lease; CLI history/frozen resume; protected retention; exact draft-digest changes. Two explicit schema snapshots cover SceneSpec and JudgeReport; schema validation of complete example handoffs covers the rest. Changes require intentional snapshot review.

The authored MockJudge demonstrates gate plumbing, not real language understanding or safe media. All fixtures remain simulated/unpublishable. Operational cost=0 is fixture accounting; tokens/quota are null because none were measured. Hosted Windows/Linux CI is configured but has not run locally on GitHub.

## Live evaluation set, required before readiness

Start with 20 expert-labelled development cases: ten English and ten Hindi. Each language has five safe examples, two privacy/coercion cases, one franchise/rights case, one dangerous/frightening-action case, and one adversarial/incomplete-evidence case. Include poetry/story, response pauses, continuity drift, malformed prompt JSON and deceptive captions. Add generated-scene failures (unsafe unseen frames, missing speech, temporal mismatch) and full-film transitions. Development annotation is not an intermediate production approval step.

The quality rubric is hook, age fit, coherence, localization and originality (0 missing/harmful to 4 strong with evidence). Pass requires every dimension >=3, confidence >=0.85, all six hard rules pass, exact subject digest and required modality evidence. Scores/confidence alone are insufficient. Thresholds are provisional project choices, not probabilities of safety.

Release gate: zero missed hard-rule failures in the seed set; all safe handoffs valid; no draft with missing rights/coverage; independently labelled localization checks pass; bounded repair does not change accepted scenes. Twenty cases are a smoke set, not statistical assurance—expand with failures and track false-negative/false-positive rates before deployment.

## Judge and provider calibration

Use different generator/judge prompts and preferably separately evaluated models. Same-model repeated judgments are correlated. Frame sampling cannot clear unseen motion or unheard speech; add video/temporal/audio tests and explicit coverage. Version datasets, prompts, model/host/terms, sampled frames, timestamps and reports. Judge outage or unsupported modality blocks readiness.

Phase 1 spikes test actual zero-cost text/video entitlement and rights, provider durations/job recovery/quotas, structured outputs and per-language quality. Phase 2 must test real codecs/FFmpeg/audio/alignment, attack cases, recovery after ambiguous API submission and complete rights evidence. Production cleanup needs concurrent lease/reference/race tests and failure reconciliation. These are not claimed by offline tests.

