"""Self-check for the layout recipes' camera keys (assets/recipes/*.html). Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_recipes.py

A page tilts at most TILT degrees, and is read only once it is nearly flat: from a recipe's READ time on, every
camera angle (rx, ry, rz) is under FLAT degrees (the tilt rule in references/promo.md). Checked on the keys, not
on a still: the camera mixes each angle linearly between two keys, so a segment never leaves the range of its two
keys, and the keys are what the agent fills.
"""

import json
import re
from pathlib import Path

RECIPES = Path(__file__).resolve().parent.parent / "assets" / "recipes"
FLAT = 4  # degrees, from READ on
TILT = 24  # degrees, the most any key may tilt


def keys(html: str) -> list[dict]:
    """The recipe's KEYS array, its JS object literals read as JSON; [] for a recipe without one."""
    m = re.search(r"const KEYS = (\[.*?\]);", html, re.S)
    if not m:
        return []
    js = re.sub(r"//[^\n]*", "", m.group(1))
    return json.loads(re.sub(r",\s*([\]}])", r"\1", re.sub(r"(\w+):", r'"\1":', js)))


def tilt_after(ks: list[dict], read: float) -> float:
    """The largest angle the camera shows from read on: the key at or before read and every key after it."""
    start = max(i for i, k in enumerate(ks) if k["t"] <= read)
    return max(abs(k.get(a, 0)) for k in ks[start:] for a in ("rx", "ry", "rz"))


def main() -> None:
    # The check itself: a camera still at 10 degrees at the read time fails, one under 4 by then passes.
    ks = [{"t": 0, "ry": -20}, {"t": 2, "ry": -3}, {"t": 8, "ry": -2}]
    assert tilt_after(ks, 2.0) == 3 and tilt_after(ks, 5.0) == 3
    assert tilt_after(ks, 1.0) == 20  # read mid-move: the segment still starts at -20

    tilted = []
    for path in sorted(RECIPES.glob("*.html")):
        html = path.read_text(encoding="utf-8")
        ks = keys(html)
        # A tilt written anywhere but KEYS would dodge this check: angles go in KEYS.
        assert ks or not re.search(r"\br[xyz]:", html), f"{path.name} tilts the page outside const KEYS = [...];"
        assert all(a["t"] <= b["t"] for a, b in zip(ks, ks[1:])), f"{path.name}: KEYS out of time order"
        if not any(k.get(a, 0) for k in ks for a in ("rx", "ry", "rz")):
            continue
        tilted.append(path.stem)
        steep = max(abs(k.get(a, 0)) for k in ks for a in ("rx", "ry", "rz"))
        assert steep <= TILT, f"{path.name}: a key tilts {steep} degrees; tilt at most {TILT}"
        m = re.search(r"const READ = ([\d.]+);", html)
        assert m, f"{path.name} tilts the page, so it needs const READ = <seconds>; the time the voice reads the page"
        worst = tilt_after(ks, float(m.group(1)))
        assert worst < FLAT, f"{path.name}: the page is still {worst} degrees off flat at READ {m.group(1)}s; settle under {FLAT}"
    # Both tilt recipes exist and really tilt (a flat copy would pass the rule by doing nothing).
    assert {"rail-tilt", "lean-scroll"} <= set(tilted), tilted
    print("ok")


if __name__ == "__main__":
    main()
