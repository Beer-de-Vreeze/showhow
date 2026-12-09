"""Self-check for the render wrapper. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_render.py
"""

import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from render import normalize_loudness, parse, parse_formats, render, render_formats

MEASUREMENT = """[Parsed_loudnorm_0 @ 0x1]
{
	"input_i" : "-23.40",
	"input_tp" : "-4.10",
	"input_lra" : "6.20",
	"input_thresh" : "-33.90",
	"output_i" : "-16.00",
	"target_offset" : "0.30"
}
"""


class FakeFfmpeg:
    """Stands in for ffprobe and ffmpeg: answers each by its role and writes the normalised file."""

    def __init__(self, probe: str = "1\n", measure: tuple[int, str] = (0, MEASUREMENT), write: tuple[int, bytes] = (0, b"norm")):
        self.probe, self.measure, self.write = probe, measure, write
        self.calls: list[list[str]] = []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        if "-select_streams" in cmd:
            return 0, self.probe
        if "null" in cmd:
            return self.measure
        code, data = self.write
        if data:
            Path(cmd[-1]).write_bytes(data)
        return code, "done\n"


class FakeRunner:
    """Stands in for the HyperFrames CLI: records each command and writes `size` bytes to the mp4."""

    def __init__(self, out: Path, code: int, size: int | None, text: str = "frame 1/90\nencode done\n"):
        self.out, self.code, self.size, self.text = out, code, size, text
        self.calls: list[list[str]] = []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        if self.size is not None:
            self.out.write_bytes(b"x" * self.size)
        return self.code, self.text


ROOT_HTML = '<html><body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1920" data-height="1080"></div></body></html>'


class PerOutputRunner:
    """Fake CLI for several formats: writes the mp4 named by --output unless its name contains an entry of `fail`."""

    def __init__(self, fail: tuple[str, ...] = ()):
        self.fail, self.calls, self.roots = fail, [], []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        out = Path(cmd[cmd.index("--output") + 1])
        root = re.search(r"<[^>]*data-composition-id[^>]*>", (Path(cmd[3]) / "index.html").read_text(encoding="utf-8")).group(0)
        self.roots.append(tuple(re.search(rf'data-{k}="[^"]*"', root).group(0) for k in ("width", "height", "format")))
        if any(f in out.name for f in self.fail):
            return 1, f"Error: chrome crashed on {out.name}\n"
        out.write_bytes(b"x" * 32)
        return 0, "encode done\n"


def expect_exit(fn, text: str) -> None:
    try:
        fn()
    except SystemExit as e:
        assert e.code != 0 and text in str(e), e
        return
    raise AssertionError(f"expected a non-zero exit containing {text!r}")


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        comp, work, out = root / "composition", root / "work", root / "video.mp4"
        comp.mkdir()

        # missing_composition_fails_fast: no index.html means no render call and no retry.
        never = FakeRunner(out, 0, 1024)
        expect_exit(lambda: render(comp, out, work, run=never), "no index.html")
        assert never.calls == [], never.calls
        (comp / "index.html").write_text("<html></html>", encoding="utf-8")

        # retry_then_success: a first failure is retried once and the second attempt counts.
        class Flaky(FakeRunner):
            def __call__(self, cmd):
                self.calls.append(cmd)
                if len(self.calls) == 1:
                    return 1, "Error: browser closed\n"
                self.out.write_bytes(b"x" * 64)
                return 0, "encode done\n"
        flaky = Flaky(out, 0, None)
        render(comp, out, work, run=flaky)
        assert len(flaky.calls) == 2 and out.stat().st_size == 64, flaky.calls
        assert "browser closed" in (work / "render.log").read_text(encoding="utf-8")
        out.unlink()

        # writes_mp4: one call, returns, log keeps the CLI output.
        ok = FakeRunner(out, 0, 1024)
        render(comp, out, work, run=ok)
        assert len(ok.calls) == 1, ok.calls
        assert "encode done" in (work / "render.log").read_text(encoding="utf-8")
        assert "--quiet" not in ok.calls[0]
        assert "--experimental-fast-capture=false" not in ok.calls[0]
        out.unlink()

        # missing_mp4_retries_then_fails: retried once, then exits with the log tail.
        missing = FakeRunner(out, 1, None, "Error: chrome crashed\n")
        expect_exit(lambda: render(comp, out, work, run=missing), "chrome crashed")
        assert len(missing.calls) == 2, missing.calls

        # empty_mp4_counts_as_missing: exit 0 with a 0-byte file is still a failure.
        empty = FakeRunner(out, 0, 0)
        expect_exit(lambda: render(comp, out, work, run=empty), "no mp4")
        assert len(empty.calls) == 2, empty.calls
        out.unlink()

        # nonzero_exit_with_mp4_is_failure: a crashed render can leave a truncated file.
        crashed = FakeRunner(out, 4, 512, "Error: worker exited\n")
        expect_exit(lambda: render(comp, out, work, run=crashed), "worker exited")
        assert len(crashed.calls) == 2, crashed.calls
        out.unlink()

        # stale_mp4_is_not_success: an mp4 from an earlier run doesn't prove this render.
        out.write_bytes(b"old" * 100)
        os.utime(out, (0, 0))
        stale = FakeRunner(out, 1, None, "Error: out of memory\n")
        expect_exit(lambda: render(comp, out, work, run=stale), "out of memory")
        assert out.read_bytes() == b"old" * 100, "a failed render must not delete the old video"
        out.unlink()

        # fast_capture_off: the flag reaches the command.
        slow = FakeRunner(out, 0, 1024)
        render(comp, out, work, fast_capture=False, run=slow)
        assert "--experimental-fast-capture=false" in slow.calls[0], slow.calls[0]
        out.unlink()

        # script_error_fails_at_once: HyperFrames renders on past a scene script that threw (the scene then shows no
        # animation, a blank scenario beat) and exits 0; the wrapper fails naming the scene and the error, without a retry.
        threw = FakeRunner(out, 0, 1024, "[Browser:ERROR] [HyperFrames] composition script error: wrong Error: showhowCast: #wr-doer enter at 1.4s would rest partly outside the 1080x1920 frame (inFrame)\n"
                           "[FrameCapture:script_error_isolated] A composition script failed, so its animation was skipped and the render went on: wrong\nencode done\n")
        expect_exit(lambda: render(comp, out, work, run=threw), "wrong Error: showhowCast: #wr-doer enter at 1.4s")
        assert len(threw.calls) == 1, threw.calls
        out.unlink()
        # script_error_async_fails: a throw inside document.fonts.ready (how scenes build) is a page error, not a
        # "composition script error"; HyperFrames' own lines for it (as 0.10.25 prints them) fail the render, naming the scene.
        late = FakeRunner(out, 0, 1024, "[Browser:PAGEERROR] planted async throw\n"
                          "[FrameCapture] Sub-composition timeline wait cut short after 5243ms: script(s) failed (runtime-error:Error: planted async throw)\n"
                          "[FrameCapture:script_error_isolated] A composition script failed, so its animation was skipped and the render went on: wrong (runtime-error:Error: planted async throw [thrown at: hyperframes-composition://body:1317:13]). {\n"
                          '[WARN] Render completed capture with correctness warnings {"warningCodes":["script_error_isolated"]}\nencode done\n')
        expect_exit(lambda: render(comp, out, work, run=late), "wrong (runtime-error:Error: planted async throw")
        expect_exit(lambda: render(comp, out, work, run=late), "planted async throw")
        out.unlink()
        # a timeline script that failed to load is the same failure under another code
        failed_load = FakeRunner(out, 0, 1024, '[WARN] Render completed capture with correctness warnings {"warningCodes":["sub_timeline_script_failure"]}\n')
        expect_exit(lambda: render(comp, out, work, run=failed_load), "sub_timeline_script_failure")
        out.unlink()
        # an ordinary line that merely says "error" (a missing favicon, an encoder note) is not a scene script error
        noisy = FakeRunner(out, 0, 1024, "[Browser:ERROR] Failed to load resource: favicon.ico 404\nencoder: error resilience on\nencode done\n")
        render(comp, out, work, run=noisy)
        out.unlink()

        # extra_flags_pass_through: --docker and --quality reach the CLI unchanged.
        extra = FakeRunner(out, 0, 1024)
        render(comp, out, work, extra=["--docker", "--quality", "high"], run=extra)
        assert extra.calls[0][-3:] == ["--docker", "--quality", "high"], extra.calls[0]

        # multi_format_two_renders: landscape,vertical -> two runs on two copies sized 1920x1080 and 1080x1920.
        fcomp = root / "fcomp"
        fcomp.mkdir()
        original = ROOT_HTML.encode()
        (fcomp / "index.html").write_bytes(original)
        base = root / "multi" / "video.mp4"
        base.parent.mkdir()
        two = PerOutputRunner()
        render_formats(fcomp, base, root / "mwork", parse_formats("landscape,vertical"), run=two)
        assert len(two.calls) == 2, two.calls
        assert [Path(c[3]) for c in two.calls] == [root / "mwork" / "formats" / "landscape", root / "mwork" / "formats" / "vertical"]
        assert two.roots[0] == ('data-width="1920"', 'data-height="1080"', 'data-format="landscape"'), two.roots
        assert two.roots[1] == ('data-width="1080"', 'data-height="1920"', 'data-format="vertical"'), two.roots
        assert (fcomp / "index.html").read_bytes() == original, "the user's composition must not be edited"
        assert sorted(p.name for p in base.parent.iterdir()) == ["video-landscape.mp4", "video-vertical.mp4"]

        # single_format_is_named: --format square alone still writes <video-name>-square.mp4 and logs to work/square,
        # so re-running one failed format of an "all" run lands next to the others.
        one_dir = root / "single"
        one_dir.mkdir()
        one = PerOutputRunner()
        render_formats(fcomp, one_dir / "video.mp4", root / "swork", parse_formats("square"), run=one)
        assert [p.name for p in one_dir.iterdir()] == ["video-square.mp4"] and len(one.calls) == 1
        assert (root / "swork" / "square" / "render.log").is_file()
        assert one.roots[0] == ('data-width="1080"', 'data-height="1080"', 'data-format="square"'), one.roots

        # feed_is_1080x1350: the 4:5 feed copy is sized 1080x1350 and keyed data-format="feed".
        feed_dir = root / "feed"
        feed_dir.mkdir()
        feed = PerOutputRunner()
        render_formats(fcomp, feed_dir / "video.mp4", root / "fwork", parse_formats("feed"), run=feed)
        assert feed.roots[0] == ('data-width="1080"', 'data-height="1350"', 'data-format="feed"'), feed.roots

        # single_quotes_and_sub_compositions_resize: a single-quoted root, a host div and a sub-composition file at the
        # root's size all become 1080x1920 in the vertical copy; an inset at its own size keeps it.
        sub = root / "sub"
        (sub / "compositions").mkdir(parents=True)
        (sub / "index.html").write_text(
            "<div id='root' data-composition-id='main' data-width='1920' data-height='1080'>\n"
            '  <div id="host"\n    data-composition-id="demo" data-composition-src="compositions/demo.html"\n    data-width="1920" data-height="1080"></div>\n'
            '  <div id="inset" data-composition-id="inset" data-width="640" data-height="360"></div></div>', encoding="utf-8")
        (sub / "compositions" / "demo.html").write_text('<template><div id="root" data-composition-id="demo" data-width="1920" data-height="1080"></div></template>', encoding="utf-8")
        render_formats(sub, root / "sub.mp4", root / "subwork", ["vertical"], run=PerOutputRunner())
        vcopy = root / "subwork" / "formats" / "vertical"
        tags = re.findall(r"<[^<>]*data-composition-id[^<>]*>", (vcopy / "index.html").read_text(encoding="utf-8") + (vcopy / "compositions" / "demo.html").read_text(encoding="utf-8"))
        sizes = [tuple(re.search(rf"data-{k}=[\"']([^\"']*)", t).group(1) for k in ("width", "height")) for t in tags]
        assert sizes == [("1080", "1920"), ("1080", "1920"), ("640", "360"), ("1080", "1920")], sizes
        assert 'data-format="vertical"' in tags[0] and "data-format" not in tags[1], tags

        # root_without_size_fails: nothing to rewrite means a clear error and no render.
        nosize = root / "nosize"
        nosize.mkdir()
        (nosize / "index.html").write_text('<div data-composition-id="main"></div>', encoding="utf-8")
        never2 = PerOutputRunner()
        expect_exit(lambda: render_formats(nosize, root / "n.mp4", root / "nwork", ["vertical"], run=never2), "data-width")
        assert never2.calls == []

        # failed_format_keeps_others: vertical fails -> non-zero exit naming vertical, landscape file kept.
        fdir = root / "fail"
        fdir.mkdir()
        bad_run = PerOutputRunner(fail=("vertical",))
        normalised: list[tuple[str, Path]] = []
        expect_exit(lambda: render_formats(fcomp, fdir / "video.mp4", root / "fwork", parse_formats("landscape,vertical"), run=bad_run,
                                           after=lambda o, w: normalised.append((o.name, w))), "vertical")
        assert (fdir / "video-landscape.mp4").is_file() and not (fdir / "video-vertical.mp4").exists()
        # format_normalised_as_it_finishes: the kept landscape file is loudness-normalised even though vertical failed.
        assert normalised == [("video-landscape.mp4", root / "fwork" / "landscape")], normalised
        assert "chrome crashed" in (root / "fwork" / "vertical" / "render.log").read_text(encoding="utf-8")
        # each_failure_keeps_its_reason: two failed formats are each named with their own cause.
        both = PerOutputRunner(fail=("landscape", "vertical"))
        try:
            render_formats(fcomp, fdir / "two.mp4", root / "f2work", parse_formats("landscape,vertical"), run=both)
            raise AssertionError("expected an exit")
        except SystemExit as e:
            assert "two-landscape.mp4" in str(e) and "two-vertical.mp4" in str(e), e

        # copy_error_is_named: a format copy that can't be rebuilt (here a file in its place) fails that format with
        # a message naming it; the next format still renders.
        cwork = root / "cwork"
        (cwork / "formats").mkdir(parents=True)
        (cwork / "formats" / "landscape").write_text("locked", encoding="utf-8")
        expect_exit(lambda: render_formats(fcomp, fdir / "copy.mp4", cwork, parse_formats("landscape,vertical"), run=PerOutputRunner()), "landscape")
        assert (fdir / "copy-vertical.mp4").is_file()

        # work_inside_composition_refused: copying the composition into its own work folder would recurse.
        expect_exit(lambda: render_formats(fcomp, fdir / "in.mp4", fcomp / "work", ["vertical"], run=PerOutputRunner()), "inside")
        assert not (fcomp / "work").exists()

        assert parse_formats("all") == ["landscape", "vertical", "square", "feed"]
        assert parse_formats("feed") == ["feed"]
        expect_exit(lambda: parse_formats("wide"), "unknown format")

        # loudnorm_two_pass: measure, then normalise with the measured values; the mp4 is replaced.
        out.write_bytes(b"rendered")
        ff = FakeFfmpeg()
        normalize_loudness(out, work, run=ff)
        assert len(ff.calls) == 3, ff.calls
        af = ff.calls[2][ff.calls[2].index("-af") + 1]
        assert "I=-16:TP=-1" in af and "measured_I=-23.4" in af and "offset=0.3" in af, af
        assert ff.calls[2][ff.calls[2].index("-c:v") + 1] == "copy", ff.calls[2]
        assert out.read_bytes() == b"norm"
        assert not list(root.glob("*.loudnorm.mp4")), "temp file left behind"

        # loudnorm_bad_measurement_keeps_mp4: unparsable output exits non-zero, file untouched.
        out.write_bytes(b"rendered")
        bad = FakeFfmpeg(measure=(0, "no json here\n"))
        expect_exit(lambda: normalize_loudness(out, work, run=bad), "unchanged")
        assert out.read_bytes() == b"rendered" and len(bad.calls) == 2

        # loudnorm_measure_exit_keeps_mp4: a failed measuring pass is a failure even with JSON.
        failed = FakeFfmpeg(measure=(1, MEASUREMENT))
        expect_exit(lambda: normalize_loudness(out, work, run=failed), "measurement")
        assert out.read_bytes() == b"rendered" and len(failed.calls) == 2, failed.calls

        # loudnorm_silent_track_skips: an audio stream that is all silence measures -inf; skip, don't fail.
        hush = FakeFfmpeg(measure=(0, MEASUREMENT.replace('"-23.40"', '"-inf"')))
        normalize_loudness(out, work, run=hush)
        assert out.read_bytes() == b"rendered" and len(hush.calls) == 2, hush.calls

        # loudnorm_write_fails_keeps_mp4: a failed second pass leaves the render and no temp file.
        broken = FakeFfmpeg(write=(1, b"half"))
        expect_exit(lambda: normalize_loudness(out, work, run=broken), "normalisation")
        assert out.read_bytes() == b"rendered"
        assert not list(root.glob("*.loudnorm.mp4")), "temp file left behind"

        # loudnorm_file_in_use: another process holding the mp4 (gates reading it, a player) makes ffmpeg answer
        # "Permission denied" on Windows; the error says the file is in use, and the mp4 is left as it was.
        class Locked(FakeFfmpeg):
            def __call__(self, cmd):
                self.calls.append(cmd)
                return 1, f"{out}: Permission denied\n"
        expect_exit(lambda: normalize_loudness(out, work, run=Locked()), "in use by another process")
        assert out.read_bytes() == b"rendered"

        # loudnorm_silent_video_skips: no audio stream, no ffmpeg pass.
        silent = FakeFfmpeg(probe="")
        normalize_loudness(out, work, run=silent)
        assert len(silent.calls) == 1 and out.read_bytes() == b"rendered"

    # cli_args: --work after the positionals and flags after -- both parse.
    a, extra = parse(["comp", "out.mp4", "--work", "w", "--no-fast-capture", "--", "--docker"])
    assert (a.work, a.no_fast_capture, extra) == (Path("w"), True, ["--docker"]), (a, extra)
    a, extra = parse(["comp", "out.mp4", "--work", "w"])
    assert extra == [] and not a.no_fast_capture and not a.no_loudnorm, (a, extra)
    a, _ = parse(["comp", "out.mp4", "--work", "w", "--no-loudnorm"])
    assert a.no_loudnorm, a

    # main_no_loudnorm: the CLI renders and skips normalisation; without the flag it normalises.
    import render as mod

    seen: list[str] = []
    real = (mod.render, mod.normalize_loudness, sys.argv)
    mod.render = lambda *a, **k: seen.append("render")
    mod.normalize_loudness = lambda *a, **k: seen.append("loudnorm")
    try:
        sys.argv = ["render.py", "comp", "out.mp4", "--work", "w", "--no-loudnorm"]
        mod.main()
        assert seen == ["render"], seen
        sys.argv = ["render.py", "comp", "out.mp4", "--work", "w"]
        mod.main()
        assert seen == ["render", "render", "loudnorm"], seen
    finally:
        mod.render, mod.normalize_loudness, sys.argv = real

    plan_driven()
    print("render self-check passed")


def plan_text(formats: str | None, secs: list[float], mode: str = "explainer") -> str:
    head = f"## Mode\n{mode}\n\n## Source\ncodebase\n\n" + (f"## Formats\n{formats}\n\n" if formats else "## Format: landscape - 1920x1080\n\n")
    return head + "## Storyboard\n\n" + "".join(f"### Scene {i} - S{i} - {s}s\nNarration: line {i}\n\n" for i, s in enumerate(secs, 1))


def srt(cues: list[tuple[float, float]]) -> str:
    def ts(t: float) -> str:
        ms = round(t * 1000)
        return f"00:{ms // 60000:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\nline {i}\n" for i, (a, b) in enumerate(cues, 1))


class FakeTools:
    """Stands in for every tool the plan-driven path calls: the HyperFrames render and snapshot, ffprobe and ffmpeg.
    The mp4 has no audio, so loudnorm skips after its probe."""

    def __init__(self):
        self.calls: list[list[str]] = []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        if "render" in cmd:
            Path(cmd[cmd.index("--output") + 1]).write_bytes(b"mp4")
        elif "snapshot" in cmd:
            # The --json envelope (frames in --at order, then contact sheets) after a progress line, as run_cli mixes
            # them; file names sort against --at order on purpose (z- first), so only the envelope gives the order.
            assert "--json" in cmd, cmd
            dest = Path(cmd[cmd.index("-o") + 1])
            dest.mkdir(parents=True, exist_ok=True)
            frames = []
            for i, t in enumerate(cmd[cmd.index("--at") + 1].split(",")):
                p = dest / f"{chr(ord('z') - i)}-at-{t}s.png"
                p.write_text(t, encoding="utf-8")
                frames.append({"path": str(p), "time": float(t)})
            sheet = dest / "contact-sheet.jpg"
            sheet.write_bytes(b"sheet")
            envelope = {"ok": True, "outputDir": str(dest), "frames": frames, "contactSheets": [str(sheet)]}
            return 0, f"{len(frames)} snapshots saved to {dest}\n" + json.dumps(envelope, indent=2) + "\n"
        elif "-select_streams" in cmd:
            return 0, ""
        else:  # ffmpeg: poster extract or bake writes its last argument
            Path(cmd[-1]).write_bytes(b"jpg" if cmd[-1].endswith(".jpg") else b"baked")
        return 0, "ok\n"


def plan_driven() -> None:
    import render as mod

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        comp, work, out = root / "composition", root / "work", root / "video.mp4"
        comp.mkdir()
        (comp / "index.html").write_text(ROOT_HTML, encoding="utf-8")
        plan = root / "showhow-plan.md"

        # settled_moment: 0.1s after the scene's last cue ends; capped 0.1s before the scene ends; a scene without a cue
        # is taken 0.3s before its end. Worked example: scenes 2s, 3s, 2s (0-2, 2-5, 5-7).
        scenes = mod.parse_plan(plan_text(None, [2, 3, 2]))["scenes"]
        assert mod.settled_times(scenes, srt([(0.3, 1.5), (2.3, 3.0), (3.0, 4.0)])) == [1.6, 4.1, 6.7]
        assert mod.settled_times(scenes, srt([(0.3, 2.0), (2.3, 4.0)]))[0] == 1.9

        # plan_formats_and_names: the plan's two formats render to <name>-<format>.mp4, each with its own poster jpg
        # taken from that format's mp4 at scene 1's settled moment and baked in as frame 0, after loudnorm.
        plan.write_text(plan_text("landscape, vertical", [2, 3]), encoding="utf-8")
        (root / "captions.srt").write_text(srt([(0.3, 1.5), (2.3, 4.0)]), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(out), "--work", str(work), "--plan", str(plan)], run=tools)
        renders = [c for c in tools.calls if "render" in c]
        assert [Path(c[3]) for c in renders] == [work / "formats" / "landscape", work / "formats" / "vertical"], renders
        assert sorted(p.name for p in root.glob("video*")) == ["video-landscape.jpg", "video-landscape.mp4", "video-vertical.jpg", "video-vertical.mp4"]
        extract = [c for c in tools.calls if "-frames:v" in c]
        assert [(c[c.index("-ss") + 1], Path(c[c.index("-i") + 1]).name, Path(c[-1]).name) for c in extract] == [
            ("1.6", "video-landscape.mp4", "video-landscape.jpg"), ("1.6", "video-vertical.mp4", "video-vertical.jpg")], extract
        assert (root / "video-vertical.mp4").read_bytes() == b"baked"
        kinds = ["probe" if "-select_streams" in c else "extract" if "-frames:v" in c else "bake" if any("overlay" in a for a in c) else "render" if "render" in c else "?" for c in tools.calls]
        assert kinds == ["render", "probe", "extract", "bake"] * 2, kinds

        # caption style: kit.karaoke is for promo and update only; an explainer composition that calls it renders nothing.
        kara = comp / "compositions" / "captions.html"
        kara.parent.mkdir()
        kara.write_text('<script>kit.karaoke(0, "#captions", cues);</script>', encoding="utf-8")
        tools = FakeTools()
        expect_exit(lambda: mod.main([str(comp), str(out), "--work", str(work), "--plan", str(plan)], run=tools), "promo and update only")
        assert not tools.calls, tools.calls
        assert mod.uses_karaoke(comp) and not mod.uses_karaoke(root)
        shutil.rmtree(kara.parent)

        # teaser: a promo plan with a Teaser renders the master and the teaser composition per format
        # (<name>-teaser-<format>.mp4); --no-teaser renders the master only.
        shutil.copytree(comp, root / "composition-teaser")
        promo_plan = root / "promo" / "showhow-plan.md"
        promo_plan.parent.mkdir()
        promo_plan.write_text(plan_text("landscape, feed", [2, 3]).replace("explainer", "promo", 1).replace("## Storyboard", "## Teaser\n- S1 - 2s: line 1\n\n## Storyboard"), encoding="utf-8")
        (promo_plan.parent / "captions.srt").write_text(srt([(0.3, 1.5), (2.3, 4.0)]), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(promo_plan.parent / "video.mp4"), "--work", str(root / "pwork"), "--plan", str(promo_plan)], run=tools)
        names = [Path(c[c.index("--output") + 1]).name for c in tools.calls if "render" in c]
        assert len(names) == 4 and sorted(n for n in names if "-teaser-" in n) == ["video-teaser-feed.mp4", "video-teaser-landscape.mp4"], names
        # teaser_poster_at_zero: each teaser mp4 gets its own jpg from frame 0, like the promo master.
        teaser_extracts = [c for c in tools.calls if "-frames:v" in c and "-teaser-" in c[c.index("-i") + 1]]
        assert sorted((c[c.index("-ss") + 1], Path(c[-1]).name) for c in teaser_extracts) == [
            ("0", "video-teaser-feed.jpg"), ("0", "video-teaser-landscape.jpg")], teaser_extracts
        assert (promo_plan.parent / "video-teaser-feed.mp4").read_bytes() == b"baked"
        # teaser_stills: --stills also writes one still per teaser scene for every format to preview/teaser/<format>/,
        # at each teaser scene's settled moment (no cue, so 0.3s before its end: teaser 2s + 3s gives 1.7, 4.7).
        promo_plan.write_text(promo_plan.read_text(encoding="utf-8").replace("- S1 - 2s: line 1", "- S1 - 2s: line 1\n- S2 - 3s: line 2"), encoding="utf-8")
        tools, pw = FakeTools(), root / "pwork"
        mod.main([str(comp), str(promo_plan.parent / "video.mp4"), "--work", str(pw), "--plan", str(promo_plan), "--stills"], run=tools)
        assert not any("render" in c for c in tools.calls)
        snaps = {Path(c[3]): c[c.index("--at") + 1] for c in tools.calls if "snapshot" in c}
        assert snaps == {pw / "formats" / "landscape": "1.6,4.1", pw / "formats" / "feed": "1.6,4.1",
                         pw / "teaser" / "formats" / "landscape": "1.7,4.7", pw / "teaser" / "formats" / "feed": "1.7,4.7"}, snaps
        for f in ("landscape", "feed"):
            assert sorted(p.name for p in (pw / "preview" / "teaser" / f).iterdir()) == ["scene-01.png", "scene-02.png"]
        tools = FakeTools()
        mod.main([str(comp), str(promo_plan.parent / "video.mp4"), "--work", str(root / "pwork"), "--plan", str(promo_plan), "--no-teaser"], run=tools)
        assert len([c for c in tools.calls if "render" in c]) == 2
        # a promo with Source general renders its teaser like one with Source codebase.
        promo_plan.write_text(promo_plan.read_text(encoding="utf-8").replace("## Source\ncodebase", "## Source\ngeneral", 1), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(promo_plan.parent / "video.mp4"), "--work", str(root / "pwork"), "--plan", str(promo_plan)], run=tools)
        names = [Path(c[c.index("--output") + 1]).name for c in tools.calls if "render" in c]
        assert len(names) == 4 and sorted(n for n in names if "-teaser-" in n) == ["video-teaser-feed.mp4", "video-teaser-landscape.mp4"], names

        # --lang en,nl: every language renders its own composition (composition-nl, composition-nl-teaser) from its own plan
        # (showhow-plan.nl.md next to the source plan), named <video>-<lang>-<format>.mp4: 2 languages x 2 formats x (master + teaser) = 8.
        for suffix in ("-nl", "-nl-teaser"):
            shutil.copytree(comp, root / f"composition{suffix}")
        (promo_plan.parent / "showhow-plan.nl.md").write_text(promo_plan.read_text(encoding="utf-8"), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(promo_plan.parent / "video.mp4"), "--work", str(root / "lwork"), "--plan", str(promo_plan), "--lang", "en,nl"], run=tools)
        names = sorted(Path(c[c.index("--output") + 1]).name for c in tools.calls if "render" in c)
        want = sorted(f"video-{lang}{t}-{f}.mp4" for lang in ("en", "nl") for t in ("", "-teaser") for f in ("landscape", "feed"))
        assert names == want, names
        assert len({c[3] for c in tools.calls if "render" in c}) == 8, "each render needs its own work copy"

        # an update plan with a teaser renders like a promo's: 4 renders (2 teaser), teaser stills, teaser poster at 0;
        # one without a teaser renders the masters only.
        upd = root / "update" / "showhow-plan.md"
        upd.parent.mkdir()
        upd_text = (plan_text("landscape, feed", [2, 3]).replace("explainer", "update", 1).replace("## Storyboard", "## Teaser\n- S1 - 2s: line 1\n- S2 - 3s: line 2\n\n## Storyboard"))
        upd.write_text(upd_text, encoding="utf-8")
        (upd.parent / "captions.srt").write_text(srt([(0.3, 1.5), (2.3, 4.0)]), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(upd.parent / "video.mp4"), "--work", str(root / "uwork"), "--plan", str(upd)], run=tools)
        names = [Path(c[c.index("--output") + 1]).name for c in tools.calls if "render" in c]
        assert len(names) == 4 and sorted(n for n in names if "-teaser-" in n) == ["video-teaser-feed.mp4", "video-teaser-landscape.mp4"], names
        assert sorted((c[c.index("-ss") + 1], Path(c[-1]).name) for c in tools.calls if "-frames:v" in c and "-teaser-" in c[c.index("-i") + 1]) == [
            ("0", "video-teaser-feed.jpg"), ("0", "video-teaser-landscape.jpg")]
        tools = FakeTools()
        mod.main([str(comp), str(upd.parent / "video.mp4"), "--work", str(root / "uwork"), "--plan", str(upd), "--stills"], run=tools)
        for f in ("landscape", "feed"):
            assert sorted(p.name for p in (root / "uwork" / "preview" / "teaser" / f).iterdir()) == ["scene-01.png", "scene-02.png"]
        upd.write_text(upd_text.replace("## Teaser\n- S1 - 2s: line 1\n- S2 - 3s: line 2\n\n", ""), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(upd.parent / "video.mp4"), "--work", str(root / "uwork"), "--plan", str(upd)], run=tools)
        assert len([c for c in tools.calls if "render" in c]) == 2

        # poster_at_overrides: --poster-at picks the poster moment (the mp4 is made older than the composition, so it renders).
        os.utime(root / "video-vertical.mp4", (1, 1))
        tools = FakeTools()
        mod.main([str(comp), str(out), "--work", str(work), "--plan", str(plan), "--format", "vertical", "--poster-at", "0.5"], run=tools)
        # format_override: --format renders only that format, still suffixed so it lands next to the others.
        assert [Path(c[3]).name for c in tools.calls if "render" in c] == ["vertical"]
        assert [c[c.index("-ss") + 1] for c in tools.calls if "-frames:v" in c] == ["0.5"]

        # one_format_plan_unsuffixed: a plan with one format writes <name>.mp4 and <name>.jpg, rendered from the
        # composition as is (never a resized copy, so a 1280x720 composition keeps its size) and logged to work/render.log.
        one = root / "one"
        one.mkdir()
        (one / "showhow-plan.md").write_text(plan_text(None, [2, 3]), encoding="utf-8")
        (one / "captions.srt").write_text(srt([(0.3, 1.5)]), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(one / "video.mp4"), "--work", str(one / "work"), "--plan", str(one / "showhow-plan.md")], run=tools)
        assert sorted(p.name for p in one.glob("video*")) == ["video.jpg", "video.mp4"]
        assert [Path(c[3]) for c in tools.calls if "render" in c] == [comp], tools.calls
        assert (one / "work" / "render.log").is_file() and not (one / "work" / "formats").exists()

        # poster_at_moves_without_render: with the mp4 newer than every composition file, --poster-at only re-takes
        # and re-bakes the poster; no render, no loudnorm. The CLI's own state in composition/.hyperframes/, written
        # just after the mp4 (seen in a real 0.9.85 render), is not a change to the composition.
        (comp / ".hyperframes").mkdir(exist_ok=True)
        (comp / ".hyperframes" / "video-state.json").write_text("{}", encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(one / "video.mp4"), "--work", str(one / "work"), "--plan", str(one / "showhow-plan.md"), "--poster-at", "3.2"], run=tools)
        kinds = ["extract" if "-frames:v" in c else "bake" if any("overlay" in x for x in c) else "other" for c in tools.calls]
        assert kinds == ["extract", "bake"] and tools.calls[0][tools.calls[0].index("-ss") + 1] == "3.2", tools.calls
        # A composition changed after the render is rendered again, even with --poster-at.
        os.utime(one / "video.mp4", (1, 1))
        tools = FakeTools()
        mod.main([str(comp), str(one / "video.mp4"), "--work", str(one / "work"), "--plan", str(one / "showhow-plan.md"), "--poster-at", "3.2"], run=tools)
        assert any("render" in c for c in tools.calls), tools.calls

        # poster_skips_voiced_scene: scene 1's voice runs to its end (a caption would show), so the poster is the
        # settled moment of the first scene that holds without voice: scene 2, 0.1s after its cue (worked: 4.0 + 0.1).
        voiced = root / "voiced"
        voiced.mkdir()
        (voiced / "showhow-plan.md").write_text(plan_text(None, [2, 3]), encoding="utf-8")
        (voiced / "captions.srt").write_text(srt([(0.3, 1.95), (2.3, 4.0)]), encoding="utf-8")
        tools = FakeTools()
        mod.main([str(comp), str(voiced / "v.mp4"), "--work", str(voiced / "work"), "--plan", str(voiced / "showhow-plan.md")], run=tools)
        assert [c[c.index("-ss") + 1] for c in tools.calls if "-frames:v" in c] == ["4.1"], tools.calls
        # No scene holds without voice: a caption-free frame, scene 1 just before its first cue (0.3 - 0.1), with a
        # WARNING that names the caption-hidden recipe (Dutch howto run, 2026-11-30: the poster showed a caption).
        (voiced / "captions.srt").write_text(srt([(0.3, 1.95), (2.3, 4.95)]), encoding="utf-8")
        tools, said = FakeTools(), io.StringIO()
        with contextlib.redirect_stdout(said):
            mod.main([str(comp), str(voiced / "w.mp4"), "--work", str(voiced / "work"), "--plan", str(voiced / "showhow-plan.md")], run=tools)
        assert [c[c.index("-ss") + 1] for c in tools.calls if "-frames:v" in c] == ["0.2"], tools.calls
        assert "WARNING" in said.getvalue() and "caption" in said.getvalue() and "step-4-deliver.md" in said.getvalue(), said.getvalue()
        # A cue that starts in scene 1 and runs on into scene 2 still covers scene 2's hold: no poster there either.
        assert mod.poster_time(mod.parse_plan(plan_text(None, [2, 3]))["scenes"], srt([(0.3, 1.0), (1.98, 4.8)])) == (0.2, False)
        # A first cue at 0.05s leaves no moment before it: frame 0.
        assert mod.poster_time(mod.parse_plan(plan_text(None, [2, 3]))["scenes"], srt([(0.05, 1.95), (2.3, 4.95)])) == (0.0, False)

        # promo_poster_at_zero: a promo plan bakes its poster from frame 0 (the product), with no captions.srt needed.
        # howto_poster_unchanged: a howto plan keeps today's rule (worked example above: scene 2's 4.1).
        for mode, want in (("promo", ["0"]), ("howto", ["4.1"])):
            m = root / f"poster-{mode}"  # root / "promo" is the teaser case's folder
            m.mkdir()
            (m / "showhow-plan.md").write_text(plan_text(None, [2, 3], mode), encoding="utf-8")
            if mode == "howto":
                (m / "captions.srt").write_text(srt([(0.3, 1.95), (2.3, 4.0)]), encoding="utf-8")
            tools = FakeTools()
            mod.main([str(comp), str(m / "v.mp4"), "--work", str(m / "work"), "--plan", str(m / "showhow-plan.md")], run=tools)
            assert [c[c.index("-ss") + 1] for c in tools.calls if "-frames:v" in c] == want, (mode, tools.calls)

        # no_plan_says_no_poster: a render without --plan or --poster-at says loudly that it wrote no poster.
        tools, said = FakeTools(), io.StringIO()
        with contextlib.redirect_stdout(said):
            mod.main([str(comp), str(root / "bare.mp4"), "--work", str(root / "bwork")], run=tools)
        assert "no poster" in said.getvalue() and not (root / "bare.jpg").exists(), said.getvalue()

        # stills: --stills writes each format's copy and one still per scene at its settled moment, named scene-NN.png in
        # --at order (the --json envelope's, not the file names'), removes the contact sheets, and never renders.
        # envelope() skips progress lines and a "{" that does not parse; no envelope is {} (zero stills, a failure).
        assert mod.envelope('saving {1 of 2}\n{not json\n{\n "frames": []\n}\n') == {"frames": []}
        assert mod.envelope("crashed\n") == {}
        eleven = root / "eleven"
        eleven.mkdir()
        (eleven / "showhow-plan.md").write_text(plan_text("vertical, square", [1] * 11), encoding="utf-8")
        (eleven / "captions.srt").write_text(srt([(i + 0.1, i + 0.5) for i in range(11)]), encoding="utf-8")
        tools = FakeTools()
        ew = eleven / "work"
        mod.main([str(comp), str(eleven / "v.mp4"), "--work", str(ew), "--plan", str(eleven / "showhow-plan.md"), "--stills"], run=tools)
        assert not any("render" in c for c in tools.calls) and not list(eleven.glob("*.mp4"))
        snaps = [c for c in tools.calls if "snapshot" in c]
        assert [Path(c[3]) for c in snaps] == [ew / "formats" / "vertical", ew / "formats" / "square"], snaps
        assert snaps[0][snaps[0].index("--at") + 1] == "0.6,1.6,2.6,3.6,4.6,5.6,6.6,7.6,8.6,9.6,10.6", snaps[0]
        for f in ("vertical", "square"):
            names = sorted(p.name for p in (ew / "preview" / f).iterdir())
            assert names == [f"scene-{i:02d}.png" for i in range(1, 12)], names
        assert (ew / "preview" / "square" / "scene-11.png").read_text(encoding="utf-8") == "10.6"
        assert 'data-format="square"' in (ew / "formats" / "square" / "index.html").read_text(encoding="utf-8")

        # stills_need_captions: no captions.srt beside the plan means no settled moment; say so before any work.
        (eleven / "captions.srt").unlink()
        tools = FakeTools()
        expect_exit(lambda: mod.main([str(comp), str(eleven / "v.mp4"), "--work", str(ew), "--plan", str(eleven / "showhow-plan.md"), "--stills"], run=tools), "captions.srt")
        assert tools.calls == []

        # unreadable_plan_refused: a plan with P-parse errors renders nothing.
        bad = root / "bad-plan.md"
        bad.write_text("## Mode\nexplainer\n\n## Storyboard\n\n### Scene 1 - no seconds\n", encoding="utf-8")
        tools = FakeTools()
        expect_exit(lambda: mod.main([str(comp), str(out), "--work", str(work), "--plan", str(bad)], run=tools), "line")
        assert tools.calls == []


if __name__ == "__main__":
    main()
