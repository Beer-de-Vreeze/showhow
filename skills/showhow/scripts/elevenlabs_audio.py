#!/usr/bin/env python3
"""ElevenLabs music and sound effects for a plan with `music: elevenlabs` / `sfx: elevenlabs`.

  uv run --project <skill-dir>/scripts [--group elevenlabs] python <skill-dir>/scripts/elevenlabs_audio.py showhow-plan.md \
      --work <output-dir>/work --sfx-out <output-dir>/composition/assets/sfx/fetched [--music] [--sfx] [--prompts] \
      [--music-file <file>] [--sfx-dir <dir>]

--music  one instrumental bed, the video's length plus TAIL seconds, composed with the plan's "- music-model:" id and saved
         as <work>/music/elevenlabs-bed.mp3. That raw file then takes the same trim, fade, beat-lock and duck path as any
         other bed (suno_music.py's trim step); this script does not trim.
--sfx    one clip per distinct Audio-line prompt in the plan's scenes, in <sfx-out>. An Audio line is "<prompt>[, <N>s]";
         "none" and "music ..." parts (split on ";") are not prompts. N is clamped to 0.1-30s (the API range). A clip
         that already exists is not generated again, so a re-run makes no calls.
Both append one line to <work>/sources.md (vendor, model, prompt, date) and need no credit line, so any "Music:" line is
removed from credits.txt next to the work folder. Model ids: the plan's music-model, and narrate.SFX_MODEL for effects.

Client: narrate.voice_for, the same seam as narration. With ELEVENLABS_API_KEY it calls the SDK; with the agent's connector,
run --prompts to list each clip's file name, prompt and seconds, generate them, then pass --music-file / --sfx-dir.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import os
import re
import sys
from datetime import date
from pathlib import Path

import narrate
from plan_gates import parse_plan

TAIL = 2  # seconds of bed beyond the video, for the fade-out
MUSIC_MS = (3000, 600000)  # API range for music_length_ms
SFX_SECS = (0.1, 30.0)  # API range for sound effects


def sfx_prompts(scenes: list[dict]) -> list[tuple[str, float | None, str]]:
    """Distinct (prompt, clamped seconds, file name) from the scenes' Audio lines, in plan order."""
    found, seen = [], set()
    for sc in scenes:
        for part in sc.get("audio", "").split(";"):
            part = part.strip().strip("[]`* ")
            if not part or part.lower() == "none" or part.lower().startswith("music"):
                continue
            m = re.search(r",?\s*(\d+(?:\.\d+)?)\s*s$", part)
            secs = min(max(float(m.group(1)), SFX_SECS[0]), SFX_SECS[1]) if m else None
            prompt = part[: m.start()].strip() if m else part
            key = f"{prompt.lower()}|{secs}"
            if prompt and key not in seen:
                seen.add(key)
                slug = re.sub(r"[^a-z0-9]+", "-", prompt.lower()).strip("-")[:30]
                found.append((prompt, secs, f"{slug}-{hashlib.sha1(key.encode()).hexdigest()[:6]}.mp3"))
    return found


def music_prompt(text: str, style: str) -> str:
    direction = (re.search(r"^- Direction:\s*(.+)$", text, re.M) or [None, style])[1].strip()
    return f"instrumental background bed, {direction}, steady, sparse, light on the mids so a voice sits on top, no vocals"


def note(work: Path, line: str) -> None:
    work.mkdir(parents=True, exist_ok=True)
    sources = work / "sources.md"
    old = sources.read_text(encoding="utf-8") if sources.exists() else ""
    sources.write_text(old + ("\n" if old and not old.endswith("\n") else "") + line + "\n", encoding="utf-8")


def drop_music_credit(credits: Path) -> None:
    if credits.exists():
        kept = [l for l in credits.read_text(encoding="utf-8").splitlines(keepends=True) if not l.startswith("Music:")]
        credits.write_text("".join(kept), encoding="utf-8") if kept else credits.unlink()


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", type=Path)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--sfx-out", type=Path, required=True)
    p.add_argument("--music", action="store_true")
    p.add_argument("--sfx", action="store_true")
    p.add_argument("--prompts", action="store_true", help="print the sfx clips to generate with the connector, and stop")
    p.add_argument("--music-file", type=Path, help="connector: the music bed the agent generated")
    p.add_argument("--sfx-dir", type=Path, help="connector: a folder of clips named as --prompts prints them")
    return p.parse_args(argv)


def main(argv: list[str] | None = None, client: narrate.Voice | None = None, env=None) -> None:
    args = parse(sys.argv[1:] if argv is None else argv)
    text = args.plan.read_text(encoding="utf-8")
    plan = parse_plan(text)
    if plan["errors"]:
        raise SystemExit("the plan doesn't parse; run plan_gates.py first:\n" + "\n".join(plan["errors"]))
    audio, scenes = plan["audio"], plan["scenes"]
    clips = sfx_prompts(scenes)
    if args.prompts:
        for prompt, secs, name in clips:
            print(f"{name}  {prompt}  ({'' if secs is None else f'{secs:g}s'})")
        return
    if args.music and audio["music"] != "elevenlabs":
        raise SystemExit("the plan's music is not elevenlabs")
    if args.sfx and audio["sfx"] != "elevenlabs":
        raise SystemExit("the plan's sfx is not elevenlabs")
    if args.music and not audio["music_model"]:
        raise SystemExit("music elevenlabs needs an explicit model id: add '- music-model: <id>' (music_v2_5) to the plan's ## Audio section")
    client = client or narrate.voice_for(None, os.environ if env is None else env, args.music_file, args.sfx_dir)
    today = date.today().isoformat()
    if args.music:
        video = sum(sc["secs"] for sc in scenes)
        ms = (math.ceil(video) + TAIL) * 1000
        if ms > MUSIC_MS[1]:
            raise SystemExit(f"a {video:g}s video is longer than the {MUSIC_MS[1] // 1000}s ElevenLabs music allows")
        prompt, bed = music_prompt(text, plan["style"]), args.work / "music" / "elevenlabs-bed.mp3"
        bed.parent.mkdir(parents=True, exist_ok=True)
        client.music(prompt, audio["music_model"], max(ms, MUSIC_MS[0]), True, bed)
        note(args.work, f"- Music: ElevenLabs {audio['music_model']}, instrumental, prompt \"{prompt}\", paid plan, {today}. No credit line needed.")
        drop_music_credit(args.work.parent / "credits.txt")
        print(f"music bed: {bed} ({ms // 1000}s); trim, fade, beat-lock and duck it like any bed")
    if args.sfx:
        args.sfx_out.mkdir(parents=True, exist_ok=True)
        made = 0
        for prompt, secs, name in clips:
            dest = args.sfx_out / name
            if dest.is_file():
                continue
            client.sfx(prompt, secs, dest)
            made += 1
            note(args.work, f"- SFX: ElevenLabs {narrate.SFX_MODEL}, prompt \"{prompt}\"{'' if secs is None else f' ({secs:g}s)'}, paid plan, {today}. No credit line needed.")
        print(f"sfx: {made} generated, {len(clips) - made} already in {args.sfx_out}")


if __name__ == "__main__":
    main()
