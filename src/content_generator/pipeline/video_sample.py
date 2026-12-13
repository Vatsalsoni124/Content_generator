from __future__ import annotations

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal
from uuid import uuid4

from pydantic import AwareDatetime, Field

from content_generator.models.contracts import ArtifactRef, Contract
from content_generator.pipeline.media_tools import FRAME_SIZE
from content_generator.pipeline.media_tools import run_media_tool as _run
from content_generator.storage.local import utcnow

MAX_BYTES = 20 * 1024 * 1024


class SampleStream(Contract):
    codec_type: Literal["video"]
    codec_name: Literal["h264"]
    width: int = Field(gt=0, le=1920)
    height: int = Field(gt=0, le=1920)
    sample_aspect_ratio: Literal["1:1"] | None = None
    nb_read_frames: int = Field(gt=0)


class SampleFormat(Contract):
    duration: float = Field(ge=4.9, le=5.1)


class SampleMedia(Contract):
    streams: tuple[SampleStream] = Field(min_length=1, max_length=1)
    format: SampleFormat
    programs: tuple[()] = Field(default=(), exclude=True)
    stream_groups: tuple[()] = Field(default=(), exclude=True)


class SampleReport(Contract):
    checked_at: AwareDatetime
    publishable: Literal[False] = False
    source: ArtifactRef
    source_media: SampleMedia
    normalized: ArtifactRef
    normalized_media: SampleMedia


def _probe(path: Path) -> SampleMedia:
    output = _run(
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file",
        "-f",
        "mov",
        "-count_frames",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,sample_aspect_ratio,nb_read_frames:format=duration",
        "-of",
        "json",
        "-i",
        str(path),
    )
    return SampleMedia.model_validate_json(output)


def check_sample(source: Path, data_dir: Path) -> Path:
    """Inspect an existing private five-second MP4 outside the draft pipeline."""
    if source.suffix.lower() != ".mp4" or not source.is_file():
        raise ValueError("sample must be a local MP4 file")
    with source.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if not 0 < len(data) <= MAX_BYTES:
        raise ValueError("sample must be nonempty and at most 20 MiB")

    root = data_dir / "video-samples"
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as temporary:
        result = Path(temporary) / "result"
        result.mkdir()
        snapshot = result / "source.mp4"
        snapshot.write_bytes(data)
        source_media = _probe(snapshot)
        normalized = result / "normalized.mp4"
        width, height = FRAME_SIZE
        filters = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        )
        _run(
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-xerror",
            "-protocol_whitelist",
            "file",
            "-f",
            "mov",
            "-i",
            str(snapshot),
            "-map",
            "0:v:0",
            "-map_metadata",
            "-1",
            "-vf",
            filters,
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-movflags",
            "+faststart",
            str(normalized),
        )
        normalized_media = _probe(normalized)
        before = source_media.streams[0]
        after = normalized_media.streams[0]
        if (
            (after.width, after.height) != FRAME_SIZE
            or after.sample_aspect_ratio != "1:1"
            or after.nb_read_frames != before.nb_read_frames
            or abs(normalized_media.format.duration - source_media.format.duration) > 0.05
        ):
            raise ValueError("normalization changed the sample timing or missed the target frame")

        with normalized.open("rb") as normalized_stream:
            normalized_hash = hashlib.file_digest(normalized_stream, "sha256").hexdigest()
        report = SampleReport(
            checked_at=utcnow(),
            source=ArtifactRef(
                path=snapshot.name, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)
            ),
            source_media=source_media,
            normalized=ArtifactRef(
                path=normalized.name, sha256=normalized_hash, bytes=normalized.stat().st_size
            ),
            normalized_media=normalized_media,
        )
        (result / "report.json").write_text(
            report.model_dump_json(indent=2) + "\n", encoding="utf-8"
        )
        return result.rename(root / str(uuid4()))
