"""Self-check for prop.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_prop.py"""
import importlib.util
import re
import tempfile
from pathlib import Path

from prop import LIBRARY, SETS, inject, load, load_set, main

# the office props and their states, from the spec ("Props" in #74); single-state props have the state "default"
SPEC = {"desk": ["default"], "monitor": ["unlocked", "locked"], "laptop": ["open", "closed"], "sticky-note": ["default"],
        "papers": ["loose", "stacked"], "drawer": ["open", "closed", "locked"], "phone": ["default"], "badge": ["default"],
        "printer": ["empty", "page-left"], "shredder-bin": ["default"], "whiteboard": ["written", "wiped"],
        "door": ["open", "closed"]}


def check_cli(folder: Path) -> tuple[int, list[str]]:
    """What a user sees from `prop.py check <folder>`: the exit code and the printed lines."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(["check", str(folder)])
    return code, buf.getvalue().splitlines()


def run() -> None:
    # the office library holds the spec's 12 props, each with the spec's states ("Props" in #74), and each passes the check
    for name, states in SPEC.items():
        assert check_cli(LIBRARY / name) == (0, ["PASS"]), (name, check_cli(LIBRARY / name))
        assert load(LIBRARY / name)[2]["states"] == states, (name, load(LIBRARY / name)[2]["states"])
    assert sorted(load_set("office")[2]["props"]) == sorted(SPEC)

    # the committed props and set are exactly what make_props.py builds: no hand edits
    spec = importlib.util.spec_from_file_location("make_props", LIBRARY / "make_props.py")
    make_props = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make_props)
    with tempfile.TemporaryDirectory() as t:
        built = make_props.build_all(Path(t) / "props", Path(t) / "sets")
        assert sorted(d.name for d in built) == sorted([*SPEC, "office"]), [d.name for d in built]
        for d in built:
            home = SETS if d.parent.name == "sets" else LIBRARY
            for f in d.iterdir():
                committed = home / d.name / f.name
                assert committed.is_file() and f.read_text(encoding="utf-8") == committed.read_text(encoding="utf-8"), \
                    f"{committed} differs from make_props.py; re-run it"

    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        good = (LIBRARY / "monitor" / "prop.svg").read_text(encoding="utf-8")
        meta = (LIBRARY / "monitor" / "prop.json").read_text(encoding="utf-8")

        def broken(name: str, extra: str) -> tuple[int, list[str]]:
            """The shipped monitor with one shape added to its unlocked state."""
            d = root / name
            d.mkdir()
            (d / "prop.svg").write_text(good.replace('<g id="state-unlocked">', '<g id="state-unlocked">' + extra), encoding="utf-8")
            (d / "prop.json").write_text(meta, encoding="utf-8")
            return check_cli(d)

        # a stroke-only shape fails, and the line names that shape
        code, lines = broken("stroke", '<circle id="ring" cx="50" cy="50" r="20" style="fill:none;stroke:var(--ink)"/>')
        assert code == 1 and len(lines) == 1 and lines[0].startswith("FAIL") and 'id="ring"' in lines[0] and "fill" in lines[0], lines
        # a hex colour fails, naming the colour
        code, lines = broken("hex", '<rect x="0" y="0" width="9" height="9" style="fill:#ff0000"/>')
        assert code == 1 and len(lines) == 1 and lines[0].startswith("FAIL") and "#ff0000" in lines[0], lines
        # a script fails
        code, lines = broken("script", "<script>alert(1)</script>")
        assert code == 1 and len(lines) == 1 and lines[0].startswith("FAIL") and "scripts" in lines[0], lines
        # an outside link fails
        code, lines = broken("link", '<image href="https://example.test/a.png" width="9" height="9"/>')
        assert code == 1 and len(lines) == 1 and lines[0].startswith("FAIL") and "outside links" in lines[0], lines

        # inject: a monitor placeholder starting locked shows the locked group and hides the unlocked one
        comp = root / "comp"
        (comp / "compositions").mkdir(parents=True)
        scene = comp / "compositions" / "s1.html"
        scene.write_text('<template><svg id="s1m" data-prop="monitor" data-state="locked"></svg></template>', encoding="utf-8")
        assert inject(comp) == 1
        html = scene.read_text(encoding="utf-8")
        assert re.search(r'<g id="s1m-state-locked">', html), html[:400]
        assert re.search(r'<g id="s1m-state-unlocked" opacity="0">', html), html[:400]

        # inject finds a per-video prop in <composition>/props/<name>/, as the plan gate does; a library prop of that name wins
        own = comp / "props"
        (own / "stapler").mkdir(parents=True)
        (own / "stapler" / "prop.svg").write_text(good, encoding="utf-8")
        (own / "stapler" / "prop.json").write_text(meta.replace('"monitor"', '"stapler"'), encoding="utf-8")
        (own / "desk").mkdir()
        (own / "desk" / "prop.svg").write_text(good, encoding="utf-8")
        (own / "desk" / "prop.json").write_text(meta.replace('"monitor"', '"desk"'), encoding="utf-8")
        scene.write_text('<template><svg id="s1s" data-prop="stapler" data-state="locked"></svg><svg id="s1d" data-prop="desk"></svg></template>', encoding="utf-8")
        assert inject(comp) == 2
        html = scene.read_text(encoding="utf-8")
        assert re.search(r'<g id="s1s-state-locked">', html), html[:400]
        assert 'data-states="default"' in html and "s1d-state-unlocked" not in html, html[-600:]
    print("ok")


if __name__ == "__main__":
    run()
