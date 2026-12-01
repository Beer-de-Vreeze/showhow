"""Self-check for person.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_person.py"""
import importlib.util
import json
import tempfile
from pathlib import Path

from cast import STARTERS, check
from person import HAIR, ROLES, SKIN, STYLES, build, main, write

PARTS = ('id="head"', 'id="hair"', 'id="arm-l"', 'id="arm-r"', 'id="leg-l"', 'id="leg-r"', 'id="eyes"',
         'id="mouth-smile"', 'id="mouth-open" opacity="0"', 'id="mouth-flat" opacity="0"', 'id="mouth-frown" opacity="0"')


def run() -> None:
    with tempfile.TemporaryDirectory() as t:
        out = Path(t)
        # every style x role is a valid kit with every part the moves use, and the default style is geo
        for style in STYLES:
            for role in ROLES:
                kit = write(out, f"{style}-{role}", style, role, 3, "black")
                assert check(kit) == [], (style, role, check(kit))
                svg = (kit / "character.svg").read_text(encoding="utf-8")
                assert all(p in svg for p in PARTS), (style, role)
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
        assert json.loads((STARTERS / name / "cast.json").read_text(encoding="utf-8"))["style"] == "geo", name
    print("ok")


if __name__ == "__main__":
    run()
