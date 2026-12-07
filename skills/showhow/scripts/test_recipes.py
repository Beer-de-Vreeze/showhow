"""Self-check for the layout recipes' camera keys (assets/recipes/*.html). Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_recipes.py

A page tilts at most TILT degrees, and is read only once it is nearly flat: from a recipe's READ time on, every
camera angle (rx, ry, rz) is under FLAT degrees (the tilt rule in references/promo.md). Checked on the keys, not
on a still: the camera mixes each angle linearly between two keys, so a segment never leaves the range of its two
keys, and the keys are what the agent fills.
A screen recipe (one page camera) is full bleed: its viewport is the frame (`.sh-cam { inset: 0; }`) and every
landscape key fills it, the page running off at least two edges. Selectors are plain strings: `hyperframes check`
rejects a template literal in a querySelector (template_literal_selector).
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


def edges_bled(k: dict, page: tuple[int, int], frame: tuple[int, int] = (1920, 1080)) -> int:
    """How many frame edges the page runs off at key k, ignoring tilt: (cx, cy) sits at the frame centre plus (ox, oy)."""
    (pw, ph), (fw, fh), z = page, frame, k["z"]
    left, top = fw / 2 + k.get("ox", 0) - k["cx"] * z, fh / 2 + k.get("oy", 0) - k["cy"] * z
    return (left < 0) + (left + pw * z > fw) + (top < 0) + (top + ph * z > fh)


def main() -> None:
    # The check itself: a camera still at 10 degrees at the read time fails, one under 4 by then passes.
    ks = [{"t": 0, "ry": -20}, {"t": 2, "ry": -3}, {"t": 8, "ry": -2}]
    assert tilt_after(ks, 2.0) == 3 and tilt_after(ks, 5.0) == 3
    assert tilt_after(ks, 1.0) == 20  # read mid-move: the segment still starts at -20

    # A key centred on a page that fits inside the frame runs off no edge; one pushed in runs off all four.
    assert edges_bled({"cx": 720, "cy": 650, "z": 0.8}, (1440, 1300)) == 0
    assert edges_bled({"cx": 720, "cy": 650, "z": 2}, (1440, 1300)) == 4
    assert edges_bled({"cx": 720, "cy": 650, "z": 1, "ox": 400}, (1440, 1300)) == 3  # off the right, top and bottom

    tilted, full_bleed = [], []
    for path in sorted(RECIPES.glob("*.html")):
        html = path.read_text(encoding="utf-8")
        ks = keys(html)
        assert not re.search(r"querySelector(All)?\(`|`[^`]*\$\{", html), f"{path.name}: a template literal selector; hyperframes check rejects it, use plain strings"
        # A wrong FILL image path rejects the decode: the scene must fail with a named error, not silently keep no timeline.
        assert "decode()" not in html or re.search(r"\}, \(e\) => \{\s*throw new Error\(\"showhowKit: \" \+ ROOT", html), f"{path.name}: the image wait needs a rejection handler that throws a named error"
        if html.count('class="sh-cam"') == 1:
            full_bleed.append(path.stem)
            cams = re.findall(r"\.sh-cam \{([^}]*)\}", html)
            assert cams and all(re.search(r"\binset: 0;", c) and not re.search(r"\b(left|top|right|bottom|width|height):", c) for c in cams), f"{path.name}: the page camera's viewport must be the frame (.sh-cam {{ inset: 0; }}), in every format"
            page = tuple(map(int, re.search(r"\.sh-cam-page \{ width: (\d+)px; height: (\d+)px; \}", html).groups()))
            # Feed and vertical keep the landscape keys with a portrait zoom, which can show a page edge or an empty band:
            # kit.cam's cover option moves each portrait key the least so the page covers the frame (test_kit.mjs).
            assert re.search(r"kit\.cam\([^;]*\{ cover: !!f \}\)", html), f"{path.name}: call kit.cam with {{ cover: !!f }} so the page covers the frame on feed and vertical"
            for k in ks:
                assert edges_bled(k, page) >= 2, f"{path.name}: the key at {k['t']}s shows the page inside the frame; zoom in so it runs off at least two edges"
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
    assert {"rail-window", "rail-tilt", "lean-scroll", "slam"} <= set(full_bleed), full_bleed
    print("ok")


if __name__ == "__main__":
    main()
