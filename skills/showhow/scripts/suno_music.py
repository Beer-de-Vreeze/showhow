#!/usr/bin/env python3
"""The music path for `music: suno` (references/audio.md, "Suno and ElevenLabs"). showhow never calls Suno.

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/suno_music.py <output-dir> [--voice clip.wav ...]
      [--suno-plan Pro] [--video-seconds N]

Reads <output-dir>/showhow-plan.md (style, direction, title, total length) and looks for the dropped track in
<output-dir>/work/music/ (the plan's "- track:" file first, else the newest audio file). Exit code says where the run stands:
  2  no track yet: prints the copy-ready Suno block (video length + 2s); the run waits for the file
  3  the track is shorter than the video: prints one request for a longer take; never loops
  0  track ready: composition/assets/music/suno-bed.mp3 (audio only, trimmed to the video length plus a short tail with a
     fade-out, starting where the beat grid begins), its cue files in composition/assets/music/cues/, and
     work/music/music.json with start_offset, tempo and duck_volume (the bed's data-volume under narration)
Also appends the Suno line to work/sources.md and removes any "Music:" line from credits.txt (Suno needs no credit).
The cue analysis is analyze_music_cues.py through uv's `music` group; when it cannot run, the offset stays 0 and the
output says to run `npx hyperframes beats` once the bed is wired into the composition.
Voice clips default to composition/assets/voice/*.wav; the bed sits DUCK_DB under the quietest (references/audio.md owns the rule).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

from plan_gates import parse_plan

SCRIPTS = Path(__file__).resolve().parent
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
BPM = {"clean": 100, "friendly": 105, "quick-tip": 110, "release": 120, "hype": 128}
EXCLUDE = "vocals, lyrics, spoken word, choir, rap, drum solo, risers, heavy drops"
LEAD = 2  # seconds Suno is asked for beyond the video
TAIL, FADE = 1.0, 2.0  # the bed runs this long past the video and fades out over the last FADE seconds
MIN_OFFSET = 2.0  # a beat grid starting earlier is left alone
DUCK_DB = 20  # WCAG 1.4.7


def sh(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as e:
        return 127, str(e)
    return p.returncode, p.stdout + p.stderr


def duration(path: Path) -> float:
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])[1].strip())


def lufs(path: Path) -> float | None:
    """Integrated loudness (ffmpeg ebur128); None for a clip too short or quiet to measure."""
    found = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", sh(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"])[1])
    return float(found[-1]) if found and float(found[-1]) > -60 else None


def analyze(track: Path, stem: Path, window: float) -> dict | None:
    code, _ = sh(["uv", "run", "--project", str(SCRIPTS), "--group", "music", "python", str(SCRIPTS / "analyze_music_cues.py"), str(track),
                  "--output-json", f"{stem}.music-cues.json", "--output-md", f"{stem}.music-cues.md", "--window-duration", str(window)])
    return json.loads(Path(f"{stem}.music-cues.json").read_text(encoding="utf-8")) if code == 0 else None


def suno_block(plan: dict, text: str, length: int) -> str:
    title = (re.search(r"^# Showhow Plan:\s*(.+)$", text, re.M) or [None, "Showhow video"])[1].strip()
    direction = (re.search(r"^- Direction:\s*(.+)$", text, re.M) or [None, plan["style"]])[1].strip()
    bpm = BPM[plan["style"]]
    return "\n".join([
        "Make this on suno.com (Custom Mode), then save the track to <output-dir>/work/music/ and tell me \"done\".",
        "Keep artist, client and product names out of the style: Suno trains on what you submit.",
        "",
        f"Title: {title}",
        f"Style: instrumental, {direction}, steady {bpm} BPM, sparse, light on the mids so a voice sits on top",
        "Instrumental: on (no lyrics)",
        f"Exclude styles: {EXCLUDE}",
        "Variety: off",
        f"Length: {length} s ({length - LEAD}s video + {LEAD}s)",
    ])


def run(out: Path, voice: list[Path] | None = None, suno_plan: str | None = None, video_seconds: float | None = None) -> tuple[int, str]:
    text = (out / "showhow-plan.md").read_text(encoding="utf-8")
    plan = parse_plan(text)
    if plan["errors"]:
        return 1, "plan does not parse: " + "; ".join(plan["errors"])
    engine = plan["audio"]["music"]  # suno, or elevenlabs: elevenlabs_audio.py --music drops work/music/elevenlabs-bed.mp3 and this trims it
    if engine not in ("suno", "elevenlabs"):
        return 1, "the plan's music is not suno or elevenlabs"
    video = video_seconds or sum(s["secs"] for s in plan["scenes"])
    folder = out / "work" / "music"
    named = plan["audio"]["track"] and (out / plan["audio"]["track"]) or None
    found = [p for p in folder.glob("*") if p.suffix.lower() in AUDIO_EXT] if folder.is_dir() else []
    track = named if named and named.is_file() else max(found, key=lambda p: p.stat().st_mtime, default=None)
    if engine == "elevenlabs":
        track = folder / "elevenlabs-bed.mp3"
        if not track.is_file():
            return 2, f"No bed yet: run elevenlabs_audio.py <plan> --work <output-dir>/work --sfx-out <dir> --music first ({track})."
    if track is None:
        return 2, suno_block(plan, text, math.ceil(video) + LEAD) + f"\n\nWaiting for the track in {folder}."

    # The cover-art stream breaks analysis, so analyse an audio-only copy.
    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp) / "clean.wav"
        if sh(["ffmpeg", "-y", "-i", str(track), "-map", "0:a:0", "-vn", str(clean)])[0]:
            return 1, f"cannot read audio from {track}"
        length, notes = duration(clean), []
        whole = analyze(clean, Path(tmp) / "whole", 1e6)
    first = next((c["time"] for c in (whole or {}).get("strongCues", []) if c["kind"] == "strong_beat"), 0.0)
    offset = round(first, 2) if first >= MIN_OFFSET else 0.0
    if whole is None:
        notes.append("cue analysis unavailable: wire the bed into the composition, run `npx hyperframes beats <output-dir>/composition` and pick the strong beats from it")
    if length - offset < video:
        why = f", and its beat grid only starts at {offset}s" if offset else ""
        return 3, (f"The track is {length:.0f}s{why}; the video needs {video:.0f}s. Ask for a longer take "
                   f"({'compose a longer bed again' if engine == 'elevenlabs' else 'Suno: a longer length, or Extend, saved in ' + str(folder) + ' and tell me done'}). showhow never loops a short track.")

    seg = min(video + TAIL, length - offset)
    bed_dir = out / "composition" / "assets" / "music"
    (bed_dir / "cues").mkdir(parents=True, exist_ok=True)
    name = f"{engine}-bed"
    bed = bed_dir / f"{name}.mp3"
    code, log = sh(["ffmpeg", "-y", "-ss", str(offset), "-t", f"{seg:.3f}", "-i", str(track), "-map", "0:a:0", "-vn", "-map_metadata", "-1",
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

    sources = out / "work" / "sources.md"
    old = sources.read_text(encoding="utf-8") if sources.exists() else ""
    if engine == "suno" and track.name not in old:  # elevenlabs_audio.py wrote its own line
        line = (f"- Music: Suno track {track.name}, instrumental, made on suno.com from the plan's style and direction "
                f"(Suno plan: {suno_plan or 'not recorded, Pro or above needed'}), {date.today().isoformat()}; trimmed from {offset}s. "
                "showhow never called Suno; no credit line is needed.\n")
        sources.write_text(old + ("\n" if old and not old.endswith("\n") else "") + line, encoding="utf-8")
    credits = out / "credits.txt"
    if credits.exists():
        kept = [l for l in credits.read_text(encoding="utf-8").splitlines(keepends=True) if not l.startswith("Music:")]
        credits.write_text("".join(kept), encoding="utf-8") if kept else credits.unlink()
    return 0, "\n".join([f"Bed ready: {bed} ({seg:.1f}s from {offset}s, tempo {info['tempo']}, volume under voice {info['duck_volume']})", *notes])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--voice", type=Path, nargs="*", help="narration clips to measure (default composition/assets/voice/*.wav)")
    ap.add_argument("--suno-plan", help="the Suno subscription plan, for work/sources.md")
    ap.add_argument("--video-seconds", type=float, help="the real video length when the plan's total has moved")
    a = ap.parse_args()
    code, text = run(a.output_dir, a.voice, a.suno_plan, a.video_seconds)
    print(text, file=sys.stderr if code == 1 else sys.stdout)
    sys.exit(code)


if __name__ == "__main__":
    main()
