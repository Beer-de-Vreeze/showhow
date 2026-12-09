"""Every outside program showhow's scripts run goes through here: one pinned Hyperframes, one way to find a tool, one way to run it.

Callers take `run` as a parameter (default run_cli) so tests can fake every shell-out.

Run as a script, it is the pinned Hyperframes CLI for the agent's own calls (check, snapshot, preview, catalog, tts):
  uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py check composition
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

# Every Hyperframes call, the scripts' and the agent's (through this file as a script), runs this pinned version.
# install.ps1 reads the pin from this line, so this is the only place to change it (test_one_home.py checks).
HYPERFRAMES = "hyperframes@0.10.25"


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


if __name__ == "__main__":
    # Streams straight through (preview keeps running, check prints as it goes) and passes the exit code on.
    # npm_config_yes: npx fetches the pinned version without an install prompt the agent's shell would never answer.
    sys.exit(subprocess.call(hyperframes(*sys.argv[1:]), env={**os.environ, "npm_config_yes": os.environ.get("npm_config_yes", "true")}))
