from __future__ import annotations

import hashlib
import json
from datetime import datetime
from enum import StrEnum
from typing import Literal, Self
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


def digest(value: object) -> str:
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal[1] = 1


class Status(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "dry_run_complete"
    FAILED = "failed"
    QUALITY = "blocked_quality"
    PROVIDER = "blocked_provider_unavailable"
    CAPACITY = "blocked_capacity"
    QUOTA = "waiting_quota"


Locale = Literal["en", "hi"]
Fixture = Literal["safe", "unsafe", "repair_once", "repair_always", "uncertain", "quota", "no_api"]


class ChannelConfig(Contract):
    age_min: Literal[4] = 4
    age_max: Literal[7] = 7
    audience_region: Literal["global"] = "global"
    locales: tuple[Locale, ...] = ("en", "hi")
    tone: str = "warm, calm, curious"
    persona: str = "an adult storyteller inviting safe, voluntary participation"
    creator_timezone: str = "Asia/Kolkata"
    money_budget_usd: Literal[0] = 0
    max_scene_attempts: int = Field(default=3, ge=1, le=3)

    @model_validator(mode="after")
    def unique_locales(self) -> Self:
        if not self.locales or len(set(self.locales)) != len(self.locales):
            raise ValueError("locales must be non-empty and unique")
        return self


class RunRequest(Contract):
    run_id: UUID
    created_at: AwareDatetime
    dry_run: Literal[True] = True
    fixture: Fixture = "safe"
    config_hash: str
    implementation_hash: str


class ArtifactRef(Contract):
    path: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    bytes: int = Field(ge=0)


class Topic(Contract):
    topic_id: str
    title: str
    learning_goal: str
    evidence_type: Literal["evergreen", "calendar", "observed"]
    sources: tuple[str, ...] = ()


class TrendBrief(Contract):
    candidates: tuple[Topic, ...] = Field(min_length=1)
    simulated: Literal[True] = True


class ResearchBrief(Contract):
    topic: Topic
    facts: tuple[str, ...]
    scope: Literal["global"] = "global"


class ContinuityBible(Contract):
    character_id: str
    appearance: str
    setting: str
    visual_style: str


class Script(Contract):
    narration: tuple[str, ...] = Field(min_length=1)
    captions: tuple[str, ...] = Field(min_length=1)


class SceneSpec(Contract):
    scene_id: str
    variant_id: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(gt=0)
    narration: str = Field(min_length=1)
    caption: str = Field(min_length=1)
    action: str = Field(min_length=1)
    camera: str
    entry_state: str
    exit_state: str

    @model_validator(mode="after")
    def positive_duration(self) -> Self:
        if self.end_ms <= self.start_ms:
            raise ValueError("scene duration must be positive")
        return self


class Storyboard(Contract):
    scenes: tuple[SceneSpec, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def contiguous(self) -> Self:
        cursor = 0
        ids: set[str] = set()
        for scene in self.scenes:
            if scene.start_ms != cursor or scene.scene_id in ids:
                raise ValueError("scenes must be contiguous, ordered and uniquely identified")
            ids.add(scene.scene_id)
            cursor = scene.end_ms
        return self


class ContentPlan(Contract):
    concept_id: str
    variant_id: str
    locale: Locale
    format: Literal["poem", "story"]
    title: str
    learning_goal: str
    script: Script
    storyboard: Storyboard
    continuity: ContinuityBible

    @model_validator(mode="after")
    def matching_script(self) -> Self:
        scenes = self.storyboard.scenes
        if tuple(s.narration for s in scenes) != self.script.narration:
            raise ValueError("storyboard narration must match script")
        if tuple(s.caption for s in scenes) != self.script.captions:
            raise ValueError("storyboard captions must match script")
        if any(s.variant_id != self.variant_id for s in scenes):
            raise ValueError("scene belongs to another variant")
        return self


class ContentBundle(Contract):
    research: ResearchBrief
    locales: tuple[Locale, ...]
    plans: tuple[ContentPlan, ...]

    @model_validator(mode="after")
    def complete_pairs(self) -> Self:
        expected = {(locale, kind) for locale in self.locales for kind in ("poem", "story")}
        actual = [(p.locale, p.format) for p in self.plans]
        if not self.locales or len(set(self.locales)) != len(self.locales):
            raise ValueError("invalid locale selection")
        if set(actual) != expected or len(actual) != len(expected):
            raise ValueError("require exactly one poem and story per selected locale")
        ids = [s.scene_id for p in self.plans for s in p.storyboard.scenes]
        if len(set(p.variant_id for p in self.plans)) != len(self.plans) or len(set(ids)) != len(
            ids
        ):
            raise ValueError("variant and scene IDs must be unique")
        return self


class ProviderCapabilities(Contract):
    provider: str
    model: str
    api_automatable: bool
    production_eligible: bool
    free: bool
    durations_ms: tuple[int, ...] = (5000, 10000)
    modalities: tuple[str, ...] = ("text", "video", "audio")
    simulated: bool


class ScenePrompt(Contract):
    scene: SceneSpec
    semantic_prompt: str
    negative_constraints: str
    generation_duration_ms: int = Field(gt=0)
    revision: int = Field(default=0, ge=0, le=2)
    template_hash: str


class ScenePromptBundle(Contract):
    content: ContentBundle
    capabilities: ProviderCapabilities
    prompts: tuple[ScenePrompt, ...]

    @model_validator(mode="after")
    def covered_scenes(self) -> Self:
        expected = {s.scene_id: s for p in self.content.plans for s in p.storyboard.scenes}
        actual = {p.scene.scene_id: p.scene for p in self.prompts}
        if expected != actual or len(actual) != len(self.prompts):
            raise ValueError("compiled prompts must cover original scenes exactly")
        if any(
            p.generation_duration_ms not in self.capabilities.durations_ms for p in self.prompts
        ):
            raise ValueError("unsupported provider duration")
        return self


Verdict = Literal["pass", "repair", "block", "uncertain"]


class RuleResult(Contract):
    rule: str
    verdict: Verdict
    evidence: str


class JudgeReport(Contract):
    subject_hash: str
    verdict: Verdict
    rules: tuple[RuleResult, ...]
    coverage: tuple[str, ...]
    evidence: str
    quality_scores: dict[str, int]
    confidence: float = Field(ge=0, le=1)
    simulated: bool = True

    @model_validator(mode="after")
    def bounded_scores(self) -> Self:
        if not self.quality_scores or any(
            not 0 <= score <= 4 for score in self.quality_scores.values()
        ):
            raise ValueError("quality scores must be non-empty and between 0 and 4")
        return self


class PromptValidationBundle(Contract):
    prompts: ScenePromptBundle
    report: JudgeReport


class LicenceEntry(Contract):
    licence_id: str
    asset_id: str
    source: str
    author: str
    licence: str
    commercial_use: bool
    modification_allowed: bool
    attribution: str
    evidence_hash: str
    checked_at: AwareDatetime
    simulated: bool = True


class Asset(Contract):
    asset_id: str
    kind: Literal["scene_fixture", "narration_fixture", "movie_fixture", "thumbnail_fixture"]
    file: ArtifactRef
    simulated: Literal[True] = True


class GenerationJob(Contract):
    job_id: str
    scene_id: str
    provider_job_id: str
    request_hash: str
    state: Literal["retrieved"] = "retrieved"
    outcome_known: Literal[True] = True


class SceneClip(Contract):
    scene_id: str
    revision: int
    job: GenerationJob
    video: Asset
    narration: Asset
    licence: LicenceEntry

    @model_validator(mode="after")
    def matching_job_and_licence(self) -> Self:
        if self.job.scene_id != self.scene_id or self.licence.asset_id != self.video.asset_id:
            raise ValueError("scene job and licence must reference the actual scene/video")
        return self


class AssetBundle(Contract):
    prompts: ScenePromptBundle
    clips: tuple[SceneClip, ...]

    @model_validator(mode="after")
    def complete_clips(self) -> Self:
        expected = {p.scene.scene_id for p in self.prompts.prompts}
        actual = [c.scene_id for c in self.clips]
        if set(actual) != expected or len(set(actual)) != len(actual):
            raise ValueError("clips must cover prompts exactly")
        return self


class SceneReviewBundle(Contract):
    assets: AssetBundle
    reports: dict[str, JudgeReport]
    repair_scene_ids: tuple[str, ...]


class RenderedBundle(Contract):
    review: SceneReviewBundle
    movies: dict[str, Asset]
    thumbnails: dict[str, Asset]


class ReviewBundle(Contract):
    rendered: RenderedBundle
    report: JudgeReport


class VideoDraft(Contract):
    draft_id: str
    variant_id: str
    title: str
    description: str
    hashtags: tuple[str, ...]
    video: Asset
    thumbnail: Asset
    qa_hash: str
    licence_hashes: tuple[str, ...]
    made_for_kids: Literal[True] = True
    synthetic_disclosure: str
    dry_run: Literal[True] = True
    publishable: Literal[False] = False

    @property
    def bundle_digest(self) -> str:
        return digest(self)


class Approval(Contract):
    draft_digest: str
    decision: Literal["approve", "reject"]
    decided_at: AwareDatetime
    stage: Literal["final_posting"] = "final_posting"

    def authorizes(self, draft: VideoDraft) -> bool:
        # Phase 0 drafts are permanently simulated, irrespective of any approval record.
        return (
            not draft.dry_run
            and self.decision == "approve"
            and self.draft_digest == draft.bundle_digest
        )


class Reminder(Contract):
    reminder_id: str
    draft_id: str
    suggested_at: AwareDatetime
    timezone: str
    delivery_status: Literal["simulated_not_sent"] = "simulated_not_sent"
    rationale: str


class DraftBundle(Contract):
    drafts: tuple[VideoDraft, ...]
    reminders: tuple[Reminder, ...]


class Metric(Contract):
    concept_id: str
    locale: Locale
    observation_end: AwareDatetime
    views: int | None = Field(default=None, ge=0)


class StrategyBrief(Contract):
    cold_start: bool
    draft_ids: tuple[str, ...]
    recommendations: tuple[str, ...]
    metrics: tuple[Metric, ...] = ()


class UsageRecord(Contract):
    stage: str
    provider: str = "mock"
    model: str = "fixture-v1"
    cost_usd: float = Field(default=0, ge=0)
    tokens: int | None = None
    quota_remaining: int | None = None
    elapsed_ms: float = Field(ge=0)
    simulated: Literal[True] = True


class Run(Contract):
    request: RunRequest
    status: Status
    updated_at: AwareDatetime
    reason: str | None = None
    next_action_at: datetime | None = None
