"""Self-check for person.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_person.py"""
import importlib.util
import json
import re
import tempfile
from pathlib import Path

from cast import STARTERS, check
from person import HAIR, ROLES, SKIN, STYLES, build, main, write

PARTS = ('id="head"', 'id="hair"', 'id="arm-l"', 'id="arm-r"', 'id="leg-l"', 'id="leg-r"', 'id="eyes"',
         'id="mouth-smile"', 'id="mouth-open" opacity="0"', 'id="mouth-flat" opacity="0"', 'id="mouth-frown" opacity="0"',
         # the face and hand shapes showhow-cast.js swaps (brows, eyes, hand); the first of each shows at rest
         'id="brows-flat"', 'id="brows-up" opacity="0"', 'id="brows-worry" opacity="0"',
         'id="eyes-dot"', 'id="eyes-wide" opacity="0"', 'id="eyes-squint" opacity="0"', 'id="eyes-closed" opacity="0"',
         *(p for s in "lr" for p in (f'id="hand-{s}-open"', f'id="hand-{s}-grip" opacity="0"', f'id="hand-{s}-point" opacity="0"')))


def inside(svg: str, group: str, part: str) -> bool:
    """True when <g id="part"> sits inside <g id="group">: the shapes move with the head or the arm."""
    start = svg.index(f'<g id="{group}"')
    depth = 0
    for m in re.finditer(r"<g\b|</g>", svg[start:]):
        depth += 1 if m.group(0) == "<g" else -1
        if depth == 0:
            return f'id="{part}"' in svg[start:start + m.end()]
    return False


def run() -> None:
    with tempfile.TemporaryDirectory() as t:
        out = Path(t)
        # every style x role is a valid kit with every part the moves use, and the default style is geo
        for style in STYLES:
            for role in ROLES:
                kit = write(out, f"{style}-{role}", style, role, 3, "black")
                assert check(kit) == [], (style, role, check(kit))
                svg = (kit / "character.svg").read_text(encoding="utf-8")
                assert all(p in svg for p in PARTS), (style, role, [p for p in PARTS if p not in svg])
                assert inside(svg, "head", "brows-up") and inside(svg, "eyes", "eyes-wide"), (style, role)
                assert inside(svg, "arm-l", "hand-l-grip") and inside(svg, "arm-r", "hand-r-point"), (style, role)
                assert SKIN[3] in svg and HAIR["black"] in svg, (style, role)
                assert "var(--accent)" in svg and "<script" not in svg, (style, role)
        # roles show their layers
        assert 'id="glasses"' in build(role="librarian") and 'id="glasses"' not in build(role="plain")
        assert "#7A9E7E" in build(role="librarian")  # the book stack
        # the CLI defaults to geo and plain, and writes the meta the docs promise
        assert main(["sam", "--out", str(out)]) == 0
        meta = json.loads((out / "sam" / "cast.json").read_text(encoding="utf-8"))
        assert meta["style"] == "geo" and meta["role"] == "plain" and meta["licence"].startswith("CC0"), meta
        try:
            build(role="astronaut")
            raise AssertionError("an unknown role was accepted")
        except KeyError:
            pass
    # the committed starter cast is exactly what make_starters.py builds: no hand edits, no drift from ROLES
    spec = importlib.util.spec_from_file_location("make_starters", STARTERS / "make_starters.py")
    starters = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(starters)
    with tempfile.TemporaryDirectory() as t:
        for kit in starters.build_all(Path(t)):
            for f in ("character.svg", "cast.json"):
                fresh, committed = (kit / f).read_text(encoding="utf-8"), (STARTERS / kit.name / f).read_text(encoding="utf-8")
                assert fresh == committed, f"assets/cast/{kit.name}/{f} differs from make_starters.py; re-run it"
    # the shipped Geometric people pass the kit check
    for name in ("person", "librarian", "developer", "nurse", "presenter"):
        assert check(STARTERS / name) == [], (name, check(STARTERS / name))
        assert all(p in (STARTERS / name / "character.svg").read_text(encoding="utf-8") for p in PARTS), name
        assert json.loads((STARTERS / name / "cast.json").read_text(encoding="utf-8"))["style"] == "geo", name
    print("ok")


if __name__ == "__main__":
    run()
