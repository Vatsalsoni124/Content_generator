from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import TypeVar
from uuid import UUID

from pydantic import BaseModel

from content_generator.models.contracts import ArtifactRef, Run, RunRequest, Status, UsageRecord

T = TypeVar("T", bound=BaseModel)


def utcnow() -> datetime:
    return datetime.now(UTC)


class CorruptArtifact(ValueError):
    pass


class LocalStore:
    """Fixture-only ledger. No production database or blob operation is implemented."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.root / "runs.sqlite3")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS runs (
              id TEXT PRIMARY KEY, payload TEXT NOT NULL, lease_until REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS outputs (
              run_id TEXT NOT NULL, stage TEXT NOT NULL, input_hash TEXT NOT NULL,
              artifact TEXT NOT NULL, PRIMARY KEY (run_id,stage,input_hash)
            );
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, stage TEXT NOT NULL,
              status TEXT NOT NULL, payload TEXT NOT NULL
            );
            """
        )

    def close(self) -> None:
        self.db.close()

    def folder(self, run_id: UUID) -> Path:
        return self.root / "runs" / str(run_id)

    def path(self, run_id: UUID, relative: str) -> Path:
        folder = self.folder(run_id).resolve()
        candidate = (folder / relative).resolve()
        if (
            Path(relative).is_absolute()
            or "\\" in relative
            or not candidate.is_relative_to(folder)
            or candidate == folder
        ):
            raise ValueError("artifact path must remain inside this run")
        return candidate

    def write(self, run_id: UUID, relative: str, value: object) -> ArtifactRef:
        if isinstance(value, BaseModel):
            value = value.model_dump(mode="json")
        data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
        target = self.path(run_id, relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        with temporary.open("wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(target)
        return ArtifactRef(path=relative, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))

    def verify(self, run_id: UUID, ref: ArtifactRef) -> bytes:
        try:
            data = self.path(run_id, ref.path).read_bytes()
        except OSError as exc:
            raise CorruptArtifact(f"missing artifact: {ref.path}") from exc
        if len(data) != ref.bytes or hashlib.sha256(data).hexdigest() != ref.sha256:
            raise CorruptArtifact(f"artifact checksum mismatch: {ref.path}")
        return data

    def verify_tree(self, run_id: UUID, value: object) -> None:
        if isinstance(value, dict):
            if {"path", "sha256", "bytes"}.issubset(value):
                self.verify(run_id, ArtifactRef.model_validate(value))
            else:
                for item in value.values():
                    self.verify_tree(run_id, item)
        elif isinstance(value, list):
            for item in value:
                self.verify_tree(run_id, item)

    def load(self, run_id: UUID, ref: ArtifactRef, model: type[T]) -> T:
        result = model.model_validate_json(self.verify(run_id, ref))
        self.verify_tree(run_id, result.model_dump(mode="json"))
        return result

    def save_run(self, run: Run) -> None:
        self.db.execute(
            "INSERT INTO runs(id,payload) VALUES (?,?) "
            "ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",
            (str(run.request.run_id), run.model_dump_json()),
        )
        self.db.commit()
        self.write(run.request.run_id, "state.json", run)

    def create_run(self, request: RunRequest) -> Run:
        if self.db.execute("SELECT 1 FROM runs WHERE id=?", (str(request.run_id),)).fetchone():
            raise ValueError("run already exists")
        run = Run(request=request, status=Status.PENDING, updated_at=utcnow())
        self.save_run(run)
        self.write(request.run_id, "request.json", request)
        return run

    def get_run(self, run_id: UUID) -> Run:
        row = self.db.execute("SELECT payload FROM runs WHERE id=?", (str(run_id),)).fetchone()
        if row is None:
            raise ValueError("unknown run ID")
        return Run.model_validate_json(row[0])

    def list_runs(self) -> list[Run]:
        return [
            Run.model_validate_json(row[0]) for row in self.db.execute("SELECT payload FROM runs")
        ]

    def claim(self, run_id: UUID) -> None:
        now = time.time()
        row = self.db.execute(
            "UPDATE runs SET lease_until=? WHERE id=? AND lease_until<=?",
            (now + 300, str(run_id), now),
        )
        self.db.commit()
        if row.rowcount != 1:
            raise ValueError("run has an active fixture lease; retry after its five-minute expiry")

    def release(self, run_id: UUID) -> None:
        self.db.execute("UPDATE runs SET lease_until=0 WHERE id=?", (str(run_id),))
        self.db.commit()

    def cached(self, run_id: UUID, stage: str, key: str) -> ArtifactRef | None:
        row = self.db.execute(
            "SELECT artifact FROM outputs WHERE run_id=? AND stage=? AND input_hash=?",
            (str(run_id), stage, key),
        ).fetchone()
        if row is None:
            return None
        ref = ArtifactRef.model_validate_json(row[0])
        self.verify(run_id, ref)
        return ref

    def complete(self, run_id: UUID, stage: str, key: str, ref: ArtifactRef) -> None:
        self.db.execute(
            "INSERT INTO outputs VALUES (?,?,?,?) ON CONFLICT DO NOTHING",
            (str(run_id), stage, key, ref.model_dump_json()),
        )
        self.db.commit()

    def event(
        self, run_id: UUID, stage: str, status: str, usage: UsageRecord | None = None
    ) -> None:
        # Only allowlisted operational fields enter logs; never provider payloads or environment.
        payload = {
            "at": utcnow().isoformat(),
            "run_id": str(run_id),
            "stage": stage,
            "status": status,
            "usage": usage.model_dump(mode="json") if usage else None,
        }
        encoded = json.dumps(payload, ensure_ascii=False)
        self.db.execute(
            "INSERT INTO events(run_id,stage,status,payload) VALUES (?,?,?,?)",
            (str(run_id), stage, status, encoded),
        )
        self.db.commit()
        path = self.path(run_id, "trace.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(encoded + "\n")

    def events(self, run_id: UUID) -> list[dict[str, object]]:
        rows = self.db.execute(
            "SELECT stage,status,payload FROM events WHERE run_id=? ORDER BY id", (str(run_id),)
        )
        return [{"stage": r[0], "status": r[1], "detail": json.loads(r[2])} for r in rows]
