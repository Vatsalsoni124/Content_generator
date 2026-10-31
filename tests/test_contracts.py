from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from conftest import request_for
from pydantic import ValidationError

from content_generator.models.contracts import (
    Approval,
    ContentBundle,
    JudgeReport,
    SceneSpec,
    digest,
)
from content_generator.pipeline.safety import QualityBlocked, require_clearance
from content_generator.providers.mock import MockJudge, MockText
from content_generator.storage.local import LocalStore
from content_generator.storage.retention import RetentionRecord, eligible


def test_schema_golden_files() -> None:
    for model in (SceneSpec, JudgeReport):
        path = Path(__file__).parent / "fixtures" / f"{model.__name__}.schema.json"
        assert model.model_json_schema() == json.loads(path.read_text(encoding="utf-8"))


def test_handoff_rejects_missing_pair_and_noncontiguous_scene(store: LocalStore) -> None:
    request, channel = request_for(store)
    mock = MockText(request, channel)
    bundle = mock.plan(mock.research(mock.discover(), "fixture"), "fixture")
    data = bundle.model_dump(mode="json")
    data["plans"].pop()
    with pytest.raises(ValidationError, match="poem and story"):
        ContentBundle.model_validate(data)
    scene = bundle.plans[0].storyboard.scenes[0].model_dump()
    scene["end_ms"] = 0
    with pytest.raises(ValidationError):
        SceneSpec.model_validate(scene)


@pytest.mark.parametrize(
    "mutation", ["digest", "coverage", "confidence", "evidence", "rules", "quality"]
)
def test_safety_gate_fails_closed(store: LocalStore, mutation: str) -> None:
    request, _ = request_for(store)
    subject = {"fixture": "safe"}
    report = MockJudge(request).evaluate(digest(subject), "scene_validation", "fixture")
    changes = {
        "digest": {"subject_hash": digest("other subject")},
        "coverage": {"coverage": ("video",)},
        "confidence": {"confidence": 0.2},
        "evidence": {"evidence": ""},
        "rules": {"rules": ()},
        "quality": {"quality_scores": {"hook": 4}},
    }[mutation]
    damaged = JudgeReport.model_validate({**report.model_dump(), **changes})
    with pytest.raises(QualityBlocked):
        require_clearance(damaged, subject, frozenset({"video", "audio", "temporal"}))


@pytest.mark.parametrize(
    "protected", ["active_reference", "unpublished_final", "pinned", "rights_evidence"]
)
def test_retention_keeps_protected_objects(protected: str) -> None:
    now = datetime.now(UTC)
    expired = now - timedelta(days=1)
    ordinary = RetentionRecord(artifact_id="eligible", expires_at=expired)
    held = RetentionRecord.model_validate(
        {"artifact_id": "protected", "expires_at": expired, protected: True}
    )
    future = RetentionRecord(artifact_id="future", expires_at=now + timedelta(days=1))
    assert eligible((ordinary, held, future), now) == ["eligible"]


def test_final_approval_never_authorizes_mock_draft(store: LocalStore) -> None:
    from test_pipeline import output

    from content_generator.models.contracts import DraftBundle
    from content_generator.pipeline.runner import Runner

    request, channel = request_for(store)
    Runner(store, request, channel).execute()
    draft = store.load(
        request.run_id, output(store, request.run_id, "draft_scheduler"), DraftBundle
    ).drafts[0]
    approval = Approval(
        draft_digest=draft.bundle_digest, decision="approve", decided_at=datetime.now(UTC)
    )
    assert not approval.authorizes(draft)
    changed = draft.model_copy(update={"description": "Changed metadata"})
    assert changed.bundle_digest != approval.draft_digest
