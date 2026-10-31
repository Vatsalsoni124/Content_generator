"""Policy demonstration only: no file scanning, remote access or deletion."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from pydantic import AwareDatetime

from content_generator.models.contracts import Contract


class RetentionRecord(Contract):
    artifact_id: str
    expires_at: AwareDatetime
    active_reference: bool = False
    unpublished_final: bool = False
    pinned: bool = False
    rights_evidence: bool = False


def eligible(records: tuple[RetentionRecord, ...], now: datetime) -> list[str]:
    if now.tzinfo is None:
        raise ValueError("retention planning requires timezone-aware time")
    return [
        r.artifact_id
        for r in records
        if r.expires_at <= now
        and not (r.active_reference or r.unpublished_final or r.pinned or r.rights_evidence)
    ]


def demo_plan() -> dict[str, object]:
    now = datetime(2026, 10, 31, tzinfo=UTC)
    expired = now - timedelta(days=1)
    records = (
        RetentionRecord(artifact_id="EXAMPLE-expired-failed-attempt", expires_at=expired),
        RetentionRecord(
            artifact_id="EXAMPLE-unpublished", expires_at=expired, unpublished_final=True
        ),
        RetentionRecord(artifact_id="EXAMPLE-active", expires_at=expired, active_reference=True),
        RetentionRecord(artifact_id="EXAMPLE-rights", expires_at=expired, rights_evidence=True),
    )
    return {
        "simulated": True,
        "deletion_implemented": False,
        "note": "Fixed policy examples only; no real storage was inspected or deleted.",
        "eligible_example_ids": eligible(records, now),
    }
