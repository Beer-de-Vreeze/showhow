"""Stage a fixture and check it draws every frame from t alone.

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/check_fixture.py <fixture> [--theme showhow] [--at 3,10,3]
      [--format landscape,feed,vertical]

Copies scripts/fixtures/<fixture> to scripts/out/<fixture>/composition, stages it with stage.py, snapshots it
with the pinned HyperFrames (SwiftShader, --no-browser-gpu) at the given times, and diffs the first and the
last still, which must be the same time: any changed pixel is hidden state. Prints the count and exits 1 if
it is not 0. The stills stay in scripts/out/<fixture>/stills for a look.
A fixture named after a recipe (assets/recipes/<fixture>.html) gets the staged recipe copied to
compositions/<fixture>.html, the step the agent takes, and must pass `hyperframes check` there (lint, layout,
contrast), as the agent's composition must before its stills. --format checks resized copies (render.size_copy, as
render.py makes them) instead, each with `hyperframes check` and its stills in scripts/out/<fixture>/<format>/stills.
--render also renders the first half second of each copy through render.py, which fails when a scene script throws there: only the
render lays every scene out at once, so a script that measures layout can pass `check` and the snapshots and still throw in it
(about 20s a format; run it on scenario-demo before a release, scripts/fixtures/scenario-demo/README.md).
--captions also checks the caption band of the first still, taken mid-cue on a plain ground: the ink and the grey of
the unspoken words must each have at least 4.5:1 on the plate (design-floor.md), and the grey must not be the ink.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops

from cast import inject
from prop import inject as inject_props
from render import envelope, parse_formats, render, size_copy, write_stills
from tools import hyperframes, run_cli
from video_gates import KEEP_ABOVE_CAPTIONS
from stage import contrast, resolve, stage

HERE = Path(__file__).resolve().parent


def snapshot_pair(comp: Path, at: str, stills: Path, run=run_cli) -> tuple[Path, Path]:
    """Snapshots of comp at the --at times (render.write_stills, SwiftShader), and the first and last, which must share a time."""
    times = [float(t) for t in at.split(",")]
    if len(times) < 2 or times[0] != times[-1]:
        raise SystemExit(f"--at {at}: the first and last snapshot must be the same time")
    os.environ.setdefault("npm_config_yes", "true")  # npx fetches the pinned version without a prompt nobody would see
    write_stills(comp, times, stills, run=run, extra=["--no-browser-gpu"])
    return stills / "scene-01.png", stills / f"scene-{len(times):02d}.png"


def check(comp: Path, run=run_cli, vertical: bool = False) -> bool:
    """`hyperframes check --json` on the staged composition, pinned like the render; prints its report when it fails.
    A vertical (9:16) copy also fails on any outside_safe_zone finding: HyperFrames only warns, so `check` passes text the
    platforms' controls cover (step-4-deliver.md: a vertical video ships with none)."""
    code, out = run(hyperframes("check", comp, "--no-browser-gpu", "--json"))
    report = envelope(out)
    unsafe = [f for f in report.get("layout", {}).get("findings", []) if f.get("code") == "outside_safe_zone"]
    print(f"{comp.parent.name}: hyperframes check {'passed' if code == 0 else 'FAILED'}, {len(unsafe)} outside_safe_zone")
    if code:
        print(out[-4000:])
    for f in unsafe if vertical else []:
        print(f"  outside_safe_zone: {f.get('text', '')!r}: {f.get('message', '')}")
    return code == 0 and not (vertical and unsafe)


def changed_pixels(a: Path, b: Path) -> int:
    with Image.open(a) as x, Image.open(b) as y:
        if x.size != y.size:
            raise SystemExit(f"stills differ in size: {a.name} {x.size}, {b.name} {y.size}")
        r, g, b = ImageChops.difference(x.convert("RGB"), y.convert("RGB")).split()
    # A pixel is changed when any channel differs: the per-pixel channel maximum is above 0.
    most = ImageChops.lighter(ImageChops.lighter(r, g), b)
    return most.width * most.height - most.histogram()[0]


def caption_contrast(still: Path) -> tuple[float, float]:
    """(ink, grey) contrast on the plate in the caption band of a still on a plain ground: the plate is the band's
    most common colour, the ink its darkest, the grey the most common colour clearly off the plate that is not the ink
    (glyph edges spread over many colours, a word's fill is one)."""
    with Image.open(still) as im:
        w, h = im.size
        band = im.convert("RGB").crop((0, int(h * KEEP_ABOVE_CAPTIONS["landscape" if w >= h else "portrait"]), w, h))
    colours = sorted(band.getcolors(w * h), reverse=True)
    plate = colours[0][1]
    ink = min((c for _, c in colours), key=lambda c: -contrast(c, plate))
    # No caption drawn (the kit threw at build time) leaves only the plate: 1:1, a failure, not a crash.
    grey = next((c for _, c in colours if c != ink and contrast(c, plate) >= 1.5), plate)
    return contrast(ink, plate), contrast(grey, plate)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fixture", help="a folder name in scripts/fixtures")
    p.add_argument("--theme", default="showhow")
    p.add_argument("--at", default="3,10,3", help="snapshot times; the first and last must match")
    p.add_argument("--format", help="a comma list of formats to check as resized copies, as render.py makes them")
    p.add_argument("--render", action="store_true", help="also render the first 0.5s of each copy and fail on a scene script error")
    p.add_argument("--captions", action="store_true", help="also check the ink and grey caption contrast on the first still")
    args = p.parse_args(argv)
    src = HERE / "fixtures" / args.fixture
    if not (src / "index.html").is_file():
        raise SystemExit(f"no fixture {args.fixture!r}: {src} has no index.html")
    out = HERE / "out" / args.fixture
    shutil.rmtree(out, ignore_errors=True)  # only ever scripts/out/<fixture>, which this script writes
    comp = out / "composition"
    shutil.copytree(src, comp)
    stage(comp, resolve(theme=args.theme))
    # every fixture with characters gets them, from its own cast/ kits or else the starter cast (references/characters.md)
    inject(comp, src / "cast")
    inject_props(comp)  # and the set and props of a scenario fixture
    recipe = comp / "assets" / "recipes" / f"{args.fixture}.html"
    if recipe.is_file():
        (comp / "compositions").mkdir(exist_ok=True)
        shutil.copy2(recipe, comp / "compositions" / recipe.name)
    failed = 0
    for fmt in parse_formats(args.format) if args.format else [None]:
        target, name = (comp, args.fixture) if fmt is None else (out / fmt / "composition", f"{args.fixture} {fmt}")
        if fmt:
            size_copy(comp, target, fmt)
        # each format's copy is checked, as the agent renders each: a layout that only fails in one format (a cast move
        # throwing there, an element leaving that frame) leaves stills that still match, so the diff alone would pass it
        failed += (recipe.is_file() or fmt is not None) and not check(target, vertical=fmt == "vertical")
        first, last = snapshot_pair(target, args.at, target.parent / "stills")
        n = changed_pixels(first, last)
        print(f"{name}: {n} changed pixels between {first.name} and {last.name} (stills in {target.parent / 'stills'})")
        failed += bool(n)
        if args.render:
            try:
                render(target, target.parent / "render.mp4", target.parent / "render-work", extra=["--end", "0.5"])
            except SystemExit as e:
                print(f"{name}: {e}")
                failed += 1
        if args.captions:
            ink, grey = caption_contrast(first)
            ok = ink >= 4.5 and 4.5 <= grey < ink
            print(f"{name}: caption ink {ink:.2f}:1, unspoken grey {grey:.2f}:1 on the plate ({'ok' if ok else 'FAIL, needs 4.5:1 and a grey lighter than the ink'})")
            failed += not ok
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
