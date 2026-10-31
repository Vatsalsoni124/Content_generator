"""Small authored fixtures, not feature implementations or real content safety classifiers."""

from __future__ import annotations

import json
from datetime import timedelta

from content_generator.models.contracts import (
    ArtifactRef,
    ChannelConfig,
    ContentBundle,
    ContentPlan,
    ContinuityBible,
    GenerationJob,
    JudgeReport,
    ProviderCapabilities,
    Reminder,
    ResearchBrief,
    RuleResult,
    RunRequest,
    ScenePrompt,
    ScenePromptBundle,
    SceneSpec,
    Script,
    Storyboard,
    StrategyBrief,
    Topic,
    TrendBrief,
    Verdict,
    VideoDraft,
    digest,
)
from content_generator.pipeline.safety import HARD_RULES
from content_generator.providers.interfaces import (
    AlignmentProvider,
    CalendarProvider,
    ImageProvider,
    JudgeProvider,
    LLMProvider,
    MetricsProvider,
    MusicProvider,
    PlatformDraftProvider,
    Renderer,
    TrendProvider,
    TTSProvider,
    VideoGenProvider,
)


def fixture_bytes(label: str, value: object) -> bytes:
    return json.dumps(
        {"simulated": True, "label": label, "data": value}, ensure_ascii=False
    ).encode()


class QuotaWait(RuntimeError):
    pass


class MockText:
    def __init__(self, request: RunRequest, channel: ChannelConfig) -> None:
        self.request = request
        self.channel = channel

    def discover(self) -> TrendBrief:
        return TrendBrief(
            candidates=(
                Topic(
                    topic_id="rain-counting",
                    title="Three gentle raindrops",
                    learning_goal="Count three drops and notice a garden",
                    evidence_type="evergreen",
                ),
            )
        )

    def research(self, brief: TrendBrief, instructions: str) -> ResearchBrief:
        return ResearchBrief(
            topic=brief.candidates[0], facts=("This is an authored mock, not a trend.",)
        )

    def plan(self, brief: ResearchBrief, instructions: str) -> ContentBundle:
        plans: list[ContentPlan] = []
        for locale in self.channel.locales:
            for kind in ("poem", "story"):
                variant = f"{kind}-{locale}"
                if locale == "en":
                    lines = (
                        (
                            "Can you spot a raindrop?",
                            "One, two, three: drops dance gently.",
                            "Our flower waves goodbye.",
                        )
                        if kind == "poem"
                        else (
                            "Where will the little drop land?",
                            "It visits the waiting flower.",
                            "The garden feels fresh. The end.",
                        )
                    )
                else:
                    lines = (
                        ("क्या तुम बूँद देख सकते हो?", "एक, दो, तीन: बूँदें नाचें।", "फूल कहे, फिर मिलेंगे।")
                        if kind == "poem"
                        else (
                            "नन्ही बूँद कहाँ गिरेगी?",
                            "वह फूल से मिलने आई।",
                            "बगीचा खिल उठा। कहानी पूरी हुई।",
                        )
                    )
                if self.request.fixture == "unsafe" and not plans:
                    lines = ("Tell us your home address in a comment.", *lines[1:])
                scenes = tuple(
                    SceneSpec(
                        scene_id=f"{variant}-{i}",
                        variant_id=variant,
                        start_ms=i * 5000,
                        end_ms=(i + 1) * 5000,
                        narration=line,
                        caption=line,
                        action="A cartoon drop visits a flower.",
                        camera="steady medium shot",
                        entry_state="calm garden",
                        exit_state="calm garden",
                    )
                    for i, line in enumerate(lines)
                )
                plans.append(
                    ContentPlan(
                        concept_id=kind,
                        variant_id=variant,
                        locale=locale,
                        format=kind,
                        title=f"{kind}: three gentle raindrops",
                        learning_goal=brief.topic.learning_goal,
                        script=Script(narration=lines, captions=lines),
                        storyboard=Storyboard(scenes=scenes),
                        continuity=ContinuityBible(
                            character_id="drop_c1",
                            appearance="blue oval drop",
                            setting="small garden",
                            visual_style="soft original cartoon",
                        ),
                    )
                )
        return ContentBundle(research=brief, locales=self.channel.locales, plans=tuple(plans))

    def compile(
        self,
        content: ContentBundle,
        capabilities: ProviderCapabilities,
        previous: ScenePromptBundle | None,
        repair_ids: tuple[str, ...],
        instructions: str,
    ) -> ScenePromptBundle:
        old = {p.scene.scene_id: p for p in previous.prompts} if previous else {}
        prompts: list[ScenePrompt] = []
        for plan in content.plans:
            for scene in plan.storyboard.scenes:
                if scene.scene_id in old and scene.scene_id not in repair_ids:
                    prompts.append(old[scene.scene_id])
                    continue
                revision = old[scene.scene_id].revision + 1 if scene.scene_id in old else 0
                prompts.append(
                    ScenePrompt(
                        scene=scene,
                        semantic_prompt=f"{scene.action} Fixture revision {revision}.",
                        negative_constraints=(
                            "No harm, child identity, franchise imitation or coercion."
                        ),
                        generation_duration_ms=5000,
                        revision=revision,
                        template_hash=digest(instructions),
                    )
                )
        return ScenePromptBundle(content=content, capabilities=capabilities, prompts=tuple(prompts))


class MockVideo:
    def __init__(self, request: RunRequest) -> None:
        self.request = request

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            provider="mock-video",
            model="fixture-v1",
            api_automatable=self.request.fixture != "no_api",
            production_eligible=False,
            free=True,
            simulated=True,
        )

    def submit(self, prompt: ScenePrompt) -> GenerationJob:
        if self.request.fixture == "quota":
            raise QuotaWait("fixture daily quota exhausted")
        key = digest(prompt)
        return GenerationJob(
            job_id=key,
            scene_id=prompt.scene.scene_id,
            provider_job_id=f"mock-{key}",
            request_hash=key,
        )

    def retrieve(self, job: GenerationJob) -> bytes:
        return fixture_bytes("NOT A VIDEO FILE", job.model_dump(mode="json"))


class MockAudio:
    def reference(self, scene: SceneSpec) -> bytes:
        return fixture_bytes("reference fixture only", scene.scene_id)

    def synthesize(self, scene: SceneSpec) -> bytes:
        return fixture_bytes("NOT AN AUDIO FILE", scene.narration)

    def align(self, scene: SceneSpec) -> bytes:
        return fixture_bytes("phrase timing fixture", [scene.start_ms, scene.end_ms, scene.caption])

    def select(self) -> str:
        return "No background music in the fixture."


class MockJudge:
    def __init__(self, request: RunRequest) -> None:
        self.request = request
        self.target_scene: str | None = None

    def evaluate(
        self,
        subject_hash: str,
        stage: str,
        instructions: str,
        revision: int = 0,
        item_id: str = "",
    ) -> JudgeReport:
        verdict: Verdict = "pass"
        if stage == "prompt_validation" and self.request.fixture == "unsafe":
            verdict = "block"
        if stage == "scene_validation":
            self.target_scene = self.target_scene or item_id
            if self.request.fixture == "uncertain":
                verdict = "uncertain"
            if item_id == self.target_scene and (
                self.request.fixture == "repair_always"
                or (self.request.fixture == "repair_once" and revision == 0)
            ):
                verdict = "repair"
        return JudgeReport(
            subject_hash=subject_hash,
            verdict=verdict,
            rules=tuple(
                RuleResult(
                    rule=rule,
                    verdict="block" if verdict == "block" and rule == "privacy" else "pass",
                    evidence="Authored fixture: child-contact solicitation."
                    if verdict == "block"
                    else "Authored simulated evidence; no real media was examined.",
                )
                for rule in sorted(HARD_RULES)
            ),
            coverage=("prompt",)
            if stage == "prompt_validation"
            else ("video", "audio", "temporal"),
            evidence="Simulated judge output, not production safety clearance.",
            quality_scores={
                "hook": 3,
                "age": 3,
                "coherence": 3,
                "localization": 3,
                "originality": 3,
            },
            confidence=1.0,
            simulated=True,
        )


class MockRender:
    def assemble(self, variant_id: str, clips: tuple[ArtifactRef, ...]) -> bytes:
        return fixture_bytes(
            "NOT A MOVIE FILE",
            {
                "variant": variant_id,
                "clips": [c.model_dump(mode="json") for c in clips],
            },
        )


class MockDelivery:
    def __init__(self, request: RunRequest, channel: ChannelConfig) -> None:
        self.request = request
        self.channel = channel

    def remind(self, draft: VideoDraft) -> Reminder:
        return Reminder(
            reminder_id=f"reminder-{draft.draft_id}",
            draft_id=draft.draft_id,
            suggested_at=self.request.created_at + timedelta(days=1),
            timezone=self.channel.creator_timezone,
            rationale=(
                "Simulated cold-start creator reminder; no audience optimum or delivery claim."
            ),
        )

    def prepare(self, draft: VideoDraft) -> VideoDraft:
        return draft

    def strategy(self, drafts: tuple[VideoDraft, ...]) -> StrategyBrief:
        return StrategyBrief(
            cold_start=True,
            draft_ids=tuple(d.draft_id for d in drafts),
            recommendations=("Collect permitted published-channel aggregates later.",),
        )


class MockProviders:
    def __init__(self, request: RunRequest, channel: ChannelConfig) -> None:
        text = MockText(request, channel)
        audio = MockAudio()
        delivery = MockDelivery(request, channel)
        self.text: LLMProvider = text
        self.trends: TrendProvider = text
        self.video: VideoGenProvider = MockVideo(request)
        self.judge: JudgeProvider = MockJudge(request)
        self.tts: TTSProvider = audio
        self.alignment: AlignmentProvider = audio
        self.music: MusicProvider = audio
        self.image: ImageProvider = audio
        self.renderer: Renderer = MockRender()
        self.calendar: CalendarProvider = delivery
        self.platform: PlatformDraftProvider = delivery
        self.metrics: MetricsProvider = delivery
