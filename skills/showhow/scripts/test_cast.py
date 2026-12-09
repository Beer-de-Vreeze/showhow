"""Self-check for cast.py. Run: uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_cast.py"""
import json
import tempfile
from pathlib import Path

from cast import STARTERS, check, inject, write

HERE = Path(__file__).resolve().parent
FIXTURE_CAST = STARTERS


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
        # check: the fixture kit and a minimal kit pass; each problem is named. Neither has the optional face and hand shapes
        # (brows-*, eyes-*, hand-*, which person.py draws): a kit without them still passes.
        assert not any(p in good_svg + (STARTERS / "bear" / "character.svg").read_text(encoding="utf-8") for p in ("brows-", "eyes-", "hand-"))
        assert check(FIXTURE_CAST / "bear") == [], check(FIXTURE_CAST / "bear")
        assert check(kit(cast, "bo", good_svg, good_meta)) == []
        for starter in ("blob", "robot", "fox", "person", "bear", "owl"):
            assert check(STARTERS / starter) == [], (starter, check(STARTERS / starter))
        assert any("head" in p for p in check(kit(cast, "nohead", good_svg.replace('id="head"', 'id="face"'), good_meta)))
        assert any("cast.json" in p for p in check(kit(cast, "nometa", good_svg, None)))
        assert any("unknown part" in p for p in check(kit(cast, "badpivot", good_svg, {**good_meta, "pivots": {"tail": "1% 1%"}})))
        assert any("30% 6%" in p for p in check(kit(cast, "badformat", good_svg, {**good_meta, "pivots": {"arm-r": "left"}})))
        assert any("scripts" in p for p in check(kit(cast, "script", good_svg.replace("</svg>", "<script>x()</script></svg>"), good_meta)))
        assert any("licence" in p for p in check(kit(cast, "nolicence", good_svg, {**good_meta, "licence": ""})))
        # wrong shapes are named problems, not crashes
        assert any("pivots must be an object" in p for p in check(kit(cast, "listpivots", good_svg, {**good_meta, "pivots": ["50% 50%"]})))
        (cast / "arr").mkdir()
        (cast / "arr" / "character.svg").write_text(good_svg, encoding="utf-8")
        (cast / "arr" / "cast.json").write_text("[]", encoding="utf-8")
        assert any("must be an object" in p for p in check(cast / "arr"))
        # outside links are refused in either quote style
        for link in ("<a href='https://x.test'/>", '<image href = "https://x.test/a.png"/>'):
            assert any("outside links" in p for p in check(kit(cast, f"link{len(link)}", good_svg.replace("</svg>", link + "</svg>"), good_meta))), link
        # and the other ways in: a src, a foreignObject, a CSS @import, a url() that is not url(#...); url(#id) is drawing
        for i, way in enumerate(('<image src="https://x.test/a.png"/>', "<foreignObject><p>x</p></foreignObject>",
                                 "<style>@import url(x.css);</style>", '<rect style="filter:url( https://x.test/f.svg#a)"/>')):
            assert any("outside links" in p for p in check(kit(cast, f"way{i}", good_svg.replace("</svg>", way + "</svg>"), good_meta))), way
        assert check(kit(cast, "inside", good_svg.replace("</svg>", '<rect style="filter:url(#blur)"/><rect fill="url( \'#g\')"/></svg>'), good_meta)) == []

        # write: the one writer of cast.json; its name is the folder name, and a bad kit is refused
        w = write(root / "written", "zed", good_svg, {k: v for k, v in good_meta.items() if k != "name"})
        assert check(w) == [] and json.loads((w / "cast.json").read_text(encoding="utf-8"))["name"] == "zed"
        try:
            write(root / "written", "bad", good_svg.replace('id="head"', 'id="face"'), good_meta)
            raise AssertionError("write accepted a kit without a head")
        except ValueError as e:
            assert "head" in str(e), e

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
        # a raised arm leaves the viewBox: the svg lets it overflow instead of clipping it, once
        assert html.count('overflow="visible"') == 1, html
        # internal href references follow their prefixed ids
        use_svg = good_svg.replace("</svg>", '<defs><path id="p" d="M0 0"/></defs><use href="#p"/></svg>')
        kit(cast, "user", use_svg, good_meta)
        scene.write_text('<svg id="u1" data-cast="user"></svg>', encoding="utf-8")
        assert inject(comp, cast) == 1 and 'href="#u1-p"' in scene.read_text(encoding="utf-8")
        # a name with no local kit falls back to the bundled starter cast
        scene.write_text('<svg id="s1f" data-cast="fox"></svg>', encoding="utf-8")
        assert inject(comp, cast) == 1 and 'id="s1f-tail"' in scene.read_text(encoding="utf-8")
        # a missing kit and a placeholder without an id stop with the file named
        for bad, want in (('<svg id="x" data-cast="ghost"></svg>', "no cast kit 'ghost'"), ('<svg data-cast="bo"></svg>', "needs an id"),
                          ('<svg data-cast="bo" id="b1"/><p id="keep"></p><svg id="b2" data-cast="bo"></svg>', '<svg data-cast="bo" id="b1"/> is self-closing')):
            scene.write_text(bad, encoding="utf-8")
            try:
                inject(comp, cast)
                raise AssertionError(f"inject accepted {bad}")
            except SystemExit as e:
                assert want in str(e) and "s1.html" in str(e), e
    print("ok")


if __name__ == "__main__":
    main()
