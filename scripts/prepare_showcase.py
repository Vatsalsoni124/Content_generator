"""Prepare the private, static archive from existing local MP4s. No provider calls."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
OUTPUT = ROOT / "website" / "reels"


class Sample(NamedTuple):
    key: str
    title: str
    source: str
    poster_second: float
    description: str
    featured: bool = False


# Paths are relative to .local. The browser receives only the public-facing fields.
SAMPLES = (
    Sample(
        "call",
        "The Whale’s Call",
        "tide/shot-02/source.mp4",
        3.4,
        "A blue whale calf swims under a pink coral arch. Silent.",
    ),
    Sample(
        "reef",
        "A Song in the Reef",
        "tide/shot-01/source.mp4",
        2.6,
        "A little orange fish swims toward the light between branches of coral. Silent.",
    ),
    Sample(
        "duet",
        "Three Notes Back",
        "tide/shot-03/source.mp4",
        1.5,
        "Pip and the whale calf meet nose to nose beneath a golden arch. Silent.",
    ),
    Sample(
        "rabbit",
        "Rabbit and the Red Ball",
        "animation-test/rabbit-and-the-red-ball.mp4",
        4.2,
        "A white rabbit nudges a red ball along a sunny path. Instrumental music.",
    ),
    Sample(
        "opening",
        "Pip and the Whale Song",
        "tide/Pip and the Whale Song - Opening.mp4",
        0.55,
        "Pip hears a calf calling for its mother and sings three notes back. "
        "Opening sequence with music and on-screen captions.",
        featured=True,
    ),
)


def prepare(sample: Sample, ffmpeg: str, ffprobe: str) -> dict[str, str | bool]:
    source = LOCAL / sample.source
    metadata = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height:format=duration",
            "-of",
            "json",
            str(source),
        ]
    )
    media = json.loads(metadata)
    video = media["streams"][0]
    duration = float(media["format"]["duration"])
    if not 0 <= sample.poster_second < duration:
        raise ValueError(f"Poster time outside {source.name}")
    poster = OUTPUT / f"{sample.key}.webp"
    subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-y",
            "-ss",
            str(sample.poster_second),
            "-i",
            str(source),
            "-frames:v",
            "1",
            "-c:v",
            "libwebp",
            "-quality",
            "85",
            str(poster),
        ],
        check=True,
    )
    movie = OUTPUT / f"{sample.key}.mp4"
    shutil.copyfile(source, movie)
    return {
        "title": sample.title,
        "description": sample.description,
        "poster": f"reels/{poster.name}",
        "video": f"reels/{movie.name}",
        "format": f"{video['width']} × {video['height']} / {duration:.1f} s",
        "featured": sample.featured,
    }


def main() -> None:
    tools = LOCAL / "mcp-video-feasibility" / "tools-gh"
    ffmpeg = shutil.which("ffmpeg") or str(tools / "ffmpeg.exe")
    ffprobe = shutil.which("ffprobe") or str(tools / "ffprobe.exe")
    OUTPUT.mkdir(exist_ok=True)
    catalog = [prepare(sample, ffmpeg, ffprobe) for sample in SAMPLES]
    # A classic script lets the local showcase work over file:// without a fetch.
    (OUTPUT / "catalog.js").write_text(
        f"window.archiveSamples = {json.dumps(catalog, indent=2)};\n", encoding="utf-8"
    )
    print(f"Prepared {len(catalog)} private previews in {OUTPUT}")


if __name__ == "__main__":
    main()
