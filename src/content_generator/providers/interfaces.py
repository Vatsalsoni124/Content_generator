from __future__ import annotations

from typing import Protocol

from content_generator.models.contracts import (
    ArtifactRef,
    ContentBundle,
    GenerationJob,
    JudgeReport,
    ProviderCapabilities,
    Reminder,
    ResearchBrief,
    ScenePrompt,
    ScenePromptBundle,
    SceneSpec,
    StrategyBrief,
    TrendBrief,
    VideoDraft,
)


class TrendProvider(Protocol):
    def discover(self) -> TrendBrief: ...


class LLMProvider(Protocol):
    def research(self, brief: TrendBrief, instructions: str) -> ResearchBrief: ...
    def plan(self, brief: ResearchBrief, instructions: str) -> ContentBundle: ...
    def compile(
        self,
        content: ContentBundle,
        capabilities: ProviderCapabilities,
        previous: ScenePromptBundle | None,
        repair_ids: tuple[str, ...],
        instructions: str,
    ) -> ScenePromptBundle: ...


class ImageProvider(Protocol):
    """Optional reference conditioning only; never a still-video fallback."""

    def reference(self, scene: SceneSpec) -> bytes: ...


class VideoGenProvider(Protocol):
    def capabilities(self) -> ProviderCapabilities: ...
    def submit(self, prompt: ScenePrompt) -> GenerationJob: ...
    def retrieve(self, job: GenerationJob) -> bytes: ...


class TTSProvider(Protocol):
    def synthesize(self, scene: SceneSpec) -> bytes: ...


class AlignmentProvider(Protocol):
    def align(self, scene: SceneSpec) -> bytes: ...


class MusicProvider(Protocol):
    def select(self) -> str: ...


class JudgeProvider(Protocol):
    def evaluate(
        self,
        subject_hash: str,
        stage: str,
        instructions: str,
        revision: int = 0,
        item_id: str = "",
    ) -> JudgeReport: ...


class Renderer(Protocol):
    def assemble(self, variant_id: str, clips: tuple[ArtifactRef, ...]) -> bytes: ...


class CalendarProvider(Protocol):
    def remind(self, draft: VideoDraft) -> Reminder: ...


class PlatformDraftProvider(Protocol):
    """Deliberately no public-publish or scheduled-publication operation."""

    def prepare(self, draft: VideoDraft) -> VideoDraft: ...


class MetricsProvider(Protocol):
    def strategy(self, drafts: tuple[VideoDraft, ...]) -> StrategyBrief: ...
