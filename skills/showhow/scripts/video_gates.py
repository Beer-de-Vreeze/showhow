#!/usr/bin/env python3
"""Measure the gates on the rendered mp4 and print PASS or FAIL for each.

  uv run --project <skill-dir>/scripts <skill-dir>/scripts/video_gates.py video.mp4 [--srt captions.srt] [--plan showhow-plan.md]

G-blank: no run of more than 3 consecutive blank frames (one flat colour: an empty ground,
         a black or white flash). Catches dead frames and flash frames the eye skims past.
         A designed cut to black at the very end may run 15 frames (0.5s at 30fps).
G-end:   the video ends no more than 1.4s after the last caption (needs --srt); 3.5s when a
         credits.txt sits next to the srt, because the outro credit line needs 2.5s with no caption
         over it. Under 0.5s is a note: the result may cut off before the viewer has read it.

G-still: no run longer than 3s where the picture above the caption band barely changes (a dead stretch:
         nothing moves; film grain does not count as moving). The caption band is cropped off
         first (KEEP_ABOVE_CAPTIONS). Exempt: everything after the last caption (needs --srt) and scenes the plan marks
         `Hold: yes` (needs --plan), timed from the plan's scene lengths, which the composition follows (step-3-compose.md).
         Tuned on two local reference promos, see STILL_CHANGE.

G-captions: every srt cue has lines of at most CAPTION_LINE_MAX characters, at most CAPTION_LINES_MAX lines in every format
         (a third line lifts the plate into the content on feed and vertical), and stays on screen at least
         CAPTION_SECONDS_PER_WORD per word (needs --srt). A cue faster than CAPTION_WPM_MAX words a minute (the DCMP
         Captioning Key's upper rate) is a warning: captions match the voice, so the fix is slower narration.
G-first: in vertical, square and feed (a frame no wider than tall) the first cue starts within FIRST_VOICE_MAX (needs --srt).
G-flash: no more than FLASH_MAX general flashes (WCAG 2.3.1 Three Flashes or Below Threshold, Level A) in any second over
         more than FLASH_AREA of a field, at the video's own frame rate; the rule and the W3C sentences are at FLASH_DELTA.
         Red flashes are not measured: a person checks them.

Adapted from motionmaxxing's G2 and G3 gates (github.com/Tejashmakwana/motionmaxxing, Apache-2.0).
A mid-video hold over 3s fails G-still unless its scene is marked `Hold: yes`: showhow holds results on purpose, never by accident.
Exit code 1 when a gate fails.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# max-min of Y, U and V below this = one flat colour (H.264 noise stays under it).
# shortcut: heavy grain or a vignette over an empty ground reads as busy, and a near-black real frame
# can read as blank; upgrade to an edge or entropy measure if either shows up in a real render.
FLAT_SPREAD = 10
MAX_BLANK_RUN = 3
END_BLACK_MAX = 15  # frames: a designed cut to black at the very end (energy outros) may run 0.5s at 30fps
END_TAIL_MAX = 1.4
END_TAIL_MAX_CREDITS = 3.5  # 2.5s credit line + the outro's entrance + a short result hold
END_TAIL_MIN = 0.5
CAPTION_LINE_MAX = 37  # characters per line
CAPTION_SECONDS_PER_WORD = 0.3
CAPTION_WPM_MAX = 160  # words a minute: the DCMP Captioning Key's upper-level rate for educational media; faster warns
CAPTION_RATE_MIN_WORDS = 3  # a shorter cue ("Go", "Save it") has no reading rate worth a warning
FIRST_VOICE_MAX = 1.0  # seconds: the first caption (the voice) starts by then in vertical, square and feed
CAPTION_LINES_MAX = 2  # every format: on feed and vertical a third line lifts the plate into the content
# G-still. A frame is compared with the one STILL_LAG frames earlier (so slow drift adds up), after both are averaged
# down to STILL_SIZE (so film grain averages out) and with differences under STILL_DEADBAND gray levels ignored (so
# what grain is left, and encoder noise, read as zero). STILL_CHANGE is the mean remaining change, in percent of full
# scale. Measured on the two local reference promos (landscape, caption band cropped): the HyperFrames original's dead
# stretches read 0.000-0.001, a frozen frame under strong synthetic grain reads 0.008-0.010, the Remotion reference's
# quiet stretches read 0.02 or more
# (the end card, partly exempt) (its median is 0.23). The 0.5% of the spec would fail the Remotion reference too.
# Margin, re-measured 2026-12-07 as the lowest threshold that would flag a run (with each video's srt): the 3.3.0 round-2
# promo flags at 0.106-0.116 (6.6-7.3x the gate, all three formats), the Remotion reference at 0.024 (1.5x: its CTA
# hold), the first HyperFrames promo flags at 0.000 (six truly frozen stretches of 3.1-8.2s, in all three formats).
# No verdict flips, so no retune; the thin side is a deliberate CTA hold under its caption, near 3s long.
# shortcut: a flicker larger than the deadband (a blinking cursor, a spinner) counts as motion; upgrade to a
# region-based measure if a real render shows it.
STILL_CHANGE = 0.016  # between the grain reading (0.013 at most) and the Remotion reference's quietest (0.02)
STILL_LAG = 15  # frames
STILL_DEADBAND = 1  # gray levels (of 255), after averaging
STILL_SIZE = (80, 45)
STILL_MAX_RUN = 3.0  # seconds
# The share of the frame above the caption band, kept by G-still. A two-line karaoke plate (kit.karaoke) stays under the
# line in every format, feed the tightest; test_video_gates.py checks it against the kit's CSS and offsets. Other
# caption blocks sit lower (bottom 70px landscape, about 59% down on vertical and feed).
KEEP_ABOVE_CAPTIONS = {"landscape": 0.78, "portrait": 0.55}


def blank_runs(frames: list[tuple[float, int]]) -> list[tuple[float, int]]:
    """frames: (time, widest Y/U/V spread). Returns (start time, length) of blank runs over MAX_BLANK_RUN.
    A run that reaches the last frame is allowed up to END_BLACK_MAX frames."""
    runs, start = [], None
    for i, (_, spread) in enumerate(frames + [(0.0, FLAT_SPREAD)]):  # sentinel closes a trailing run
        if spread < FLAT_SPREAD:
            start = i if start is None else start
            continue
        if start is not None:
            count = i - start
            limit = END_BLACK_MAX if i == len(frames) else MAX_BLANK_RUN
            if count > limit:
                runs.append((frames[start][0], count))
            start = None
    return runs


def last_caption_end(srt: Path) -> float:
    ends = re.findall(r"-->\s*(\d+):(\d+):(\d+)[,.](\d+)", srt.read_text(encoding="utf-8"))
    if not ends:
        raise SystemExit(f"no cue times found in {srt}")
    h, m, s, ms = ends[-1]
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def cues(srt_text: str):
    """Each cue as (start, end, lines, problem): problem is "" for a cue that reads, else the message for its timing line
    (and start, end and lines are then 0, 0 and [])."""
    for block in re.split(r"\r?\n\s*\r?\n", srt_text.strip()):
        rows = block.splitlines()
        timing = next((i for i, r in enumerate(rows) if "-->" in r), None)
        if timing is None:
            continue
        t = [int(x) for x in re.findall(r"\d+", rows[timing])]
        if len(t) < 8:
            yield 0.0, 0.0, [], f"cue {rows[0].strip()}: timing {rows[timing].strip()!r} is not HH:MM:SS,mmm --> HH:MM:SS,mmm"
            continue
        yield t[0] * 3600 + t[1] * 60 + t[2] + t[3] / 1000, t[4] * 3600 + t[5] * 60 + t[6] + t[7] / 1000, [r for r in rows[timing + 1:] if r.strip()], ""


def word_count(lines: list[str]) -> int:
    """Words as a reader counts them: tokens with a letter or a digit (a dash or an ellipsis is none)."""
    return sum(1 for t in " ".join(lines).split() if re.search(r"[^\W_]", t))


def caption_warnings(srt_text: str) -> list[str]:
    """G-captions warnings: cues of CAPTION_RATE_MIN_WORDS words or more shown faster than CAPTION_WPM_MAX. Captions match
    the voice verbatim, so the fix is slower narration, not shorter captions."""
    out = []
    for start, end, lines, problem in cues(srt_text):
        words = word_count(lines)
        if problem or end <= start or words < CAPTION_RATE_MIN_WORDS:
            continue
        rate = words / (end - start) * 60
        if rate > CAPTION_WPM_MAX + 1e-9:
            out.append(f"cue at {start:.2f}s runs {rate:.0f} words a minute (DCMP upper rate {CAPTION_WPM_MAX})")
    return out


def first_cue_problem(srt_text: str, narrow: bool) -> str:
    """G-first: in vertical, square and feed (narrow) the voice starts within FIRST_VOICE_MAX, read from the earliest cue."""
    first = min((start for start, _, _, problem in cues(srt_text) if not problem), default=None)
    if not narrow or first is None or first <= FIRST_VOICE_MAX:
        return ""
    return f"the first caption starts at {first:.1f}s; in a narrow format the voice starts within {FIRST_VOICE_MAX:.0f}s"


def caption_problems(srt_text: str) -> list[str]:
    """One message per broken rule per cue; empty means G-captions passes."""
    problems = []
    for start, end, lines, problem in cues(srt_text):
        if problem:
            problems.append(problem)
            continue
        where = f"cue at {start:.2f}s"
        for line in lines:
            if len(line) > CAPTION_LINE_MAX:
                problems.append(f"{where}: a line has {len(line)} characters (max {CAPTION_LINE_MAX})")
        if len(lines) > CAPTION_LINES_MAX:
            problems.append(f"{where}: {len(lines)} lines (max {CAPTION_LINES_MAX})")
        need = CAPTION_SECONDS_PER_WORD * len(" ".join(lines).split())
        if end - start < need - 1e-9:
            problems.append(f"{where}: on screen {end - start:.1f}s, needs {need:.1f}s at {CAPTION_SECONDS_PER_WORD}s per word")
    return problems


def video_duration(video: Path) -> float:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        capture_output=True, encoding="utf-8", errors="replace", check=False,
    )
    if probe.returncode != 0 or not probe.stdout.strip():
        raise SystemExit(f"ffprobe could not read {video}: {(probe.stderr or '').strip()}")
    return float(probe.stdout.strip())


def frame_size(video: Path) -> tuple[int, int]:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(video)],
        capture_output=True, encoding="utf-8", errors="replace", check=False,
    )
    try:
        width, height = (int(x) for x in probe.stdout.strip().split(",")[:2])
    except ValueError:
        raise SystemExit(f"ffprobe could not read the frame size of {video}: {(probe.stderr or '').strip()}")
    return width, height


def measure(video: Path) -> tuple[list[tuple[float, int]], float]:
    duration = video_duration(video)
    result = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-an",
         "-vf", "signalstats,metadata=mode=print:file=-", "-f", "null", "-"],
        capture_output=True, encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"ffmpeg failed on {video}: {(result.stderr or '').strip()[-500:]}")

    frames, t, stats = [], None, {}
    for line in (result.stdout or "").splitlines():
        if line.startswith("frame:"):
            if t is not None:
                frames.append((t, spread(stats)))
            t, stats = float(line.rsplit("pts_time:", 1)[1]), {}
        elif line.startswith("lavfi.signalstats."):
            key, _, value = line[len("lavfi.signalstats."):].partition("=")
            stats[key] = float(value)
    if t is not None:
        frames.append((t, spread(stats)))
    if not frames:
        raise SystemExit(f"no frames measured in {video}")

    return frames, duration


FPS = 30


def still_runs(motion: list[tuple[float, float]], exempt: list[tuple[float, float]] = (), fps: int = FPS) -> list[tuple[float, float]]:
    """motion: (time, % change against the frame STILL_LAG frames earlier). Returns (start, seconds) of runs under
    STILL_CHANGE longer than STILL_MAX_RUN. A reading under the threshold means the picture was still for the whole lag
    before it, so a run lasts count + STILL_LAG frames. A frame inside an exempt (start, end) window breaks the run, so a
    hold is never counted."""
    runs, start, count = [], None, 0
    for t, change in list(motion) + [(0.0, 99.0)]:  # the sentinel closes a trailing run
        if change < STILL_CHANGE and not any(a <= t < b for a, b in exempt):
            start, count = (t, 1) if start is None else (start, count + 1)
            continue
        if start is not None and (count + STILL_LAG) / fps > STILL_MAX_RUN:
            runs.append((start - STILL_LAG / fps, (count + STILL_LAG) / fps))
        start = None
    return runs


def measure_motion(video: Path) -> list[tuple[float, float]]:
    """Per frame from the STILL_LAG-th on: how far the picture above the caption band moved against the frame STILL_LAG
    frames earlier, in percent of full scale. Each frame is averaged down to STILL_SIZE first and differences inside
    STILL_DEADBAND levels count as zero, so film grain and encoder noise read as nothing and slow drift still builds up."""
    width, height = frame_size(video)
    keep = KEEP_ABOVE_CAPTIONS["landscape" if width >= height else "portrait"]
    w, h = STILL_SIZE
    vf = f"crop=iw:trunc(ih*{keep}/2)*2:0:0,scale={w}:{h}:flags=area,format=gray"
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", vf, "-f", "rawvideo", "-"],
                            capture_output=True, check=False)
    if result.returncode != 0:
        raise SystemExit(f"ffmpeg failed on {video}: {result.stderr.decode('utf-8', 'replace').strip()[-500:]}")
    size = w * h
    frames = [result.stdout[i:i + size] for i in range(0, len(result.stdout) - size + 1, size)]
    if not frames:
        raise SystemExit(f"no frames measured in {video}")
    # Pure Python, about 3600 values per frame: a minute of 30fps video takes a few seconds.
    return [(i / FPS, sum(max(0, abs(a - b) - STILL_DEADBAND) for a, b in zip(frames[i], frames[i - STILL_LAG])) / size / 255 * 100)
            for i in range(STILL_LAG, len(frames))]


# G-flash: WCAG 2.3.1 Three Flashes or Below Threshold (Level A), general flashes only. The W3C text it follows:
#   "A general flash is defined as a pair of opposing changes in relative luminance of 10% or more of the maximum relative
#   luminance (1.0) where the relative luminance of the darker image is below 0.80" (general flash and red flash thresholds);
#   "A transition is the change in relative luminance ... between adjacent peaks and valleys" and "A flash consists of two
#   opposing transitions" (its Note 2); content passes with "no more than three general flashes ... within any one-second
#   period" or when "the combined area of flashes occurring concurrently occupies no more than ... 25% of any 10 degree
#   visual field"; the Understanding page: that area "is calculated by adding up the contiguous area that is flashing
#   simultaneously within any 10 degree angle of view", a 341 x 256 block of a 1024 x 768 screen (a third each way).
# So a flash is a complete pair of transitions: 7 transitions in a second are three flashes and pass, 8 are four and fail.
# The frame is averaged down, in linear light, to FLASH_GRID x FLASH_GRID cells; a field is any FLASH_FIELD x FLASH_FIELD
# block. A transition of a region counts in a field when the cells making it in the same frame, the same way and touching
# (concurrent and contiguous) cover more than FLASH_AREA of that field; a cell counts by its swing against the largest
# swing in its region, so a thin line crossing a cell counts as the part of the cell it covers.
# shortcut: the field is a share of the frame, not of the viewer's eye (a phone held close shows a larger angle), and the
# frames of a transition must coincide to the frame; a region that changes over several frames counts per frame.
FLASH_DELTA = 0.1
FLASH_DARK = 0.8
FLASH_MAX = 3  # flashes a second
FLASH_AREA = 0.25
FLASH_FIELD = 16  # cells: a 10 degree field, a third of the frame each way
FLASH_GRID = 3 * FLASH_FIELD
# sRGB to linear, per channel, at 8 bits; ffmpeg applies it, then mixes relative luminance and averages it down.
LINEAR = "if(lte(val,10),val/12.92,pow((val/255+0.055)/1.055,2.4)*255)"
LUMINANCE = ":".join(f"{o}{i}={w}" for o in "rgb" for i, w in zip("rgb", (0.2126, 0.7152, 0.0722)))


def frame_rate(video: Path) -> float:
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", str(video)],
                           capture_output=True, encoding="utf-8", errors="replace", check=False)
    num, _, den = probe.stdout.strip().partition("/")
    try:
        return float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        raise SystemExit(f"ffprobe could not read the frame rate of {video}: {(probe.stderr or '').strip()}")


def transitions(lum: bytes) -> list[tuple[int, int, int]]:
    """(frame, direction, swing) where a luminance series (0-255) completes a swing of FLASH_DELTA against its last turning
    point, the opposite way to the swing before, with the darker end under FLASH_DARK. A fade counts once, however long."""
    delta, dark = FLASH_DELTA * 255, FLASH_DARK * 255
    out, pivot, way = [], lum[0] if lum else 0, 0
    for i, v in enumerate(lum):
        if way and (v - pivot) * way > 0:  # still going the same way: the turning point moves on
            pivot = v
        elif abs(v - pivot) >= delta:
            if min(v, pivot) < dark:
                out.append((i, 1 if v > pivot else -1, abs(v - pivot)))
            way, pivot = (1 if v > pivot else -1), v
    return out


def flash_runs(video: Path) -> list[tuple[float, float]]:
    """(start, end) seconds where more than FLASH_MAX general flashes fall within one second over more than FLASH_AREA
    of a field, merged; empty when the video passes."""
    g, fps = FLASH_GRID, frame_rate(video)
    vf = f"format=rgb24,lutrgb=r='{LINEAR}':g='{LINEAR}':b='{LINEAR}',colorchannelmixer={LUMINANCE},scale={g}:{g}:flags=area,format=gbrp,extractplanes=r"
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                            capture_output=True, check=False)
    if result.returncode != 0:
        raise SystemExit(f"ffmpeg failed on {video}: {result.stderr.decode('utf-8', 'replace').strip()[-500:]}")
    size = g * g
    raw = result.stdout[: len(result.stdout) // size * size]
    events: dict[int, list[tuple[int, int, int]]] = {}  # frame -> (cell, direction, swing)
    for k in range(size):
        series = raw[k::size]
        if series and max(series) - min(series) >= FLASH_DELTA * 255:
            for f, way, swing in transitions(series):
                events.setdefault(f, []).append((k, way, swing))
    need, span = FLASH_AREA * FLASH_FIELD * FLASH_FIELD, g - FLASH_FIELD + 1
    hits: dict[int, list[int]] = {}  # field (top-left cell) -> frames of a transition covering enough of it
    for f, cells in events.items():
        for way in (1, -1):
            todo = {k: s for k, w, s in cells if w == way}
            while todo:  # each touching region of cells that changed this frame, this way
                k, region = next(iter(todo)), {}
                stack = [k]
                while stack:
                    c = stack.pop()
                    if c in todo:
                        region[c] = todo.pop(c)
                        y, x = divmod(c, g)
                        stack += [n for n, ok in ((c - g, y), (c + g, y < g - 1), (c - 1, x), (c + 1, x < g - 1)) if ok]
                top = max(region.values())
                if sum(region.values()) / top <= need:
                    continue
                # weighted cells summed per field with a prefix sum over the grid
                pre = [[0.0] * (g + 1) for _ in range(g + 1)]
                for y in range(g):
                    for x in range(g):
                        pre[y + 1][x + 1] = region.get(y * g + x, 0) / top + pre[y][x + 1] + pre[y + 1][x] - pre[y][x]
                F = FLASH_FIELD
                for y in range(span):
                    for x in range(span):
                        if pre[y + F][x + F] - pre[y][x + F] - pre[y + F][x] + pre[y][x] > need:
                            hits.setdefault(y * span + x, []).append(f)
    pairs = 2 * (FLASH_MAX + 1)  # transitions that make one flash more than allowed
    runs: list[tuple[float, float]] = []
    for frames in hits.values():
        frames = sorted(set(frames))
        for i in range(len(frames) - pairs + 1):
            if (frames[i + pairs - 1] - frames[i]) / fps < 1.0:  # all of them inside one second
                runs.append((frames[i] / fps, frames[i + pairs - 1] / fps))
    merged: list[tuple[float, float]] = []
    for s, e in sorted(runs):
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(e, merged[-1][1]))
        else:
            merged.append((s, e))
    return merged


def frames_problem(count: int, duration: float, fps: int = FPS) -> str:
    """G-frames: a render can exit cleanly and still drop frames (brag-slim, step 3); the count must be duration x fps, within one."""
    want = round(duration * fps)
    return "" if abs(count - want) <= 1 else f"{count} frames, {duration:.2f}s at {fps}fps needs {want}"


def spread(stats: dict[str, float]) -> int:
    return int(max(stats.get(f"{c}MAX", 255) - stats.get(f"{c}MIN", 0) for c in "YUV"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", type=Path)
    parser.add_argument("--srt", type=Path, help="captions.srt, to time the end hold and check caption limits")
    parser.add_argument("--plan", type=Path, help="showhow-plan.md, to skip scenes marked 'Hold: yes' in G-still")
    args = parser.parse_args()

    frames, duration = measure(args.video)
    failed = False

    runs = blank_runs(frames)
    if runs:
        failed = True
        where = ", ".join(f"{s:.2f}s ({n} frames)" for s, n in runs)
        print(f"G-blank FAIL: blank runs over {MAX_BLANK_RUN} frames at {where}")
    else:
        print(f"G-blank PASS: no blank run over {MAX_BLANK_RUN} frames in {len(frames)} frames")

    if problem := frames_problem(len(frames), duration):
        failed = True
        print(f"G-frames FAIL: {problem}; render again and check render.log for dropped frames")
    else:
        print(f"G-frames PASS: {len(frames)} frames for {duration:.2f}s")

    exempt = []
    if args.plan:
        from plan_gates import parse_plan  # here, not at the top: plan_gates imports this module
        exempt = [(sc["start"], sc["start"] + sc["secs"]) for sc in parse_plan(args.plan.read_text(encoding="utf-8"))["scenes"] if sc["hold"]]
    if args.srt:
        exempt.append((last_caption_end(args.srt), float("inf")))
    dead = still_runs(measure_motion(args.video), exempt)
    if dead:
        failed = True
        where = ", ".join(f"{s:.1f}s-{s + n:.1f}s" for s, n in dead)
        print(f"G-still FAIL: nothing moves above the captions at {where}; add motion or cut")
    else:
        print(f"G-still PASS: no run over {STILL_MAX_RUN:.0f}s under {STILL_CHANGE}% change per frame")

    if flashes := flash_runs(args.video):
        failed = True
        where = ", ".join(f"{s:.1f}s-{e:.1f}s" for s, e in flashes)
        print(f"G-flash FAIL: more than {FLASH_MAX} general flashes in a second at {where}; slow or remove the luminance changes")
    else:
        print(f"G-flash PASS: no more than {FLASH_MAX} general flashes in any second (red flashes are not measured: left to a person)")

    if args.srt:
        srt_text = args.srt.read_text(encoding="utf-8")
        problems, warnings = caption_problems(srt_text), caption_warnings(srt_text)
        warned = "; warning: " + "; ".join(warnings) + "; slow the narration, the captions match it" if warnings else ""
        if problems:
            failed = True
            print("G-captions FAIL: " + "; ".join(problems) + warned)
        else:
            print(f"G-captions PASS: lines within {CAPTION_LINE_MAX} characters, line count and reading time within limits" + warned)
        width, height = frame_size(args.video)
        if problem := first_cue_problem(srt_text, narrow=width <= height):
            failed = True
            print(f"G-first FAIL: {problem}; start the narration sooner")
        elif not any(not p for *_, p in cues(srt_text)):
            print("G-first PASS: no captions")
        else:
            print("G-first PASS: " + ("the voice starts in time" if width <= height else "landscape: no first-second limit"))
        tail = duration - last_caption_end(args.srt)
        credits = (args.srt.parent / "credits.txt").exists()
        limit = END_TAIL_MAX_CREDITS if credits else END_TAIL_MAX
        why = ", credits.txt found" if credits else ""
        if tail > limit:
            failed = True
            print(f"G-end FAIL: video runs {tail:.2f}s past the last caption (max {limit}s{why}); end sooner")
        elif tail < END_TAIL_MIN:
            print(f"G-end PASS (note): {tail:.2f}s past the last caption; under {END_TAIL_MIN}s the result may cut off before it is read")
        else:
            print(f"G-end PASS: {tail:.2f}s past the last caption (max {limit}s{why})")
    else:
        print("G-captions SKIPPED: no --srt given")
        print("G-first SKIPPED: no --srt given")
        print("G-end SKIPPED: no --srt given")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
