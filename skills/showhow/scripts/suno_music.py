#!/usr/bin/env python3
"""The music path for `music: suno` (references/audio.md, "Suno (`--music suno`, opt-in)"). showhow never calls Suno.

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/suno_music.py <output-dir> [--voice clip.wav ...]
      [--suno-plan Pro] [--video-seconds N] [--start S]

Reads <output-dir>/showhow-plan.md (style, direction, title, total length) and looks for the dropped track in
<output-dir>/work/music/ (the plan's "- track:" file first, which must lie inside that folder, else the newest audio
file). Exit code says where the run stands:
  2  no track yet: prints the copy-ready Suno block (video length + audio_common.BED_EXTRA); the run waits for the file
  3  the track is shorter than the video (from --start, else from 0): prints one request for a longer take; never loops
  0  track ready: composition/assets/music/suno-bed.mp3 (audio only, trimmed to the video length plus TRIM_TAIL with a
     fade-out, starting at the first strong beat; when that leaves too little, at the latest start that still fits, keeping
     part of the intro; --start S overrides; the output says which start and why), its cue files in composition/assets/music/cues/, and
     work/music/music.json with start_offset, tempo and duck_volume (the bed's data-volume under narration).
     The plan's ## Audio gets "- track: work/music/<file>", so P-audio stops waiting.
Also appends the Suno line to work/sources.md and removes any "Music:" line from credits.txt (Suno needs no credit).
The cue analysis is analyze_music_cues.py through uv's `music` group; when it cannot run, the offset stays 0 and the
output says to run `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats` once the bed is wired into the composition.
Voice clips default to composition/assets/voice/*.wav; the bed sits audio_common.DUCK_DB under the quietest.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

from audio_common import BED_EXTRA, DUCK_DB, add_source, drop_music_credit
from narrate import length
from plan_gates import parse_plan
from tools import run_cli

SCRIPTS = Path(__file__).resolve().parent
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
BPM = {"clean": 100, "friendly": 105, "quick-tip": 110, "release": 120, "hype": 128}
EXCLUDE = "vocals, lyrics, spoken word, choir, rap, drum solo, risers, heavy drops"
TRIM_TAIL, FADE = 1.0, 2.0  # the trimmed bed runs this long past the video and fades out over the last FADE seconds
MIN_OFFSET = 2.0  # a beat grid starting earlier is left alone


def lufs(path: Path) -> float | None:
    """Integrated loudness (ffmpeg ebur128); None for a clip too short or quiet to measure."""
    found = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", run_cli(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"])[1])
    return float(found[-1]) if found and float(found[-1]) > -60 else None


def analyze(track: Path, stem: Path, window: float) -> dict | None:
    code, _ = run_cli(["uv", "run", "--project", str(SCRIPTS), "--group", "music", "python", str(SCRIPTS / "analyze_music_cues.py"), str(track),
                       "--output-json", f"{stem}.music-cues.json", "--output-md", f"{stem}.music-cues.md", "--window-duration", str(window)])
    return json.loads(Path(f"{stem}.music-cues.json").read_text(encoding="utf-8")) if code == 0 else None


def suno_block(plan: dict, text: str, secs: int) -> str:
    title = (re.search(r"^# Showhow Plan:\s*(.+)$", text, re.M) or [None, "Showhow video"])[1].strip()
    bpm = BPM[plan["style"]]
    return "\n".join([
        "Make this on suno.com (Custom Mode), then save the track to <output-dir>/work/music/ and tell me \"done\".",
        "Keep artist, client and product names out of the style: Suno trains on what you submit.",
        "",
        f"Title: {title}",
        f"Style: instrumental, {plan['direction'] or plan['style']}, steady {bpm} BPM, sparse, light on the mids so a voice sits on top",
        "Instrumental: on (no lyrics)",
        f"Exclude styles: {EXCLUDE}",
        "Variety: off",
        f"Length: {secs} s ({secs - BED_EXTRA}s video + {BED_EXTRA}s)",
    ])


def write_track(plan_path: Path, rel: str) -> None:
    """Set "- track: <rel>" in the plan's ## Audio section (replacing an old one, else after its "- music:" line)."""
    text = plan_path.read_text(encoding="utf-8")
    sec = re.search(r"^## Audio\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    body = sec.group(1)
    if re.search(r"^[-*]\s*track:", body, re.M):
        body = re.sub(r"^[-*]\s*track:.*$", lambda _: f"- track: {rel}", body, count=1, flags=re.M)
    else:
        body = re.sub(r"^([-*]\s*music:.*)$", lambda m: f"{m[1]}\n- track: {rel}", body, count=1, flags=re.M)
    plan_path.write_text(text[:sec.start(1)] + body + text[sec.end(1):], encoding="utf-8")


def run(out: Path, voice: list[Path] | None = None, suno_plan: str | None = None, video_seconds: float | None = None,
        start: float | None = None) -> tuple[int, str]:
    text = (out / "showhow-plan.md").read_text(encoding="utf-8")
    plan = parse_plan(text)
    if plan["errors"]:
        return 1, "plan does not parse: " + "; ".join(plan["errors"])
    engine = plan["audio"]["music"]  # suno, or elevenlabs: elevenlabs_audio.py --music drops work/music/elevenlabs-bed.mp3 and this trims it
    if engine not in ("suno", "elevenlabs"):
        return 1, "the plan's music is not suno or elevenlabs"
    video = video_seconds or sum(s["secs"] for s in plan["scenes"])
    folder = out / "work" / "music"
    named = None
    if plan["audio"]["track"]:
        named = (out / plan["audio"]["track"]).resolve()
        if not named.is_relative_to(folder.resolve()):
            return 1, f"the plan's track {plan['audio']['track']!r} is outside work/music; save the track in {folder} and name it there"
    found = [p for p in folder.glob("*") if p.suffix.lower() in AUDIO_EXT] if folder.is_dir() else []
    track = named if named and named.is_file() else max(found, key=lambda p: p.stat().st_mtime, default=None)
    if engine == "elevenlabs":
        track = folder / "elevenlabs-bed.mp3"
        if not track.is_file():
            return 2, f"No bed yet: run elevenlabs_audio.py <plan> --work <output-dir>/work --sfx-out <dir> --music first ({track})."
    if track is None:
        return 2, suno_block(plan, text, math.ceil(video) + BED_EXTRA) + f"\n\nWaiting for the track in {folder}."

    # The cover-art stream breaks analysis, so analyse an audio-only copy.
    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp) / "clean.wav"
        if run_cli(["ffmpeg", "-y", "-i", str(track), "-map", "0:a:0", "-vn", str(clean)])[0]:
            return 1, f"cannot read audio from {track}"
        try:
            secs = length(run_cli, clean)
        except SystemExit as e:
            return 1, str(e)
        notes = []
        whole = analyze(clean, Path(tmp) / "whole", 1e6)
    first = next((c["time"] for c in (whole or {}).get("strongCues", []) if c["kind"] == "strong_beat"), 0.0)
    if whole is None:
        notes.append("cue analysis unavailable: wire the bed into the composition, run `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats <output-dir>/composition` and pick the strong beats from it")
    if start is not None:
        offset, why = round(start, 2), "set with --start"
    elif first < MIN_OFFSET:
        offset, why = 0.0, "the beat grid starts at the top"
    elif secs - first >= video + TRIM_TAIL:
        offset, why = round(first, 2), "the first strong beat, past a beatless intro"
    else:  # the grid starts too late: the latest start that still fits keeps part of the intro (English promo run, 2026-11-30)
        offset = round(max(0.0, secs - video - TRIM_TAIL), 2)
        why = f"the beat grid starts at {first:.2f}s, too late to fit the video, so part of the intro stays"
    if secs - offset < video:
        why = f", and the bed starts at {offset}s ({why})" if offset else ""
        return 3, (f"The track is {secs:.0f}s{why}; the video needs {video:.0f}s. Ask for a longer take "
                   f"({'compose a longer bed again' if engine == 'elevenlabs' else 'Suno: a longer length, or Extend, saved in ' + str(folder) + ' and tell me done'}). showhow never loops a short track.")

    seg = min(video + TRIM_TAIL, secs - offset)
    bed_dir = out / "composition" / "assets" / "music"
    (bed_dir / "cues").mkdir(parents=True, exist_ok=True)
    name = f"{engine}-bed"
    bed = bed_dir / f"{name}.mp3"
    code, log = run_cli(["ffmpeg", "-y", "-ss", str(offset), "-t", f"{seg:.3f}", "-i", str(track), "-map", "0:a:0", "-vn", "-map_metadata", "-1",
                         "-af", f"afade=t=out:st={seg - FADE:.3f}:d={FADE}", "-c:a", "libmp3lame", "-q:a", "2", str(bed)])
    if code:
        return 1, f"trim failed: {log[-300:]}"
    cues = analyze(bed, bed_dir / "cues" / name, video) if whole else None
    info = {"track": track.name, "bed": f"assets/music/{name}.mp3", "video_seconds": video, "start_offset": offset,
            "tempo": cues and cues["tempo"], "cues": cues and f"assets/music/cues/{name}.music-cues.json", "duck_volume": None}

    clips = voice if voice is not None else sorted((out / "composition" / "assets" / "voice").glob("*.wav"))
    voice_l, bed_l = [lufs(c) for c in clips], lufs(bed)
    voice_l = [v for v in voice_l if v is not None]
    if voice_l and bed_l is not None:  # bed volume = 10 ^ ((voice - bed - DUCK_DB) / 20), floored so rounding never closes the gap
        info["duck_volume"] = min(1.0, math.floor(10 ** ((min(voice_l) - bed_l - DUCK_DB) / 20) * 1e4) / 1e4)
    else:
        notes.append("no voice clip measured yet: rerun with --voice <clip.wav> to get the duck level")
    (folder / "music.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")

    if engine == "suno":  # elevenlabs_audio.py wrote its own line, and P-audio needs no track for it
        write_track(out / "showhow-plan.md", track.resolve().relative_to(out.resolve()).as_posix())
        sources = out / "work" / "sources.md"
        if track.name not in (sources.read_text(encoding="utf-8") if sources.exists() else ""):
            add_source(out / "work", f"- Music: Suno track {track.name}, instrumental, made on suno.com from the plan's style and direction "
                                     f"(Suno plan: {suno_plan or 'not recorded, Pro or above needed'}), {date.today().isoformat()}; trimmed from {offset}s. "
                                     "showhow never called Suno; no credit line is needed.")
    drop_music_credit(out / "credits.txt")
    return 0, "\n".join([f"Bed ready: {bed} ({seg:.1f}s from {offset}s: {why}; tempo {info['tempo']}, volume under voice {info['duck_volume']})", *notes])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--voice", type=Path, nargs="*", help="narration clips to measure (default composition/assets/voice/*.wav)")
    ap.add_argument("--suno-plan", help="the Suno subscription plan, for work/sources.md")
    ap.add_argument("--video-seconds", type=float, help="the real video length when the plan's total has moved")
    ap.add_argument("--start", type=float, help="where the bed starts in the track, in seconds (overrides the automatic choice)")
    a = ap.parse_args()
    if a.start is not None and a.start < 0:
        ap.error("--start must be 0 or more")
    code, text = run(a.output_dir, a.voice, a.suno_plan, a.video_seconds, a.start)
    print(text, file=sys.stderr if code == 1 else sys.stdout)
    sys.exit(code)


if __name__ == "__main__":
    main()
