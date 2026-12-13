from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from uuid import UUID, uuid4

from content_generator import settings
from content_generator.models.contracts import RunRequest, Status, digest
from content_generator.pipeline.runner import Runner
from content_generator.storage.local import LocalStore, utcnow


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Phase 0 offline fixture pipeline; no live APIs.")
    commands = result.add_subparsers(dest="command", required=True)
    sample = commands.add_parser("check-video-sample", help="check a private five-second MP4")
    sample.add_argument("source", type=Path)
    sample.add_argument("--data-dir", type=Path)
    preview = commands.add_parser("preview-video", help="edit private MP4 shots for playback")
    preview.add_argument("sources", nargs="+", type=Path, metavar="MP4", help="one to ten shots")
    preview.add_argument("--speed", type=float, default=1.0, help="playback speed from 0.5 to 1.0")
    preview.add_argument("--data-dir", type=Path)
    for name in ("run", "list-runs", "show-run", "retention-plan"):
        command = commands.add_parser(name)
        command.add_argument("--data-dir", type=Path)
        if name in {"run", "retention-plan"}:
            command.add_argument("--dry-run", action="store_true")
        if name == "run":
            command.add_argument("--resume", type=UUID)
            command.add_argument("--config", type=Path)
            command.add_argument(
                "--fixture",
                choices=(
                    "safe",
                    "unsafe",
                    "repair_once",
                    "repair_always",
                    "uncertain",
                    "quota",
                    "no_api",
                ),
                default=None,
            )
        if name == "show-run":
            command.add_argument("id", type=UUID)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "preview-video":
        from content_generator.pipeline.video_preview import render_preview

        try:
            folder = render_preview(
                args.sources, settings.data_directory(args.data_dir), args.speed
            )
        except FileNotFoundError:
            print("Video preview needs ffmpeg and ffprobe on PATH.", file=sys.stderr)
            return 2
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"{type(exc).__name__}: video preview failed.", file=sys.stderr)
            return 2
        print(
            json.dumps(
                {
                    "video": str(folder / "preview.mp4"),
                    "report": str(folder / "report.json"),
                    "publishable": False,
                },
                indent=2,
            )
        )
        return 0
    if args.command == "check-video-sample":
        from content_generator.pipeline.video_sample import check_sample

        try:
            folder = check_sample(args.source, settings.data_directory(args.data_dir))
        except FileNotFoundError:
            print("Video sample check needs ffmpeg and ffprobe on PATH.", file=sys.stderr)
            return 2
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"{type(exc).__name__}: video sample check failed.", file=sys.stderr)
            return 2
        print(json.dumps({"report": str(folder / "report.json"), "publishable": False}, indent=2))
        return 0
    if args.command in {"run", "retention-plan"} and not args.dry_run:
        print(
            "Phase 0 supports --dry-run only; live adapters are not implemented.", file=sys.stderr
        )
        return 2
    if args.command == "retention-plan":
        from content_generator.storage.retention import demo_plan

        print(json.dumps(demo_plan(), indent=2))
        return 0
    try:
        store = LocalStore(settings.data_directory(args.data_dir))
    except (OSError, sqlite3.Error):
        print("Cannot open run storage. Check --data-dir and write access.", file=sys.stderr)
        return 2
    try:
        if args.command == "list-runs":
            output: object = [r.model_dump(mode="json") for r in store.list_runs()]
        elif args.command == "show-run":
            run = store.get_run(args.id)
            output = {
                "run": run.model_dump(mode="json"),
                "folder": str(store.folder(args.id)),
                "events": store.events(args.id),
            }
        else:
            channel = settings.load_channel(args.config)
            code_hash = settings.implementation_hash()
            if args.resume:
                previous = store.get_run(args.resume)
                request = previous.request
                if args.fixture is not None and args.fixture != request.fixture:
                    raise ValueError("resume cannot change the frozen fixture")
                if (
                    request.config_hash != digest(channel)
                    or request.implementation_hash != code_hash
                ):
                    raise ValueError(
                        "config/prompts/code changed; create a new run instead of resuming"
                    )
                saved_channel = store.folder(request.run_id) / "config.snapshot.json"
                if (
                    saved_channel.read_text(encoding="utf-8")
                    != channel.model_dump_json(indent=2) + "\n"
                ):
                    raise ValueError("frozen channel snapshot is missing or changed")
            else:
                request = RunRequest.model_validate(
                    {
                        "run_id": uuid4(),
                        "created_at": utcnow(),
                        "fixture": args.fixture or "safe",
                        "config_hash": digest(channel),
                        "implementation_hash": code_hash,
                    }
                )
                store.create_run(request)
                snapshot = store.folder(request.run_id) / "config.snapshot.json"
                snapshot.write_text(channel.model_dump_json(indent=2) + "\n", encoding="utf-8")
            run = Runner(store, request, channel).execute()
            output = {
                "run": run.model_dump(mode="json"),
                "folder": str(store.folder(request.run_id)),
            }
            print(json.dumps(output, ensure_ascii=False, indent=2))
            return 0 if run.status == Status.COMPLETE else 3
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        # Exception details are available in a debugger, not potentially secret-bearing CLI logs.
        print(
            f"{type(exc).__name__}: operation failed; inspect the run state/config.",
            file=sys.stderr,
        )
        return 2
    finally:
        store.close()
