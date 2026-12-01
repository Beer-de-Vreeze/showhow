#!/usr/bin/env python3
"""ElevenLabs music and sound effects for a plan with `music: elevenlabs` / `sfx: elevenlabs`.

  uv run --project <skill-dir>/scripts [--group elevenlabs] python <skill-dir>/scripts/elevenlabs_audio.py showhow-plan.md \
      --work <output-dir>/work --sfx-out <output-dir>/composition/assets/sfx/fetched [--music] [--sfx] [--prompts] \
      [--music-file <file>] [--sfx-dir <dir>] [--elevenlabs-plan <tier>]

--music  one instrumental bed, the video's length plus audio_common.BED_EXTRA seconds, composed with the plan's
         "- music-model:" id and saved as <work>/music/elevenlabs-bed.mp3. That raw file then takes the same trim, fade,
         beat-lock and duck path as any other bed (suno_music.py's trim step); this script does not trim. A re-run with
         the same prompt, model and length reuses the bed, so it makes no call.
--sfx    one clip per distinct Audio-line prompt in the plan's scenes, in <sfx-out>. An Audio line is "<prompt>[, <N>s]";
         "none" and "music ..." parts (split on ";") are not prompts. N is clamped to 0.5-30s (the API range). A clip
         that already exists is not generated again, so a re-run makes no calls.
Both append one line to <work>/sources.md (vendor, model, prompt, plan tier from --elevenlabs-plan, date) and need no
credit line, so any "Music:" line is removed from credits.txt next to the work folder. Model ids: the plan's
music-model, and elevenlabs_client.SFX_MODEL for effects.

Client: elevenlabs_client.voice_for, the same seam as narration. With ELEVENLABS_API_KEY it calls the SDK; with the agent's
connector, run --prompts to list each clip's file name, prompt and seconds, generate them, then pass --music-file / --sfx-dir.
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

from audio_common import BED_EXTRA, add_source, drop_music_credit, elevenlabs_plan
from elevenlabs_client import SFX_MODEL, Voice, fresh, remember, voice_for
from plan_gates import parse_plan

MUSIC_MS = (3000, 600000)  # API range for music_length_ms
SFX_SECS = (0.5, 30.0)  # API range for sound effects (0.4s answers 400, checked 2026-11-30)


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


def music_prompt(plan: dict) -> str:
    return f"instrumental background bed, {plan['direction'] or plan['style']}, steady, sparse, light on the mids so a voice sits on top, no vocals"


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
    p.add_argument("--elevenlabs-plan", help="the ElevenLabs subscription tier, for work/sources.md")
    return p.parse_args(argv)


def main(argv: list[str] | None = None, client: Voice | None = None, env=None) -> None:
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
    client = client or voice_for(None, os.environ if env is None else env, args.music_file, args.sfx_dir)
    today, tier = date.today().isoformat(), elevenlabs_plan(args.elevenlabs_plan)
    if args.music:
        video = sum(sc["secs"] for sc in scenes)
        ms = (math.ceil(video) + BED_EXTRA) * 1000
        if ms > MUSIC_MS[1]:
            raise SystemExit(f"a {video:g}s video is longer than the {MUSIC_MS[1] // 1000}s ElevenLabs music allows")
        bed = args.work / "music" / "elevenlabs-bed.mp3"
        key = {"prompt": music_prompt(plan), "model": audio["music_model"], "length_ms": max(ms, MUSIC_MS[0])}
        bed.parent.mkdir(parents=True, exist_ok=True)
        if fresh(client, bed, key):
            client.music(key["prompt"], key["model"], key["length_ms"], True, bed)
            remember(bed, key)
            add_source(args.work, f"- Music: ElevenLabs {key['model']}, instrumental, prompt \"{key['prompt']}\", {tier}, {today}. No credit line needed.")
            print(f"music bed: {bed} ({ms // 1000}s); trim, fade, beat-lock and duck it like any bed")
        else:
            print(f"music bed: {bed} already made from this prompt and length; no call")
        drop_music_credit(args.work.parent / "credits.txt")
    if args.sfx:
        args.sfx_out.mkdir(parents=True, exist_ok=True)
        made = 0
        for prompt, secs, name in clips:
            dest = args.sfx_out / name
            if dest.is_file():
                continue
            client.sfx(prompt, secs, dest)
            made += 1
            add_source(args.work, f"- SFX: ElevenLabs {SFX_MODEL}, prompt \"{prompt}\"{'' if secs is None else f' ({secs:g}s)'}, {tier}, {today}. No credit line needed.")
        print(f"sfx: {made} generated, {len(clips) - made} already in {args.sfx_out}")


if __name__ == "__main__":
    main()
