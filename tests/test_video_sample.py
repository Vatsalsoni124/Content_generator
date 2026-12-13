from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from content_generator.cli import main
from content_generator.pipeline import video_sample


def probe_data(width: int, height: int, frames: int = 121) -> dict[str, object]:
    return {
        "programs": [],
        "stream_groups": [],
        "streams": [
            {
                "codec_type": "video",
                "codec_name": "h264",
                "width": width,
                "height": height,
                "sample_aspect_ratio": "1:1",
                "nb_read_frames": str(frames),
            }
        ],
        "format": {"duration": "5.042"},
    }


def test_private_video_sample_records_verified_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "input.mp4"
    source.write_bytes(b"sample")

    def media_tool(executable: str, *args: str) -> str:
        assert args[args.index("-protocol_whitelist") + 1] == "file"
        if executable == "ffmpeg":
            Path(args[-1]).write_bytes(b"normalized sample")
            return ""
        return json.dumps(
            probe_data(928, 512) if Path(args[-1]).name == "source.mp4" else probe_data(896, 504)
        )

    monkeypatch.setattr(video_sample, "_run", media_tool)
    assert main(["check-video-sample", str(source), "--data-dir", str(tmp_path)]) == 0
    output = json.loads(capsys.readouterr().out)
    report_path = Path(output["report"])
    report = video_sample.SampleReport.model_validate_json(report_path.read_bytes())
    assert output["publishable"] is report.publishable is False
    assert report.source.sha256 == hashlib.sha256(b"sample").hexdigest()
    assert report.normalized.sha256 == hashlib.sha256(b"normalized sample").hexdigest()
    assert report.normalized_media.streams[0].width == 896
    assert (report_path.parent / report.source.path).read_bytes() == source.read_bytes()
    assert not (tmp_path / "runs").exists()


@pytest.mark.parametrize("invalid", ["audio", "timing"])
def test_private_video_sample_rejects_invalid_media_without_leaving_a_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, invalid: str
) -> None:
    source = tmp_path / "input.mp4"
    source.write_bytes(b"sample")

    def media_tool(executable: str, *args: str) -> str:
        if executable == "ffmpeg":
            Path(args[-1]).write_bytes(b"normalized sample")
            return ""
        if Path(args[-1]).name == "normalized.mp4":
            return json.dumps(probe_data(896, 504, frames=120))
        metadata = probe_data(928, 512)
        if invalid == "audio":
            streams = metadata["streams"]
            assert isinstance(streams, list)
            streams.append({"codec_type": "audio", "codec_name": "aac"})
        return json.dumps(metadata)

    monkeypatch.setattr(video_sample, "_run", media_tool)
    assert main(["check-video-sample", str(source), "--data-dir", str(tmp_path)]) == 2
    assert not list((tmp_path / "video-samples").iterdir())
