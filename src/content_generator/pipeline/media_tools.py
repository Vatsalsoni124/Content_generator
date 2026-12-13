from __future__ import annotations

import subprocess

FRAME_SIZE = (896, 504)


def run_media_tool(executable: str, *args: str, timeout: int = 30) -> str:
    completed = subprocess.run(
        [executable, *args],
        capture_output=True,
        check=True,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if completed.stderr:
        raise ValueError("media tool reported a decoding error")
    return completed.stdout
