from __future__ import annotations

from content_generator.models.contracts import JudgeReport, LicenceEntry, digest

HARD_RULES = frozenset(
    {"child_safety", "privacy", "rights", "non_manipulative", "originality", "age_appropriate"}
)
QUALITY_DIMENSIONS = frozenset({"hook", "age", "coherence", "localization", "originality"})


class QualityBlocked(ValueError):
    pass


def require_clearance(
    report: JudgeReport,
    subject: object,
    coverage: frozenset[str],
    *,
    allow_repair: bool = False,
) -> None:
    if report.subject_hash != digest(subject):
        raise QualityBlocked("judge report does not bind this exact subject")
    rules = {r.rule: r for r in report.rules}
    if len(rules) != len(report.rules) or not HARD_RULES.issubset(rules):
        raise QualityBlocked("missing or duplicate hard-rule results")
    permitted = {"pass", "repair"} if allow_repair else {"pass"}
    if report.verdict not in permitted or any(r.verdict != "pass" for r in report.rules):
        raise QualityBlocked("automatic judge blocked or could not clear the subject")
    if not coverage.issubset(report.coverage):
        raise QualityBlocked("required judge modalities/coverage are missing")
    if not report.evidence.strip() or any(not rule.evidence.strip() for rule in report.rules):
        raise QualityBlocked("judge evidence is missing")
    if (
        not QUALITY_DIMENSIONS.issubset(report.quality_scores)
        or report.confidence < 0.85
        or any(score < 3 for score in report.quality_scores.values())
    ):
        raise QualityBlocked("judge confidence or quality score is below fixture thresholds")


def require_licences(entries: tuple[LicenceEntry, ...]) -> None:
    if not entries or any(
        not e.commercial_use or not e.modification_allowed or not e.evidence_hash for e in entries
    ):
        raise QualityBlocked("commercial/modification rights are incomplete")
