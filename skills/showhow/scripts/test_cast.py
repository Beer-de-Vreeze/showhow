"""Self-check for cast.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_cast.py"""
import json
import tempfile
from pathlib import Path

from cast import STARTERS, check, inject

HERE = Path(__file__).resolve().parent
FIXTURE_CAST = HERE / "fixtures" / "cast-demo" / "cast"


def kit(root: Path, name: str, svg: str, meta: dict | None) -> Path:
    k = root / name
    k.mkdir(parents=True)
    (k / "character.svg").write_text(svg, encoding="utf-8")
    if meta is not None:
        (k / "cast.json").write_text(json.dumps(meta), encoding="utf-8")
    return k


def main() -> None:
    good_meta = {"name": "Bo", "source": "drawn for a test", "licence": "CC0", "pivots": {"arm-r": "30% 6%"}}
    good_svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 200"><g id="head"><circle r="5"/></g><g id="arm-r"><rect/></g></svg>'
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        cast = root / "cast"
        # check: the fixture kit and a minimal kit pass; each problem is named
        assert check(FIXTURE_CAST / "beertje") == [], check(FIXTURE_CAST / "beertje")
        assert check(kit(cast, "bo", good_svg, good_meta)) == []
        for starter in ("blob", "robot", "fox", "person"):
            assert check(STARTERS / starter) == [], (starter, check(STARTERS / starter))
        assert any("head" in p for p in check(kit(cast, "nohead", good_svg.replace('id="head"', 'id="face"'), good_meta)))
        assert any("cast.json" in p for p in check(kit(cast, "nometa", good_svg, None)))
        assert any("unknown part" in p for p in check(kit(cast, "badpivot", good_svg, {**good_meta, "pivots": {"tail": "1% 1%"}})))
        assert any("30% 6%" in p for p in check(kit(cast, "badformat", good_svg, {**good_meta, "pivots": {"arm-r": "left"}})))
        assert any("scripts" in p for p in check(kit(cast, "script", good_svg.replace("</svg>", "<script>x()</script></svg>"), good_meta)))
        assert any("licence" in p for p in check(kit(cast, "nolicence", good_svg, {**good_meta, "licence": ""})))

        # inject: fills the placeholder, prefixes ids, sets viewBox and pivots, keeps other markup
        comp = root / "comp"
        (comp / "compositions").mkdir(parents=True)
        scene = comp / "compositions" / "s1.html"
        scene.write_text('<template><p id="keep">x</p><svg id="s1b" class="c" data-cast="bo"></svg></template>', encoding="utf-8")
        assert inject(comp, cast) == 1
        html = scene.read_text(encoding="utf-8")
        assert 'id="s1b-head"' in html and 'id="s1b-arm-r"' in html and 'id="head"' not in html, html
        assert 'viewBox="0 0 100 200"' in html and '"arm-r": "30% 6%"' in html and 'class="c"' in html and 'id="keep"' in html, html
        # a re-run refreshes in place: same output, no doubled drawing or attributes
        assert inject(comp, cast) == 1 and scene.read_text(encoding="utf-8") == html
        assert html.count("viewBox") == 1 and html.count("<circle") == 1
        # a name with no local kit falls back to the bundled starter cast
        scene.write_text('<svg id="s1f" data-cast="fox"></svg>', encoding="utf-8")
        assert inject(comp, cast) == 1 and 'id="s1f-tail"' in scene.read_text(encoding="utf-8")
        # a missing kit and a placeholder without an id stop with the file named
        for bad, want in (('<svg id="x" data-cast="ghost"></svg>', "no cast kit 'ghost'"), ('<svg data-cast="bo"></svg>', "needs an id")):
            scene.write_text(bad, encoding="utf-8")
            try:
                inject(comp, cast)
                raise AssertionError(f"inject accepted {bad}")
            except SystemExit as e:
                assert want in str(e) and "s1.html" in str(e), e
    print("ok")


if __name__ == "__main__":
    main()
