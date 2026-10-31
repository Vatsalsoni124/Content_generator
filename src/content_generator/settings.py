from __future__ import annotations

import os
import tomllib
from importlib.resources import files
from pathlib import Path

from dotenv import load_dotenv

from content_generator.models.contracts import ChannelConfig, digest


def resources() -> Path:
    source_root = Path(__file__).resolve().parents[2]
    if (source_root / "config/channels/default.toml").is_file():
        return source_root
    return Path(str(files("content_generator") / "resources"))


def load_channel(path: Path | None = None) -> ChannelConfig:
    selected = path or resources() / "config/channels/default.toml"
    with selected.open("rb") as stream:
        return ChannelConfig.model_validate(tomllib.load(stream))


def prompt(stage: str) -> str:
    policy = (resources() / "prompts/policy/v1.md").read_text(encoding="utf-8")
    role = (resources() / f"prompts/{stage}/v1.md").read_text(encoding="utf-8")
    return policy + "\n\n" + role


def implementation_hash() -> str:
    package = Path(__file__).resolve().parent
    sources = {
        p.relative_to(package).as_posix(): p.read_text(encoding="utf-8")
        for p in package.rglob("*.py")
    }
    prompts = resources() / "prompts"
    sources.update(
        {
            p.relative_to(prompts).as_posix(): p.read_text(encoding="utf-8")
            for p in prompts.rglob("*.md")
        }
    )
    return digest(sources)


def data_directory(override: Path | None = None) -> Path:
    load_dotenv(override=False)
    if override:
        return override.resolve()
    configured = os.environ.get("CG_DATA_DIR")
    if configured:
        return Path(configured).expanduser().resolve()
    base = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local/share")))
    return base / "content_generator/phase0"
