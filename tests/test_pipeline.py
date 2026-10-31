from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import request_for

from content_generator.agents.registry import OUTPUTS
from content_generator.models.contracts import ArtifactRef, DraftBundle, SceneReviewBundle, Status
from content_generator.pipeline.runner import Runner
from content_generator.providers.mock import MockProviders
from content_generator.storage.local import CorruptArtifact, LocalStore


def output(store: LocalStore, run_id: object, stage: str) -> ArtifactRef:
    row = store.db.execute(
        "SELECT artifact FROM outputs WHERE run_id=? AND stage=? ORDER BY rowid DESC LIMIT 1",
        (str(run_id), stage),
    ).fetchone()
    assert row is not None
    return ArtifactRef.model_validate_json(row[0])


def video_count(store: LocalStore, run_id: object) -> int:
    return store.db.execute(
        "SELECT count(*) FROM outputs WHERE run_id=? AND stage LIKE 'video:%'", (str(run_id),)
    ).fetchone()[0]


def test_full_graph_is_offline_and_unpublishable(store: LocalStore) -> None:
    request, channel = request_for(store)
    assert Runner(store, request, channel).execute().status == Status.COMPLETE
    for stage, model in OUTPUTS.items():
        store.load(request.run_id, output(store, request.run_id, stage), model)
    drafts = store.load(
        request.run_id, output(store, request.run_id, "draft_scheduler"), DraftBundle
    )
    assert len(drafts.drafts) == 4
    assert all(d.dry_run and not d.publishable for d in drafts.drafts)
    assert all(r.delivery_status == "simulated_not_sent" for r in drafts.reminders)
    assert video_count(store, request.run_id) == 12
    assert not list(store.folder(request.run_id).rglob("*.mp4"))
    events = store.events(request.run_id)
    assert any(e["stage"] == "analytics_strategist" for e in events)
    usage = [e["detail"]["usage"] for e in events if e["detail"]["usage"] is not None]
    assert usage and all(u["cost_usd"] == 0 and u["tokens"] is None for u in usage)


@pytest.mark.parametrize(
    "fixture,status",
    [
        ("unsafe", Status.QUALITY),
        ("uncertain", Status.QUALITY),
        ("no_api", Status.PROVIDER),
        ("quota", Status.QUOTA),
    ],
)
def test_unsafe_uncertain_unavailable_or_quota_never_creates_draft(
    store: LocalStore,
    fixture: str,
    status: Status,
) -> None:
    request, channel = request_for(store, fixture)
    result = Runner(store, request, channel).execute()
    assert result.status == status
    assert not (store.folder(request.run_id) / "drafts").exists()
    if fixture == "unsafe":
        assert video_count(store, request.run_id) == 0
        assert "home address" in next(
            (store.folder(request.run_id) / "stages/content_planner").glob("*.json")
        ).read_text(encoding="utf-8")
    if fixture == "quota":
        assert result.next_action_at is not None
        before = len(store.events(request.run_id))
        assert Runner(store, request, channel).execute().status == Status.QUOTA
        assert len(store.events(request.run_id)) == before


def test_targeted_repair_preserves_other_scenes(store: LocalStore) -> None:
    request, channel = request_for(store, "repair_once")
    assert Runner(store, request, channel).execute().status == Status.COMPLETE
    assert video_count(store, request.run_id) == 13
    reviewed = store.load(
        request.run_id, output(store, request.run_id, "scene_validation"), SceneReviewBundle
    )
    assert sum(c.revision == 1 for c in reviewed.assets.clips) == 1
    assert not reviewed.repair_scene_ids


def test_repair_budget_is_bounded(store: LocalStore) -> None:
    request, channel = request_for(store, "repair_always")
    assert Runner(store, request, channel).execute().status == Status.QUALITY
    assert video_count(store, request.run_id) == 14
    assert not (store.folder(request.run_id) / "drafts").exists()


def test_scene_membership_uses_storyboard_not_id_prefix(
    store: LocalStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    from content_generator.models.contracts import ContentBundle, ResearchBrief
    from content_generator.providers.mock import MockText

    original = MockText.plan

    def opaque_ids(self: MockText, brief: ResearchBrief, instructions: str) -> ContentBundle:
        data = original(self, brief, instructions).model_dump(mode="json")
        number = 0
        for plan in data["plans"]:
            for scene in plan["storyboard"]["scenes"]:
                scene["scene_id"] = f"opaque-{number}"
                number += 1
        return ContentBundle.model_validate(data)

    monkeypatch.setattr(MockText, "plan", opaque_ids)
    request, channel = request_for(store)
    assert Runner(store, request, channel).execute().status == Status.COMPLETE
    drafts = store.load(
        request.run_id, output(store, request.run_id, "draft_scheduler"), DraftBundle
    )
    for draft in drafts.drafts:
        assert len(draft.licence_hashes) == 3
        fixture = json.loads(store.verify(request.run_id, draft.video.file))
        rendered = json.loads(fixture["content"])
        assert len(rendered["data"]["clips"]) == 3


class FailingRenderer:
    def assemble(self, variant_id: str, clips: tuple[ArtifactRef, ...]) -> bytes:
        raise RuntimeError("TEST_SECRET_IN_EXCEPTION")


def test_restart_resumes_graph_without_regenerating_scenes(store: LocalStore) -> None:
    request, channel = request_for(store)
    providers = MockProviders(request, channel)
    providers.renderer = FailingRenderer()
    with pytest.raises(RuntimeError):
        Runner(store, request, channel, providers).execute()
    assert store.get_run(request.run_id).status == Status.FAILED
    assert video_count(store, request.run_id) == 12
    # New store/runner represents a restarted process using persisted graph checkpoints.
    store.close()
    restarted = LocalStore(store.root)
    try:
        assert Runner(restarted, request, channel).execute().status == Status.COMPLETE
        assert video_count(restarted, request.run_id) == 12
        trace = (restarted.folder(request.run_id) / "trace.jsonl").read_text()
        assert "TEST_SECRET_IN_EXCEPTION" not in trace
    finally:
        restarted.close()


def test_corrupt_artifact_is_detected_on_resume(store: LocalStore) -> None:
    request, channel = request_for(store)
    providers = MockProviders(request, channel)
    providers.renderer = FailingRenderer()
    with pytest.raises(RuntimeError):
        Runner(store, request, channel, providers).execute()
    ref = output(store, request.run_id, "asset_generator")
    payload = json.loads(store.verify(request.run_id, ref))
    path = payload["clips"][0]["video"]["file"]["path"]
    store.path(request.run_id, path).write_text("corrupt fixture")
    with pytest.raises(CorruptArtifact):
        Runner(store, request, channel).execute()
    assert store.get_run(request.run_id).status == Status.FAILED


def test_run_lease_and_path_boundary(store: LocalStore) -> None:
    request, _ = request_for(store)
    store.claim(request.run_id)
    with pytest.raises(ValueError, match="active fixture lease"):
        store.claim(request.run_id)
    store.release(request.run_id)
    with pytest.raises(ValueError, match="inside this run"):
        store.path(request.run_id, "../../outside.json")


def test_cli_live_mode_is_rejected(capsys: pytest.CaptureFixture[str]) -> None:
    from content_generator.cli import main

    assert main(["run"]) == 2
    assert "--dry-run only" in capsys.readouterr().err


def test_cli_history_and_resume_freeze(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from content_generator.cli import main

    folder = str(tmp_path / "cli")
    assert main(["run", "--dry-run", "--data-dir", folder]) == 0
    run_id = json.loads(capsys.readouterr().out)["run"]["request"]["run_id"]
    assert main(["list-runs", "--data-dir", folder]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 1
    assert main(["show-run", run_id, "--data-dir", folder]) == 0
    assert json.loads(capsys.readouterr().out)["run"]["status"] == "dry_run_complete"
    assert (
        main(["run", "--dry-run", "--resume", run_id, "--fixture", "unsafe", "--data-dir", folder])
        == 2
    )
    capsys.readouterr()
