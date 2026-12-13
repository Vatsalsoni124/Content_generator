from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

import pytest

from content_generator.pipeline.video_preview import PreviewReport, render_preview


@pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="requires FFmpeg and ffprobe"
)
@pytest.mark.parametrize("speed, expected_frames", [(1.0, 48), (0.5, 96)])
def test_preview_preserves_cut_and_timing(
    tmp_path: Path, speed: float, expected_frames: int
) -> None:
    paths = [tmp_path / "wide shot.mp4", tmp_path / "square shot.mp4"]
    for path, pattern in zip(
        paths, ("testsrc2=s=192x108:r=24", "testsrc2=s=192x192:r=12"), strict=True
    ):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-f",
                "lavfi",
                "-i",
                pattern,
                "-t",
                "1",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(path),
            ],
            check=True,
            capture_output=True,
        )

    folder = render_preview(paths, tmp_path, speed)
    report = PreviewReport.model_validate_json((folder / "report.json").read_bytes())
    assert report.publishable is False
    assert report.media.nb_read_frames == expected_frames
    assert report.media.duration == expected_frames / 24
    assert (report.media.width, report.media.height) == (896, 504)
    assert [shot.start_frame for shot in report.shots] == [0, expected_frames // 2]
    for shot, path in zip(report.shots, paths, strict=True):
        data = path.read_bytes()
        assert (folder / shot.source.path).read_bytes() == data
        assert shot.source.sha256 == hashlib.sha256(data).hexdigest()
    assert (
        report.preview.sha256 == hashlib.sha256((folder / "preview.mp4").read_bytes()).hexdigest()
    )
    assert not (tmp_path / "runs").exists()


def test_failed_preview_leaves_no_partial_artifacts(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="local MP4"):
        render_preview([tmp_path / "missing.mp4"], tmp_path)
    assert not list((tmp_path / "video-previews").iterdir())
