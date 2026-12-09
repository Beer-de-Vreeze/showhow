"""Self-check for check_fixture.py's snapshot pair and its diff. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_check_fixture.py
"""

import json
import shutil
import tempfile
from pathlib import Path

import check_fixture

from PIL import Image

from check_fixture import caption_contrast, changed_pixels, check, snapshot_pair


def main() -> None:
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        a = Image.new("RGB", (40, 30), (243, 236, 221))
        a.save(d / "same.png")
        b = a.copy()
        b.putpixel((5, 5), (35, 32, 27))
        b.save(d / "one.png")

        assert changed_pixels(d / "same.png", d / "same.png") == 0
        assert changed_pixels(d / "same.png", d / "one.png") == 1
        b.putpixel((6, 5), (243, 236, 222))  # one channel off by one still counts
        b.save(d / "x.png")
        assert changed_pixels(d / "same.png", d / "x.png") == 2

        Image.new("RGB", (41, 30)).save(d / "wide.png")
        try:
            changed_pixels(d / "same.png", d / "wide.png")
        except SystemExit as e:
            assert "size" in str(e), e
        else:
            raise AssertionError("stills of different sizes must fail, not compare")

        # The pair is the first and the last --at time, in --at order even past 10 stills (the --json envelope's
        # order, not the file names'), taken by render.write_stills with --no-browser-gpu (SwiftShader).
        calls = []

        def snapshot(cmd):
            calls.append(cmd)
            dest = Path(cmd[cmd.index("-o") + 1])
            dest.mkdir(parents=True, exist_ok=True)
            frames = []
            for i, at in enumerate(cmd[cmd.index("--at") + 1].split(",")):
                p = dest / f"frame-{i}-at-{at}s.png"  # unpadded: frame-10 sorts before frame-2 as text
                p.write_text(f"{i}", encoding="utf-8")
                frames.append({"path": str(p), "time": float(at)})
            return 0, json.dumps({"ok": True, "frames": frames, "contactSheets": []}) + "\n"
        at = "3," + ",".join(str(n) for n in range(4, 14)) + ",3"
        first, last = snapshot_pair(d / "comp", at, d / "stills", run=snapshot)
        assert (first.read_text(encoding="utf-8"), last.read_text(encoding="utf-8")) == ("0", "11"), (first, last)
        assert "--no-browser-gpu" in calls[0], calls

        try:
            snapshot_pair(d / "comp", "3,10,4", d / "stills", run=snapshot)
        except SystemExit as e:
            assert "same time" in str(e), e
        else:
            raise AssertionError("the first and last stills must be at the same time")

        # A recipe fixture runs the pinned hyperframes check on the staged composition; a lint error fails the fixture.
        seen = []
        assert check(d / "comp", run=lambda cmd: (seen.append(cmd), (0, "Check passed"))[1])
        assert not check(d / "comp", run=lambda cmd: (1, "template_literal_selector"))
        assert "check" in seen[0] and str(d / "comp") in seen[0], seen
        # a vertical copy fails on HyperFrames' outside_safe_zone warning, which alone does not fail `check`
        unsafe = json.dumps({"ok": True, "layout": {"findings": [{"code": "outside_safe_zone", "text": "Deal ends", "message": "is outside the safe area: TikTok (left edge)."}]}})
        assert check(d / "comp", run=lambda cmd: (0, unsafe))
        assert not check(d / "comp", run=lambda cmd: (0, unsafe), vertical=True)
        assert check(d / "comp", run=lambda cmd: (0, json.dumps({"ok": True, "layout": {"findings": []}})), vertical=True)
        assert "--json" in seen[0], seen

        # --captions reads the caption band of a still taken mid-cue: the plate is its most common colour, the ink
        # its darkest, the grey the most common colour between them. Anything above the band is ignored.
        paper, ink, grey = (243, 236, 221), (35, 32, 27), (110, 105, 97)  # kit.grey for the house theme
        c = Image.new("RGB", (100, 100), paper)
        for x in range(10, 30):
            for y in range(85, 95):
                c.putpixel((x, y), ink)
        for x in range(40, 70):
            for y in range(85, 95):
                c.putpixel((x, y), grey)
        c.putpixel((50, 10), (0, 0, 0))  # a black pixel above the band is not the ink
        c.save(d / "cap.png")
        ink_r, grey_r = caption_contrast(d / "cap.png")
        assert 13 < ink_r < 15 and 4.5 <= grey_r < 5, (ink_r, grey_r)
        for x in range(40, 70):
            for y in range(85, 95):
                c.putpixel((x, y), (150, 146, 140))  # a 25% grey: under 4.5:1
        c.save(d / "light.png")
        assert caption_contrast(d / "light.png")[1] < 4.5
        Image.new("RGB", (100, 100), paper).save(d / "none.png")  # the kit threw, so no caption was drawn
        assert caption_contrast(d / "none.png") == (1.0, 1.0)

        # --format runs hyperframes check on every format's resized copy, not only on the landscape composition.
        (d / "fixtures" / "rail-window").mkdir(parents=True)
        (d / "fixtures" / "rail-window" / "index.html").write_text("<html></html>", encoding="utf-8")
        checked = []

        def fake_stage(comp, theme):
            (comp / "assets" / "recipes").mkdir(parents=True)
            (comp / "assets" / "recipes" / "rail-window.html").write_text("<template></template>", encoding="utf-8")
        patches = {"HERE": d, "stage": fake_stage, "resolve": lambda theme: None, "inject": lambda comp, cast: None,
                   "size_copy": lambda comp, target, fmt: shutil.copytree(comp, target),
                   "snapshot_pair": lambda comp, at, stills: (d / "same.png", d / "same.png"),
                   "check": lambda comp, vertical=False: checked.append(comp.relative_to(d / "out" / "rail-window").as_posix()) or comp.parent.name != "feed"}
        saved, render_saved = {k: getattr(check_fixture, k) for k in patches}, check_fixture.render
        try:
            for k, v in patches.items():
                setattr(check_fixture, k, v)
            assert check_fixture.main(["rail-window", "--format", "landscape,feed,vertical"]) == 1  # the feed copy fails its check
            assert checked == ["landscape/composition", "feed/composition", "vertical/composition"], checked
            checked.clear()
            assert check_fixture.main(["rail-window"]) == 0 and checked == ["composition"], checked
            # --render renders half a second of each copy through render.py; a scene script that throws only in the
            # render (render.py exits naming it) fails the fixture.
            rendered = []

            def fake_render(comp, out, work, extra=None):
                rendered.append((comp.parent.name, extra))
                if comp.parent.name == "vertical":
                    raise SystemExit("render failed: a scene script threw")
            check_fixture.render = fake_render
            check_fixture.check = lambda comp, vertical=False: True
            assert check_fixture.main(["rail-window", "--format", "landscape,vertical", "--render"]) == 1
            assert rendered == [("landscape", ["--end", "0.5"]), ("vertical", ["--end", "0.5"])], rendered
            rendered.clear()
            assert check_fixture.main(["rail-window", "--format", "landscape"]) == 0 and rendered == [], rendered
        finally:
            check_fixture.render = render_saved
            for k, v in saved.items():
                setattr(check_fixture, k, v)
    print("ok")


if __name__ == "__main__":
    main()
