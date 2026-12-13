from __future__ import annotations

import hashlib
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final, Literal
from uuid import uuid4

from pydantic import AwareDatetime, Field

from content_generator.models.contracts import ArtifactRef, Contract
from content_generator.pipeline.media_tools import FRAME_SIZE, run_media_tool
from content_generator.storage.local import utcnow

FPS: Final = 24
MAX_CLIPS = 10
MAX_BYTES = 64 * 1024 * 1024
MAX_SHOT_SECONDS = 20.1
MIN_SPEED = 0.5


class PreviewStream(Contract):
    codec_name: Literal["h264"]
    width: int = Field(gt=0, le=1920)
    height: int = Field(gt=0, le=1920)
    duration: float = Field(ge=0.5, le=MAX_SHOT_SECONDS * MAX_CLIPS / MIN_SPEED)
    nb_read_frames: int = Field(ge=2)
    sample_aspect_ratio: Literal["1:1", "N/A"] | None = None
    avg_frame_rate: str


class PreviewProbe(Contract):
    streams: tuple[PreviewStream] = Field(min_length=1, max_length=1)
    programs: tuple[()] = Field(default=(), exclude=True)
    stream_groups: tuple[()] = Field(default=(), exclude=True)


class PreviewShot(Contract):
    source: ArtifactRef
    source_seconds: float
    start_frame: int
    frame_count: int


class PreviewReport(Contract):
    created_at: AwareDatetime
    publishable: Literal[False] = False
    playback_speed: float
    fps: Literal[24] = FPS
    preview: ArtifactRef
    media: PreviewStream
    shots: tuple[PreviewShot, ...]


def _video_stream(path: Path) -> PreviewStream:
    output = run_media_tool(
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file",
        "-f",
        "mov",
        "-select_streams",
        "v",
        "-count_frames",
        "-show_entries",
        "stream=codec_name,width,height,duration,nb_read_frames,sample_aspect_ratio,avg_frame_rate",
        "-of",
        "json",
        "-i",
        str(path),
        timeout=90,
    )
    return PreviewProbe.model_validate_json(output).streams[0]


def _artifact(path: Path) -> ArtifactRef:
    with path.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    return ArtifactRef(path=path.name, sha256=checksum, bytes=path.stat().st_size)


def render_preview(sources: list[Path], data_dir: Path, speed: float = 1.0) -> Path:
    """Edit existing private video clips into a silent, unpublishable continuity preview."""
    if not 1 <= len(sources) <= MAX_CLIPS:
        raise ValueError(f"supply one to {MAX_CLIPS} MP4 clips")
    if not MIN_SPEED <= speed <= 1.0:
        raise ValueError("speed must be between 0.5 and 1.0")

    root = data_dir / "video-previews"
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as temporary:
        result = Path(temporary) / "result"
        result.mkdir()
        args: list[str] = []
        filters: list[str] = []
        shots: list[PreviewShot] = []
        frame_count = 0
        elapsed_seconds = 0.0
        width, height = FRAME_SIZE
        for index, source in enumerate(sources):
            if source.suffix.lower() != ".mp4" or not source.is_file():
                raise ValueError("each shot must be a local MP4")
            snapshot = result / f"source-{index + 1:02d}.mp4"
            with source.open("rb") as original:
                data = original.read(MAX_BYTES + 1)
            if not 0 < len(data) <= MAX_BYTES:
                raise ValueError("each shot must be nonempty and at most 64 MiB")
            snapshot.write_bytes(data)
            media = _video_stream(snapshot)
            if media.duration > MAX_SHOT_SECONDS:
                raise ValueError("each shot must be at most 20.1 seconds")
            # Quantize the accumulated timeline so fractional frames survive successive cuts.
            elapsed_seconds += media.duration
            end_frame = math.floor(elapsed_seconds * FPS / speed + 0.001)
            frames = end_frame - frame_count
            shots.append(
                PreviewShot(
                    source=_artifact(snapshot),
                    source_seconds=media.duration,
                    start_frame=frame_count,
                    frame_count=frames,
                )
            )
            frame_count = end_frame
            args.extend(
                ("-threads", "2", "-protocol_whitelist", "file", "-f", "mov", "-i", str(snapshot))
            )
            timing = f"fps={FPS}"
            if speed < 1:
                timing = f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
            filters.append(
                f"[{index}:v:0]setpts=(PTS-STARTPTS)/{speed},"
                f"scale={width}:{height}:force_original_aspect_ratio=decrease:"
                f"force_divisible_by=2,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,"
                f"setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,"
                f"{timing},trim=end_frame={frames},setpts=N/({FPS}*TB)[s{index}]"
            )
        labels = "".join(f"[s{index}]" for index in range(len(shots)))
        filters.append(f"{labels}concat=n={len(shots)}:v=1:a=0[out]")
        preview = result / "preview.mp4"
        run_media_tool(
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-xerror",
            *args,
            "-filter_complex_threads",
            "2",
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-metadata",
            "comment=Private preview. Publication prohibited.",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            str(preview),
            timeout=600,
        )
        media = _video_stream(preview)
        if (
            media.nb_read_frames != frame_count
            or abs(media.duration - frame_count / FPS) > 0.001
            or media.avg_frame_rate != f"{FPS}/1"
            or (media.width, media.height) != FRAME_SIZE
            or media.sample_aspect_ratio != "1:1"
        ):
            raise ValueError("preview missed the expected canvas or timeline")
        report = PreviewReport(
            created_at=utcnow(),
            playback_speed=speed,
            preview=_artifact(preview),
            media=media,
            shots=tuple(shots),
        )
        (result / "report.json").write_text(
            report.model_dump_json(indent=2) + "\n", encoding="utf-8"
        )
        return result.rename(root / str(uuid4()))
