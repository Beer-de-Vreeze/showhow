"""Every outside program showhow's scripts run goes through here: one pinned Hyperframes, one way to find a tool, one way to run it.

Callers take `run` as a parameter (default run_cli) so tests can fake every shell-out.
"""
from __future__ import annotations

import shutil
import subprocess

# The render is what ships, so every Hyperframes call (render, snapshot, tts, transcribe) runs this pinned version.
# install.ps1 reads the pin from this line, so this is the only place to change it.
# shortcut: the agent's own `npx hyperframes check/snapshot` calls still take npm's cached or latest
# version; pin those too (a package.json in the output folder) if a version mismatch ever shows up.
HYPERFRAMES = "hyperframes@0.9.85"


def tool(name: str) -> str:
    """The program's full path when it is on PATH; shutil.which finds npx.cmd on Windows, which subprocess can't from a bare "npx"."""
    return shutil.which(name) or name


def hyperframes(*args: object) -> list[str]:
    """The command line for one pinned Hyperframes verb, such as hyperframes("render", comp, "--output", mp4)."""
    return [tool("npx"), HYPERFRAMES, *map(str, args)]


def run_cli(cmd: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError as e:  # the tool is not installed: report it like a failed run
        return 127, str(e)
    return result.returncode, result.stdout
