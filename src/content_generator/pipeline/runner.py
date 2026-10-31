from __future__ import annotations

import os
import time
from collections.abc import Callable
from datetime import timedelta
from typing import TypedDict, TypeVar, cast

from langchain_core.runnables import RunnableConfig, RunnableLambda
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from content_generator.agents.registry import DEPENDENCIES, OUTPUTS
from content_generator.models.contracts import (
    ArtifactRef,
    Asset,
    AssetBundle,
    ChannelConfig,
    ContentBundle,
    Contract,
    DraftBundle,
    LicenceEntry,
    PromptValidationBundle,
    RenderedBundle,
    ResearchBrief,
    ReviewBundle,
    Run,
    RunRequest,
    SceneClip,
    ScenePromptBundle,
    SceneReviewBundle,
    Status,
    StrategyBrief,
    TrendBrief,
    UsageRecord,
    VideoDraft,
    digest,
)
from content_generator.pipeline.safety import QualityBlocked, require_clearance, require_licences
from content_generator.providers.mock import MockProviders, QuotaWait
from content_generator.settings import prompt
from content_generator.storage.local import LocalStore, utcnow

T = TypeVar("T", bound=BaseModel)


class GraphState(TypedDict):
    artifacts: dict[str, str]
    repair_ids: list[str]


class ProviderUnavailable(ValueError):
    pass


class Runner:
    def __init__(
        self,
        store: LocalStore,
        request: RunRequest,
        channel: ChannelConfig,
        providers: MockProviders | None = None,
    ) -> None:
        self.store, self.request, self.channel = store, request, channel
        self.run_id = request.run_id
        self.providers = providers or MockProviders(request, channel)

    def load(self, state: GraphState, stage: str, model: type[T]) -> T:
        ref = ArtifactRef.model_validate_json(state["artifacts"][stage])
        return self.store.load(self.run_id, ref, model)

    def fixture_asset(self, key: str, data: bytes, kind: str) -> Asset:
        ref = self.store.write(
            self.run_id,
            f"artifacts/{key}.json",
            {
                "simulated": True,
                "content": data.decode("utf-8"),
                "not_playable_media": True,
            },
        )
        return Asset.model_validate({"asset_id": key, "kind": kind, "file": ref.model_dump()})

    def trend_scout(self, state: GraphState) -> TrendBrief:
        return self.providers.trends.discover()

    def topic_researcher(self, state: GraphState) -> ResearchBrief:
        return self.providers.text.research(
            self.load(state, "trend_scout", TrendBrief), prompt("topic_researcher")
        )

    def content_planner(self, state: GraphState) -> ContentBundle:
        return self.providers.text.plan(
            self.load(state, "topic_researcher", ResearchBrief), prompt("content_planner")
        )

    def scene_prompt_compiler(self, state: GraphState) -> ScenePromptBundle:
        previous = (
            self.load(state, "scene_prompt_compiler", ScenePromptBundle)
            if "scene_prompt_compiler" in state["artifacts"]
            else None
        )
        return self.providers.text.compile(
            self.load(state, "content_planner", ContentBundle),
            self.providers.video.capabilities(),
            previous,
            tuple(state["repair_ids"]),
            prompt("scene_prompt_compiler"),
        )

    def prompt_validation(self, state: GraphState) -> PromptValidationBundle:
        bundle = self.load(state, "scene_prompt_compiler", ScenePromptBundle)
        report = self.providers.judge.evaluate(
            digest(bundle), "prompt_validation", prompt("prompt_validation")
        )
        return PromptValidationBundle(prompts=bundle, report=report)

    def asset_generator(self, state: GraphState) -> AssetBundle:
        validated = self.load(state, "prompt_validation", PromptValidationBundle)
        require_clearance(validated.report, validated.prompts, frozenset({"prompt"}))
        capabilities = validated.prompts.capabilities
        if not capabilities.api_automatable or not capabilities.free or not capabilities.simulated:
            raise ProviderUnavailable("no eligible simulated direct-video capability")
        clips: list[SceneClip] = []
        for compiled in validated.prompts.prompts:
            key = digest(compiled)
            stage = f"video:{compiled.scene.scene_id}"
            cached = self.store.cached(self.run_id, stage, key)
            if cached:
                clips.append(self.store.load(self.run_id, cached, SceneClip))
                continue
            job = self.providers.video.submit(compiled)
            video = self.fixture_asset(
                key + "-video", self.providers.video.retrieve(job), "scene_fixture"
            )
            narration = self.fixture_asset(
                key + "-audio", self.providers.tts.synthesize(compiled.scene), "narration_fixture"
            )
            self.fixture_asset(
                key + "-alignment",
                self.providers.alignment.align(compiled.scene),
                "narration_fixture",
            )
            licence = LicenceEntry(
                licence_id=key,
                asset_id=video.asset_id,
                source="mock://authored-fixture",
                author="content_generator fixture",
                licence="SIMULATED-NOT-A-PRODUCTION-LICENCE",
                commercial_use=True,
                modification_allowed=True,
                attribution="Fixture only",
                evidence_hash=digest("mock-evidence"),
                checked_at=self.request.created_at,
            )
            clip = SceneClip(
                scene_id=compiled.scene.scene_id,
                revision=compiled.revision,
                job=job,
                video=video,
                narration=narration,
                licence=licence,
            )
            ref = self.store.write(self.run_id, f"jobs/{key}.json", clip)
            self.store.complete(self.run_id, stage, key, ref)
            self.store.event(
                self.run_id, stage, "completed", UsageRecord(stage=stage, elapsed_ms=0)
            )
            clips.append(clip)
        return AssetBundle(prompts=validated.prompts, clips=tuple(clips))

    def scene_validation(self, state: GraphState) -> SceneReviewBundle:
        assets = self.load(state, "asset_generator", AssetBundle)
        reports = {
            clip.scene_id: self.providers.judge.evaluate(
                digest(clip),
                "scene_validation",
                prompt("scene_validation"),
                clip.revision,
                clip.scene_id,
            )
            for clip in assets.clips
        }
        repair = tuple(key for key, report in reports.items() if report.verdict == "repair")
        return SceneReviewBundle(assets=assets, reports=reports, repair_scene_ids=repair)

    def video_editor(self, state: GraphState) -> RenderedBundle:
        review = self.load(state, "scene_validation", SceneReviewBundle)
        movies: dict[str, Asset] = {}
        thumbnails: dict[str, Asset] = {}
        self.providers.music.select()
        for plan in review.assets.prompts.content.plans:
            scene_ids = {scene.scene_id for scene in plan.storyboard.scenes}
            refs = tuple(c.video.file for c in review.assets.clips if c.scene_id in scene_ids)
            movies[plan.variant_id] = self.fixture_asset(
                f"{plan.variant_id}-movie",
                self.providers.renderer.assemble(plan.variant_id, refs),
                "movie_fixture",
            )
            thumbnails[plan.variant_id] = self.fixture_asset(
                f"{plan.variant_id}-thumbnail", b"SIMULATED THUMBNAIL", "thumbnail_fixture"
            )
        return RenderedBundle(review=review, movies=movies, thumbnails=thumbnails)

    def qa_safety_reviewer(self, state: GraphState) -> ReviewBundle:
        rendered = self.load(state, "video_editor", RenderedBundle)
        report = self.providers.judge.evaluate(
            digest(rendered), "qa_safety_reviewer", prompt("qa_safety_reviewer")
        )
        return ReviewBundle(rendered=rendered, report=report)

    def draft_scheduler(self, state: GraphState) -> DraftBundle:
        reviewed = self.load(state, "qa_safety_reviewer", ReviewBundle)
        require_clearance(
            reviewed.report, reviewed.rendered, frozenset({"video", "audio", "temporal"})
        )
        assets = reviewed.rendered.review.assets
        require_licences(tuple(c.licence for c in assets.clips))
        drafts = tuple(
            self.providers.platform.prepare(
                VideoDraft(
                    draft_id=f"{self.run_id}-{p.variant_id}",
                    variant_id=p.variant_id,
                    title=p.title,
                    description="SIMULATED draft. No video generated. Not publishable.",
                    hashtags=("#FixtureOnly",),
                    video=reviewed.rendered.movies[p.variant_id],
                    thumbnail=reviewed.rendered.thumbnails[p.variant_id],
                    qa_hash=digest(reviewed.report),
                    licence_hashes=tuple(
                        digest(c.licence)
                        for c in assets.clips
                        if c.scene_id in {scene.scene_id for scene in p.storyboard.scenes}
                    ),
                    synthetic_disclosure=(
                        "Simulated provenance only; determine real platform fields in Phase 5."
                    ),
                )
            )
            for p in assets.prompts.content.plans
        )
        for draft in drafts:
            self.store.write(self.run_id, f"drafts/{draft.variant_id}/manifest.json", draft)
        return DraftBundle(
            drafts=drafts, reminders=tuple(self.providers.calendar.remind(d) for d in drafts)
        )

    def analytics_strategist(self, state: GraphState) -> StrategyBrief:
        return self.providers.metrics.strategy(
            self.load(state, "draft_scheduler", DraftBundle).drafts
        )

    def check(self, name: str, output: Contract) -> None:
        if isinstance(output, PromptValidationBundle):
            require_clearance(output.report, output.prompts, frozenset({"prompt"}))
        if isinstance(output, SceneReviewBundle):
            for clip in output.assets.clips:
                report = output.reports[clip.scene_id]
                # A repair is permitted only when all hard rules and modalities already clear.
                require_clearance(
                    report, clip, frozenset({"video", "audio", "temporal"}), allow_repair=True
                )
                if (
                    report.verdict == "repair"
                    and clip.revision + 1 >= self.channel.max_scene_attempts
                ):
                    raise QualityBlocked("scene repair budget exhausted")
        if isinstance(output, ReviewBundle):
            require_clearance(
                output.report, output.rendered, frozenset({"video", "audio", "temporal"})
            )

    def node(self, name: str) -> Callable[[GraphState], dict[str, object]]:
        handler = cast(Callable[[GraphState], Contract], getattr(self, name))

        def execute(state: GraphState) -> dict[str, object]:
            key = digest(
                {
                    "inputs": {d: state["artifacts"].get(d) for d in DEPENDENCIES[name]},
                    "repairs": state["repair_ids"] if name == "scene_prompt_compiler" else [],
                    "config": self.request.config_hash,
                    "code": self.request.implementation_hash,
                }
            )
            ref = self.store.cached(self.run_id, name, key)
            if ref:
                output = self.store.load(self.run_id, ref, OUTPUTS[name])
                self.store.event(self.run_id, name, "cached")
            else:
                start = time.monotonic()
                self.store.event(self.run_id, name, "started")
                output = OUTPUTS[name].model_validate(handler(state).model_dump())
                ref = self.store.write(self.run_id, f"stages/{name}/{key}.json", output)
                self.store.complete(self.run_id, name, key, ref)
                self.store.event(
                    self.run_id,
                    name,
                    "completed",
                    UsageRecord(
                        stage=name,
                        elapsed_ms=(time.monotonic() - start) * 1000,
                    ),
                )
            self.check(name, output)
            artifacts = {**state["artifacts"], name: ref.model_dump_json()}
            updates: dict[str, object] = {"artifacts": artifacts}
            if isinstance(output, SceneReviewBundle):
                updates["repair_ids"] = list(output.repair_scene_ids)
            return updates

        return execute

    def execute(self) -> Run:
        run = self.store.get_run(self.run_id)
        if run.status in {Status.COMPLETE, Status.QUALITY, Status.PROVIDER, Status.CAPACITY}:
            return run
        if run.next_action_at and run.next_action_at > utcnow():
            return run
        self.store.claim(self.run_id)
        try:
            self.store.save_run(
                run.model_copy(update={"status": Status.RUNNING, "updated_at": utcnow()})
            )
            # Offline means no implicit hosted tracing, even if the user's shell enabled it.
            os.environ["LANGSMITH_TRACING"] = "false"
            os.environ["LANGCHAIN_TRACING_V2"] = "false"
            checkpoint_path = self.store.root / "checkpoints.sqlite3"
            with SqliteSaver.from_conn_string(str(checkpoint_path)) as saver:
                builder = StateGraph(GraphState)
                names = list(OUTPUTS)
                for name in names:
                    builder.add_node(name, RunnableLambda(self.node(name)))
                builder.add_edge(START, names[0])
                for previous, following in zip(names, names[1:], strict=False):
                    if previous != "scene_validation":
                        builder.add_edge(previous, following)
                builder.add_conditional_edges(
                    "scene_validation",
                    lambda state: (
                        "scene_prompt_compiler" if state["repair_ids"] else "video_editor"
                    ),
                    {
                        "scene_prompt_compiler": "scene_prompt_compiler",
                        "video_editor": "video_editor",
                    },
                )
                builder.add_edge(names[-1], END)
                graph = builder.compile(checkpointer=saver)
                config: RunnableConfig = {
                    "configurable": {"thread_id": str(self.run_id)},
                    "recursion_limit": 60,
                }
                snapshot = graph.get_state(config)
                state = cast(GraphState, snapshot.values)
                if state:
                    for encoded in state["artifacts"].values():
                        ref = ArtifactRef.model_validate_json(encoded)
                        self.store.verify_tree(
                            self.run_id, json_value(self.store.verify(self.run_id, ref))
                        )
                initial: GraphState | None = None if state else {"artifacts": {}, "repair_ids": []}
                graph.invoke(initial, config, durability="sync")
            result = run.model_copy(
                update={
                    "status": Status.COMPLETE,
                    "updated_at": utcnow(),
                    "reason": None,
                    "next_action_at": None,
                }
            )
        except QualityBlocked:
            result = run.model_copy(
                update={
                    "status": Status.QUALITY,
                    "updated_at": utcnow(),
                    "reason": "Automatic safety/quality gate blocked this fixture.",
                }
            )
        except ProviderUnavailable:
            result = run.model_copy(
                update={
                    "status": Status.PROVIDER,
                    "updated_at": utcnow(),
                    "reason": "No eligible direct-video API capability.",
                }
            )
        except QuotaWait:
            result = run.model_copy(
                update={
                    "status": Status.QUOTA,
                    "updated_at": utcnow(),
                    "reason": "Mock quota wait; no request sent.",
                    "next_action_at": utcnow() + timedelta(days=1),
                }
            )
        except Exception as exc:
            # Persist failure category only; exception text may contain external payloads/secrets.
            self.store.event(self.run_id, "run", Status.FAILED.value)
            self.store.save_run(
                run.model_copy(
                    update={
                        "status": Status.FAILED,
                        "updated_at": utcnow(),
                        "reason": type(exc).__name__,
                    }
                )
            )
            raise
        finally:
            self.store.release(self.run_id)
        self.store.event(self.run_id, "run", result.status.value)
        self.store.save_run(result)
        return result


def json_value(data: bytes) -> object:
    import json

    return json.loads(data)
