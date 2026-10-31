from __future__ import annotations

import socket
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest

from content_generator.models.contracts import ChannelConfig, RunRequest, digest
from content_generator.storage.local import LocalStore


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> None:
    def deny(*args: object, **kwargs: object) -> None:
        raise AssertionError("offline tests must not open a network connection")

    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(socket, "create_connection", deny)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[LocalStore]:
    result = LocalStore(tmp_path / "data")
    yield result
    result.close()


def request_for(store: LocalStore, fixture: str = "safe") -> tuple[RunRequest, ChannelConfig]:
    channel = ChannelConfig()
    request = RunRequest.model_validate(
        {
            "run_id": uuid4(),
            "created_at": datetime(2026, 10, 31, tzinfo=UTC),
            "fixture": fixture,
            "config_hash": digest(channel),
            "implementation_hash": "test-v1",
        }
    )
    store.create_run(request)
    return request, channel
