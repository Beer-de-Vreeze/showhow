#!/usr/bin/env python3
"""Write the descriptive transcript (transcript.md) from the plan: per scene, what is heard and what is seen.

  uv run --project <skill-dir>/scripts <skill-dir>/scripts/transcript.py showhow-plan.md [-o transcript.md]

Heard is the scene's narration verbatim, "[no speech]" for an unvoiced scene. Seen is the scene's "Seen:" line (required
in a scenario scene, used in any scene that has one; a placeholder never counts), otherwise its result and on-screen text,
never the Screen: or Action: production notes. The plan's own words are used in its own language; nothing is translated. It serves as the media
alternative of WCAG 1.2.3 Audio Description or Media Alternative (Prerecorded), Level A; whether the Seen: lines describe
the picture well is left to a person. Writes next to the plan by default.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from plan_gates import filled, parse_plan, written


def cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def seen(scene: dict) -> str:
    if written(scene["seen"]):  # any scene's Seen: line; a placeholder is never printed as what is seen
        return scene["seen"]
    # Screen: and Action: are production notes ("settled from the first frame"); a viewer sees the result and the text
    parts = [scene["result"]] if filled(scene["result"]) else []
    if filled(scene["on_screen"]):
        parts.append(f"On screen: {scene['on_screen']}")
    return "; ".join(parts) or "[nothing described]"


def render(plan_text: str) -> str:
    plan = parse_plan(plan_text)
    if plan["errors"]:
        raise SystemExit("the plan does not parse (run plan_gates.py): " + "; ".join(plan["errors"]))
    title = re.search(r"^# Showhow Plan:\s*(.+)$", plan_text, re.M)
    rows = [f"| {s['n']} - {cell(s['name'])} | {cell(s['narration']) if filled(s['narration']) else '[no speech]'} | {cell(seen(s))} |"
            for s in plan["scenes"]]
    return "\n".join([f"# Transcript: {title[1].strip() if title else 'video'}", "", "| Scene | Heard | Seen |", "|---|---|---|", *rows, ""])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", type=Path)
    p.add_argument("-o", "--out", type=Path, help="default: transcript.md next to the plan")
    args = p.parse_args(argv)
    out = args.out or args.plan.parent / "transcript.md"
    out.write_text(render(args.plan.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
