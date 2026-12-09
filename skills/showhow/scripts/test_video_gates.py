"""Self-check for the video gates. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_video_gates.py
The end-to-end part needs ffmpeg on PATH and is skipped without it.
"""

import shutil
import subprocess
import sys
import re
import tempfile
from pathlib import Path

from video_gates import CAPTION_LINE_MAX, KEEP_ABOVE_CAPTIONS, blank_runs, caption_problems, caption_warnings, first_cue_problem, flash_runs, frames_problem, last_caption_end, measure, measure_motion, still_runs, STILL_LAG

HERE = Path(__file__).parent


def units() -> None:
    f = 1 / 30
    busy, flat = 120, 2
    # 3 blank frames pass, 4 fail, a trailing run is still reported.
    assert blank_runs([(i * f, flat if 5 <= i < 8 else busy) for i in range(20)]) == []
    assert blank_runs([(i * f, flat if 5 <= i < 9 else busy) for i in range(20)]) == [(5 * f, 4)]
    # A cut to black at the very end may run 15 frames; 16 fail.
    assert blank_runs([(i * f, flat if i >= 15 else busy) for i in range(30)]) == []
    assert blank_runs([(i * f, flat if i >= 14 else busy) for i in range(30)]) == [(14 * f, 16)]
    # The same 15 frames mid-video still fail.
    assert blank_runs([(i * f, flat if 5 <= i < 20 else busy) for i in range(30)]) == [(5 * f, 15)]

    with tempfile.TemporaryDirectory() as d:
        bad = Path(d) / "c.srt"
        bad.write_text("no cues here\n", encoding="utf-8")
        try:
            last_caption_end(bad)
        except SystemExit as e:
            assert "no cue times" in str(e), e
        else:
            raise AssertionError("expected SystemExit for an srt without cues")


def still_units() -> None:
    f, lag = 1 / 30, STILL_LAG
    moving, dead = 5.0, 0.0
    # A dead reading means the picture was still for the whole lag before it: count + lag frames. 3.0s passes, a few more fail.
    assert still_runs([(i * f, dead if 10 <= i < 10 + 90 - lag else moving) for i in range(200)]) == []
    (start, length), = still_runs([(i * f, dead if 10 <= i < 10 + 92 - lag else moving) for i in range(200)])
    assert abs(start - (10 - lag) * f) < 1e-9 and abs(length - 92 * f) < 1e-9
    # An exempt window (a marked hold, the end hold) breaks the run so it is never counted.
    long = [(i * f, dead if i >= 10 else moving) for i in range(300)]
    assert len(still_runs(long)) == 1
    assert still_runs(long, [(10 * f, float("inf"))]) == []


def cue(text: str, end: str = "00:00:04,000") -> str:
    return f"1\n00:00:00,000 --> {end}\n{text}\n"


def caption_units() -> None:
    # CAPTION_LINE_MAX, 37 characters per line: 37 passes, 38 fails.
    assert caption_problems(cue("x" * 37)) == []
    assert any("38 characters" in p for p in caption_problems(cue("x" * 38)))
    # 2 lines pass; 3 fail in every format (a third line lifts the plate into the content on feed and vertical).
    assert caption_problems(cue("one two\nthree four")) == []
    assert any("3 lines (max 2)" in p for p in caption_problems(cue("one two\nthree four\nfive six")))
    # Worked example: 5 words need 5 x 0.3 = 1.5s, so 1.2s fails and 1.5s passes.
    five = "one two three four five"
    assert any("1.2s" in p for p in caption_problems(cue(five, "00:00:01,200")))
    assert caption_problems(cue(five, "00:00:01,500")) == []
    # A malformed timing line is a G-captions problem naming the cue, not a traceback; the next cue is still checked.
    broken = "1\n00:00:01 --> 00:00:02\nhello\n\n" + cue("x" * 38)
    problems = caption_problems(broken)
    assert any("timing" in p and "00:00:01 --> 00:00:02" in p for p in problems) and any("38 characters" in p for p in problems), problems
    # Faster than the DCMP upper rate (160 words a minute) warns and still passes: 10 words in 3s is 200 a minute, in 4s 150.
    ten = "one two three four five\nsix seven eight nine ten"
    assert caption_problems(cue(ten, "00:00:03,000")) == [] and caption_problems(cue(ten)) == []
    (warn,) = caption_warnings(cue(ten, "00:00:03,000"))
    assert "cue at 0.00s" in warn and "200 words a minute" in warn and "160" in warn, warn
    assert caption_warnings(cue(ten)) == []
    # fix pass C: words are tokens with a letter or digit, and a cue under 3 words never warns
    assert caption_warnings(cue("Go", "00:00:00,100")) == [] and caption_warnings(cue("Save it", "00:00:00,300")) == []
    assert caption_warnings(cue("Save – … — now", "00:00:01,000")) == []  # five tokens, but dashes and an ellipsis are no words: two
    assert caption_warnings(cue("Save it now", "00:00:01,000"))  # 180 a minute
    # fix pass C: the earliest cue by time, whatever the file order; no captions passes and says so
    late_first = "1\n00:00:05,000 --> 00:00:06,000\nLater\n\n2\n00:00:00,500 --> 00:00:01,000\nFirst\n"
    assert first_cue_problem(late_first, narrow=True) == ""
    assert first_cue_problem("", narrow=True) == "" and first_cue_problem("1\n00:00:01 --> x\nbroken\n", narrow=True) == ""
    # The voice starts within the first second in the narrow formats (G-first): the first cue's start, from the captions file.
    def first(start: str) -> str:
        return f"1\n00:00:{start} --> 00:00:04,000\nHello\n"
    assert "1.4s" in first_cue_problem(first("01,400"), narrow=True)
    assert first_cue_problem(first("00,600"), narrow=True) == ""
    assert first_cue_problem(first("01,400"), narrow=False) == ""


def still_end_to_end(d: str) -> None:
    out = Path(d)
    srt = out / "captions.srt"

    def make(name: str, graph: str) -> Path:
        path = out / name
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", graph, "-map", "[v]",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)
        return path

    # 6s with a frozen picture above a moving caption band: the band must not count as motion.
    dead = make("dead.mp4", "color=c=0x336699:s=320x180:r=30:d=6[a];testsrc2=s=320x40:r=30:d=6[b];[a][b]overlay=0:140[v]")
    srt.write_text("1\n00:00:00,000 --> 00:00:06,000\nHello\n", encoding="utf-8")
    cli = gates(dead, srt)
    assert cli.returncode == 1 and "G-still FAIL" in cli.stdout and "add motion or cut" in cli.stdout, cli.stdout
    # The same frozen picture under strong animated noise (fake film grain, a new pattern every frame) is still dead.
    grain = make("grain.mp4", "testsrc2=s=1920x1080:r=30:d=1,loop=loop=-1:size=1,trim=duration=6,noise=alls=12:allf=t,setpts=N/30/TB[v]")
    assert "G-still FAIL" in gates(grain, srt).stdout
    # Moving all the way through: passes.
    assert "G-still PASS" in gates(make("busy.mp4", "testsrc2=s=320x180:r=30:d=6[v]"), srt).stdout
    # 1s of motion then a 4s held frame: dead on its own, exempt once the last caption ends where the hold starts.
    held = make("held.mp4", "testsrc2=s=320x180:r=30:d=1,tpad=stop_mode=clone:stop_duration=4[v]")
    assert len(still_runs(measure_motion(held))) == 1
    srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nHello\n", encoding="utf-8")
    assert "G-still PASS" in gates(held, srt).stdout
    # A scene the plan marks `Hold: yes` is exempt; the same scene unmarked is not.
    plan = out / "showhow-plan.md"
    text = ("## Mode\nhowto\n\n## Source\ncodebase\n\n## Format: landscape - 1920x1080\n\n"
            "### Scene 1 - Move - 1s\nNarration: a\n\n### Scene 2 - Rest - 4s\nNarration: b\n{hold}")
    srt.write_text("1\n00:00:00,000 --> 00:00:05,000\nHello\n", encoding="utf-8")
    plan.write_text(text.format(hold=""), encoding="utf-8")
    assert "G-still FAIL" in gates(held, srt, "--plan", str(plan)).stdout
    plan.write_text(text.format(hold="Hold: yes\n"), encoding="utf-8")
    assert "G-still PASS" in gates(held, srt, "--plan", str(plan)).stdout


def flash_end_to_end(d: str) -> None:
    """G-flash on short generated clips (spec #86): luma set per frame by a geq expression over time T and position X, Y."""
    def clip(name: str, lum: str, secs: float = 3, fps: int = 30) -> Path:
        path = Path(d) / name
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"nullsrc=s=320x180:r={fps}:d={secs},format=yuv420p,geq=lum='{lum}':cb=128:cr=128",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), str(path)], check=True)
        return path

    def toggle(flashes: float) -> str:  # black and white, two changes per flash: n flashes a second
        return f"255*mod(floor(T*{2 * flashes}),2)"
    runs = flash_runs(clip("strobe.mp4", toggle(5)))
    assert runs and runs[0][0] < 0.5, runs
    cli = subprocess.run([sys.executable, str(HERE / "video_gates.py"), str(Path(d) / "strobe.mp4")], capture_output=True, text=True)
    assert cli.returncode == 1 and re.search(r"G-flash FAIL: .*at \d+\.\ds", cli.stdout), cli.stdout
    # The whole frame just under, at and just over three flashes a second, at the video's own frame rate (fix pass B3).
    for fps in (30, 60, 24, 15):
        for flashes, fails in ((2, False), (3, False), (4, True)):
            assert bool(flash_runs(clip(f"full-{fps}-{flashes}.mp4", toggle(flashes), fps=fps))) == fails, (fps, flashes)
    assert flash_runs(clip("full-60-5.mp4", toggle(5), fps=60))
    assert flash_runs(clip("cut.mp4", "if(lt(T,1.5),30,220)")) == []  # one cut from dark to light
    assert flash_runs(clip("fade.mp4", "255*T/3")) == []  # a slow fade
    # A corner of 1/12 by 1/12 of the frame alternating is under a quarter of any field; half the frame is not.
    assert flash_runs(clip("corner.mp4", f"if(lt(X,W/12)*lt(Y,H/12),{toggle(5)},128)")) == []
    assert flash_runs(clip("half.mp4", f"if(lt(X,W/2),{toggle(5)},128)"))
    assert "G-flash PASS" in subprocess.run([sys.executable, str(HERE / "video_gates.py"), str(Path(d) / "corner.mp4")], capture_output=True, text=True).stdout
    # A thin pulsing ring (about 1.7% of the frame) is under a quarter of any field, though it crosses many grid cells (B2).
    assert flash_runs(clip("ring.mp4", f"if(between(hypot(X-W/2,Y-H/2),36,40),{toggle(5)},128)")) == []
    # Two touching squares, each a fifth of a field: flashing at different moments they pass, at the same moments they fail (B2).
    a, b = "between(X,100,135)*between(Y,70,105)", "between(X,136,171)*between(Y,70,105)"
    assert flash_runs(clip("apart.mp4", f"if({a}*lt(T,1.5)+{b}*gte(T,1.5),{toggle(5)},128)")) == []
    assert flash_runs(clip("together.mp4", f"if({a}+{b},{toggle(5)},128)"))
    # A single whip of light content past a dark ground: a third of the frame wide, across it in 0.4s (B4).
    assert flash_runs(clip("whip.mp4", "if(between(X,(T-1)*1000-110,(T-1)*1000),235,16)")) == []


def gates(video: Path, srt: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(HERE / "video_gates.py"), str(video), "--srt", str(srt), *extra],
                          capture_output=True, text=True)


def end_to_end() -> None:
    if not shutil.which("ffmpeg"):
        print("skipped end-to-end: no ffmpeg on PATH")
        return
    with tempfile.TemporaryDirectory() as d:
        video, srt = Path(d) / "v.mp4", Path(d) / "captions.srt"
        # 1s moving, 0.3s black (9 frames), 1s moving, then the last frame held for 3s: 5.3s in all.
        graph = (
            "testsrc2=s=320x180:r=30:d=1[a];color=black:s=320x180:r=30:d=0.3[b];"
            "testsrc2=s=320x180:r=30:d=1[c];[a][b][c]concat=n=3,tpad=stop_mode=clone:stop_duration=3[v]"
        )
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", graph, "-map", "[v]",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)

        frames, duration = measure(video)
        runs = blank_runs(frames)
        assert len(runs) == 1 and abs(runs[0][0] - 1.0) < 0.05 and runs[0][1] == 9, runs
        assert abs(duration - 5.3) < 0.05, duration

        # Last caption ends at 3.0s: a 2.3s tail fails without credits, passes with them.
        srt.write_text("1\n00:00:00,000 --> 00:00:03,000\nHello\n", encoding="utf-8")
        assert last_caption_end(srt) == 3.0
        cli = gates(video, srt)
        assert cli.returncode == 1 and "G-blank FAIL" in cli.stdout and "G-end FAIL" in cli.stdout, cli.stdout
        (Path(d) / "credits.txt").write_text("Music: test\n", encoding="utf-8")
        cli = gates(video, srt)
        assert "G-end PASS:" in cli.stdout and "credits.txt found" in cli.stdout, cli.stdout
        # Last caption ends 0.1s before the video: passes with a note.
        srt.write_text("1\n00:00:00,000 --> 00:00:05,200\nHello\n", encoding="utf-8")
        assert "G-end PASS (note)" in gates(video, srt).stdout

        # G-captions through the CLI: a 38-character line fails; 3 lines fail on a landscape and on a portrait video.
        srt.write_text(cue("x" * 38, "00:00:05,200"), encoding="utf-8")
        cli = gates(video, srt)
        assert cli.returncode == 1 and "G-captions FAIL" in cli.stdout, cli.stdout
        srt.write_text(cue("one two\nthree four\nfive six", "00:00:05,200"), encoding="utf-8")
        assert "G-captions FAIL" in gates(video, srt).stdout
        portrait = Path(d) / "p.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=180x320:r=30:d=5.3",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(portrait)], check=True)
        assert "G-captions FAIL" in gates(portrait, srt).stdout
        # G-first reads the format from the frame: a late first cue fails a portrait video, not a landscape one.
        srt.write_text("1\n00:00:01,400 --> 00:00:05,200\nHello\n", encoding="utf-8")
        assert "G-first FAIL" in gates(portrait, srt).stdout and "G-first PASS" in gates(video, srt).stdout
        # fix pass C: the rate warning prints when G-captions fails too; an srt with no cues passes G-first, saying so
        srt.write_text(cue("x" * 38 + "\none two three four five six seven", "00:00:01,000"), encoding="utf-8")
        out = gates(portrait, srt).stdout
        assert "G-captions FAIL" in out and "words a minute" in out, out
        still_end_to_end(d)
        flash_end_to_end(d)


if __name__ == "__main__":
    units()
    caption_units()
    still_units()
    end_to_end()
    # G-frames: duration x 30fps within one frame; a dropped run fails
    assert frames_problem(750, 25.0) == "" and frames_problem(751, 25.0) == ""
    assert "needs 750" in frames_problem(700, 25.0)
    # G-still crops the caption band off: a two-line karaoke plate (kit.karaoke, its CSS in showhow-kit.css) must sit
    # wholly below the kept area in every format, or the plate would hide a dead stretch above it.
    kit = Path(__file__).resolve().parent.parent / "assets" / "kit"
    css, js = (kit / "showhow-kit.css").read_text(encoding="utf-8"), (kit / "showhow-kit.js").read_text(encoding="utf-8")
    cue = re.search(r"\.sh-kara-cue \{[^}]*padding: (\d+)px[^}]*font: 700 (\d+)px/([\d.]+)", css)
    tall = re.search(r"\.sh-karaoke-tall \.sh-kara-cue \{ padding: (\d+)px (\d+)px; font-size: (\d+)px; \}", css)
    # taller than wide, the plate sits on the safe zone's bottom line (VERTICAL.bottom on 9:16, SAFE.bottom on feed);
    # landscape a fixed offset
    safe = re.search(r"const SAFE = \{ top: [\d.]+, bottom: ([\d.]+), side: [\d.]+ \};", js)
    vertical = re.search(r"const VERTICAL = \{ top: \d+, bottom: (\d+),", js)
    lift = re.search(r"const karaBottom = \(w, h\) => \{ const z = zone\(w, h\); return z \? grid\(h - z\[3\]\) : (\d+); \};", js)
    plates = re.search(r"const KARA_TWO_LINES = \{ wide: (\d+), tall: (\d+) \};", js)
    assert cue and tall and safe and vertical and lift and plates, "karaoke plate CSS or offsets changed shape; update this check"
    lh = float(cue.group(3))
    for w, h in ((1920, 1080), (1080, 1350), (1080, 1920)):
        portrait = h > w
        pad, size = (int(tall.group(1)), int(tall.group(3))) if portrait else (int(cue.group(1)), int(cue.group(2)))
        nine16 = abs(w / h - 9 / 16) < 0.01
        bottom = round((h - int(vertical.group(1)) * h / 1920 if nine16 else h * float(safe.group(1)) if portrait else int(lift.group(1))) / 4) * 4
        # kit.dim keeps lit regions clear of the plate using KARA_TWO_LINES: it must be the CSS's two-line height.
        assert abs(int(plates.group(2 if portrait else 1)) - (2 * size * lh + 2 * pad)) < 1, (w, h, plates.groups())
        top = h - bottom - (2 * size * lh + 2 * pad)
        keep = KEEP_ABOVE_CAPTIONS["portrait" if portrait else "landscape"] * h
        assert top >= keep, f"{w}x{h}: a two-line plate reaches {top:.0f}px, above the G-still crop at {keep:.0f}px"
    # A G-captions line (CAPTION_LINE_MAX characters) must fit the vertical plate, which the kit keeps between the safe
    # zone's left edge and TikTok's rail; wider, a two-line cue wraps to four lines there. 0.528 em a character: a
    # 37-character line of Inter 700 measured 742px at 38px on captions-karaoke (2026-12-09).
    zone = re.search(r"const VERTICAL = \{[^}]*left: (\d+),[^}]*railRight: (\d+) \};", js)
    assert zone, "VERTICAL changed shape; update this check"
    plate = CAPTION_LINE_MAX * 0.528 * int(tall.group(3)) + 2 * int(tall.group(2))
    room = int(zone.group(2)) - int(zone.group(1))
    assert plate <= room, f"a {CAPTION_LINE_MAX}-character caption line needs a {plate:.0f}px plate in vertical; the safe zone leaves {room}px"
    print("ok")
