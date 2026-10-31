from content_generator.models.contracts import (
    AssetBundle,
    ContentBundle,
    Contract,
    DraftBundle,
    PromptValidationBundle,
    RenderedBundle,
    ResearchBrief,
    ReviewBundle,
    ScenePromptBundle,
    SceneReviewBundle,
    StrategyBrief,
    TrendBrief,
)

# These exact names/contracts also define docs/PIPELINE.md and the agent specs.
OUTPUTS: dict[str, type[Contract]] = {
    "trend_scout": TrendBrief,
    "topic_researcher": ResearchBrief,
    "content_planner": ContentBundle,
    "scene_prompt_compiler": ScenePromptBundle,
    "prompt_validation": PromptValidationBundle,
    "asset_generator": AssetBundle,
    "scene_validation": SceneReviewBundle,
    "video_editor": RenderedBundle,
    "qa_safety_reviewer": ReviewBundle,
    "draft_scheduler": DraftBundle,
    "analytics_strategist": StrategyBrief,
}

DEPENDENCIES = {
    "trend_scout": (),
    "topic_researcher": ("trend_scout",),
    "content_planner": ("topic_researcher",),
    "scene_prompt_compiler": ("content_planner", "scene_validation"),
    "prompt_validation": ("scene_prompt_compiler",),
    "asset_generator": ("prompt_validation",),
    "scene_validation": ("asset_generator",),
    "video_editor": ("scene_validation",),
    "qa_safety_reviewer": ("video_editor",),
    "draft_scheduler": ("qa_safety_reviewer",),
    "analytics_strategist": ("draft_scheduler",),
}
