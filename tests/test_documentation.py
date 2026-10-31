from __future__ import annotations

import json
from pathlib import Path

from content_generator.agents.registry import OUTPUTS
from content_generator.models.contracts import ChannelConfig, RunRequest

ROOT = Path(__file__).resolve().parents[1]
DOCS = (
    "ARCHITECTURE",
    "PIPELINE",
    "TECH_STACK",
    "PROVIDERS",
    "DATA_MODEL",
    "SAFETY_AND_COMPLIANCE",
    "ENGAGEMENT_PLAYBOOK",
    "ANALYTICS_AND_SCHEDULING",
    "PUBLISHING_INTEGRATIONS",
    "TESTING_AND_EVALS",
    "ROADMAP",
    "RESEARCH_LOG",
    "RESEARCH_UPDATE",
    "SCENE_GENERATION_AND_VALIDATION",
    "DEPLOYMENT",
    "PHASE_0_REPORT",
)


def test_required_documents_and_approved_decisions() -> None:
    for relative in ("README.md", "AGENTS.md", "CLAUDE.md", ".env.example"):
        assert (ROOT / relative).read_text(encoding="utf-8").strip()
    for name in DOCS:
        assert len((ROOT / f"docs/{name}.md").read_text(encoding="utf-8")) > 200
    decisions = list((ROOT / "docs/decisions").glob("ADR-*.md"))
    assert len(decisions) == 12
    assert all("Accepted" in path.read_text(encoding="utf-8") for path in decisions)


def test_handoff_examples_match_registry_and_pipeline() -> None:
    folder = ROOT / "tests/fixtures/handoffs"
    pipeline = (ROOT / "docs/PIPELINE.md").read_text(encoding="utf-8")
    for stage, model in OUTPUTS.items():
        example = json.loads((folder / f"{stage}.json").read_text(encoding="utf-8"))
        model.model_validate(example)
        assert f"| {stage} |" in pipeline
        assert f"| {model.__name__} |" in pipeline
    RunRequest.model_validate_json((folder / "request.json").read_text(encoding="utf-8"))
    ChannelConfig.model_validate_json((folder / "channel.json").read_text(encoding="utf-8"))


def test_nine_agent_specs_include_exact_canonical_prompts() -> None:
    shared = (ROOT / "prompts/policy/v1.md").read_text(encoding="utf-8").strip()
    agents = list((ROOT / "agents").glob("*/AGENT.md"))
    assert len(agents) == 9
    for path in agents:
        name = path.parent.name
        spec = path.read_text(encoding="utf-8")
        assert shared in spec
        for number in range(1, 11):
            assert f"## {number}. " in spec
        stages = (
            ("prompt_validation", "scene_validation", name)
            if name == "qa_safety_reviewer"
            else (name,)
        )
        for stage in stages:
            task = (ROOT / f"prompts/{stage}/v1.md").read_text(encoding="utf-8").strip()
            assert task in spec
            assert f"handoffs/{stage}.json" in spec
