#!/usr/bin/env python3
"""Turn a plan's scenes into one narration clip per voiced scene, for the plan's tts engine.

  uv run --project <skill-dir>/scripts <skill-dir>/scripts/narrate.py showhow-plan.md \
      --out <output-dir>/composition/assets/voice --work <output-dir>/work [--take <file>] [--script] [--teaser] [--elevenlabs-plan <tier>]

With the ElevenLabs SDK: uv run --project <skill-dir>/scripts --group elevenlabs ... (key from ELEVENLABS_API_KEY).

Each voiced scene (a "Narration:" line other than none, - or n/a) is voiced from its "Spoken:" line when it has one,
else from the narration, without markdown emphasis; captions keep the narration as written ("6.7" shown, "six point
seven" spoken), also without the emphasis marks.

kokoro      one `hyperframes tts` call per scene with the ## Audio voice, else the ## Style "- Voice:", else
            KOKORO_VOICE, then `hyperframes transcribe` per clip.
elevenlabs  one take for the whole narration with a pause marker between scenes, transcribed once, split at the
            pauses (the longest silences ffmpeg's silencedetect finds, confirmed by the transcript: no word may run
            through a whole pause and every clip has words; words whisper times inside a pause move to just after it,
            since the silence is measured). The take keeps its extension (take.mp3, or the --take file's). The take comes from the SDK when ELEVENLABS_API_KEY is set, or
            from --take <file> when the agent generated it with its ElevenLabs connector (print the text to send with
            --script; a Kokoro plan is refused). With neither, the run stops; it never falls back to Kokoro.
            A take made from the same text, voice and model is reused (no call); a new take adds one line to
            <work>/sources.md (model, voice id, --elevenlabs-plan tier, date).

The plan's language is the first code of its "- languages:" line (a language plan, showhow-plan.<lang>.md, has one):
a language other than en transcribes with a multilingual whisper model and -l <code>, never the CLI's English-only default.

Writes <out>/scene-NN.wav, <work>/tx/words-NN.json (word times per clip, for captions and the mispronunciation
check) and <work>/narration.json ([{scene, clip, length, secs, caption, spoken}]). A scene whose clip plus HOLD is
longer than the scene is lengthened in the plan's heading, never shortened; the plan gates then re-run, and the run
exits non-zero naming any gate the lengthening broke.

--teaser voices a promo's or update's "## Teaser" lines ("- <scene> - Ns: <line>") instead of the scenes, as their own
take (<work>/teaser-take.*): `--script --teaser` prints its text, and a run writes <out>/teaser-NN.wav (out is
composition-teaser/assets/voice), <work>/tx/teaser-words-NN.json and <work>/narration-teaser.json, with the same cut
logic. It never edits the plan: a clip plus HOLD longer than its line's seconds is printed, to shorten the line.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path
from datetime import date
from typing import Callable

from audio_common import add_source, elevenlabs_plan
from elevenlabs_client import ConnectorTake, Voice, fresh, remember, voice_for
from plan_gates import check_plan, filled, has_teaser, parse_plan, section, teaser_lines
from tools import hyperframes, run_cli, tool

KOKORO_VOICE = "af_heart"
HOLD = 0.8  # 0.3s before the voice starts plus 0.5s after it ends (references/step-3-compose.md)
PAUSE = 1.5  # seconds between scenes in a take; a cut needs a silence well over a breath
MIN_GAP = 0.5  # silencedetect's shortest silence
WHISPER_MULTI = "small"  # multilingual whisper model (hyperframes transcribe --help, the pinned version)
PAD = 0.05  # kept on each side of a clip so a cut never clips a consonant
WORD = 0.18  # seconds given to each word moved out of a pause, at least (a short word)

Run = Callable[[list[str]], tuple[int, str]]


def plain(text: str) -> str:
    """Text without markdown emphasis or code marks ("**Save**" -> "Save"); snake_case words keep their underscores."""
    return re.sub(r"[*`]|(?<!\w)_+|_+(?!\w)", "", text)


def spoken(sc: dict) -> str:
    return plain(sc.get("spoken") or sc["narration"])


def marker(model: str) -> str:
    # v3 and v4 ignore SSML breaks and take audio tags instead (ElevenLabs TTS best practices, checked 2026-11-30).
    return " [long pause] " if re.match(r"eleven_v[34]", model) else f' <break time="{PAUSE}s" /> '


def script(scenes: list[dict], model: str) -> str:
    return marker(model).join(spoken(sc) for sc in scenes)


def checked(run: Run, cmd: list[str], what: str) -> str:
    code, text = run(cmd)
    if code != 0:
        tail = "\n".join(text.splitlines()[-10:])
        raise SystemExit(f"{what} failed (exit {code}):\n{tail}")
    return text


def length(run: Run, path: Path) -> float:
    """The audio's length in seconds; stops with "cannot read audio" when ffprobe fails or prints no number."""
    code, out = run([tool("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    try:
        if code == 0:
            return float(out.strip())
    except ValueError:
        pass
    raise SystemExit(f"cannot read audio from {path}: ffprobe exit {code}, {out.strip()[-200:]!r}")


def transcribe(run: Run, audio: Path, tx: Path, lang: str = "en") -> list[dict]:
    tx.mkdir(parents=True, exist_ok=True)
    # The CLI's default model, small.en, is English only; any other language needs a multilingual whisper model and -l.
    flags = [] if lang == "en" else ["-e", "whisper", "-m", WHISPER_MULTI, "-l", lang]
    # transcribe overwrites transcript.json in -d on every run; callers rename or slice it right away.
    checked(run, hyperframes("transcribe", audio, "-d", tx, *flags), f"transcribe {audio.name}")
    return json.loads((tx / "transcript.json").read_text(encoding="utf-8"))


def silences(run: Run, take: Path, total: float) -> list[tuple[float, float]]:
    text = checked(run, [tool("ffmpeg"), "-hide_banner", "-i", str(take), "-af", f"silencedetect=noise=-40dB:d={MIN_GAP}", "-f", "null", "-"], "silencedetect")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", text)]
    return [(max(s, 0.0), ends[i] if i < len(ends) else total) for i, s in enumerate(starts)]


def cuts(gaps: list[tuple[float, float]], words: list[dict], total: float, n: int) -> list[tuple[float, float]]:
    """The n clips of a take: speech between the n-1 longest inner silences, checked against the word times."""
    if not words:
        raise SystemExit("the take's transcript has no words; listen to the take")
    start, end = words[0]["start"], words[-1]["end"]  # the edges by word times: silencedetect misses short lead-ins
    inner = [g for g in gaps if start < g[0] and g[1] < end]
    if len(inner) < n - 1:
        raise SystemExit(f"the take has {len(inner)} pauses for {n} scenes; regenerate it with a pause marker between scenes")
    chosen = sorted(sorted(inner, key=lambda g: g[1] - g[0], reverse=True)[: n - 1])
    bounds = [start] + [x for g in chosen for x in g] + [end]
    clips = [(max(bounds[2 * i] - PAD, 0.0), min(bounds[2 * i + 1] + PAD, total)) for i in range(n)]
    for s, e in chosen:
        if any(w["start"] < s - PAD and w["end"] > e + PAD for w in words):
            raise SystemExit(f"a word runs through the pause at {s:.2f}-{e:.2f}s; the pauses don't line up with the scenes, regenerate the take")
        # The pause is measured silence; whisper (small, nl) smears it into the words around it, so the silence wins:
        # a word ending inside it ends at its start, words starting inside it move to just after it, in order.
        for w in words:
            if w["start"] < s < w["end"]:
                w["end"] = s
        moved = [w for w in words if s <= w["start"] < e]
        if moved:
            last = max(moved[-1]["end"], e + WORD * len(moved))
            for k, w in enumerate(moved):
                w["start"], w["end"] = round(e + k * (last - e) / len(moved), 3), round(e + (k + 1) * (last - e) / len(moved), 3)
            after = words.index(moved[-1]) + 1
            if after < len(words) and words[after]["start"] < last:
                words[after]["start"] = last
    for i, (s, e) in enumerate(clips, 1):
        if not any(s <= w["start"] < e for w in words):
            raise SystemExit(f"clip {i} ({s:.2f}-{e:.2f}s) has no words in the transcript; regenerate the take")
    return clips


def words_file(stem: str) -> str:
    """The word-times file stem for a clip stem: words-NN for scenes, teaser-words-NN for the teaser."""
    return "words" if stem == "scene" else f"{stem}-words"


def eleven(scenes: list[dict], audio: dict, out: Path, work: Path, run: Run, client: Voice, tier: str | None = None, stem: str = "scene") -> None:
    if not audio["voice"] or not audio["model"]:
        raise SystemExit("--tts elevenlabs needs '- voice: <voice id>' and '- model: <model id>' in the plan's ## Audio section")
    # hyperframes transcribe goes by the extension: keep the connector file's, else the SDK's mp3 (never ".audio").
    take = work / (("take" if stem == "scene" else f"{stem}-take") + (client.path.suffix.lower() if isinstance(client, ConnectorTake) else ".mp3"))
    key = {"text": script(scenes, audio["model"]), "voice": audio["voice"], "model": audio["model"]}
    if fresh(client, take, key):  # a re-run with the same text, voice and model reuses the paid take
        client.take(key["text"], key["voice"], key["model"], take)
        remember(take, key)
        how = "the ElevenLabs connector" if isinstance(client, ConnectorTake) else "the ElevenLabs API"
        add_source(work, f"- Narration: ElevenLabs {audio['model']}, voice {audio['voice']}, made with {how} ({elevenlabs_plan(tier)}), "
                         f"{date.today().isoformat()}. The script was sent to ElevenLabs.")
    total = length(run, take)
    words = transcribe(run, take, work / "tx", audio["languages"][0])
    for sc, (s, e) in zip(scenes, cuts(silences(run, take, total), words, total, len(scenes))):
        n = sc["n"]
        checked(run, [tool("ffmpeg"), "-y", "-v", "error", "-i", str(take), "-ss", f"{s:.3f}", "-to", f"{e:.3f}", str(out / f"{stem}-{n:02d}.wav")], f"cut {stem} {n}")
        mine = [{**w, "start": round(w["start"] - s, 3), "end": round(w["end"] - s, 3)} for w in words if s <= w["start"] < e]
        (work / "tx" / f"{words_file(stem)}-{n:02d}.json").write_text(json.dumps(mine, indent=1), encoding="utf-8")


def kokoro_voice(text: str, audio: dict) -> str:
    """The ## Audio voice, else the ## Style "- Voice:" id (the template's Kokoro voice), else KOKORO_VOICE."""
    style = re.search(r"^[-*]\s*Voice:\s*`?([\w-]+)", section(text, "Style"), re.M)  # a "[...]" placeholder has no id
    return audio["voice"] or (style and style[1]) or KOKORO_VOICE


def kokoro(scenes: list[dict], audio: dict, out: Path, work: Path, run: Run, voice: str = KOKORO_VOICE, stem: str = "scene") -> None:
    for sc in scenes:
        clip = out / f"{stem}-{sc['n']:02d}.wav"
        checked(run, hyperframes("tts", spoken(sc), "--voice", voice, "--output", clip), f"tts scene {sc['n']}")
        words = transcribe(run, clip, work / "tx")
        (work / "tx" / f"{words_file(stem)}-{sc['n']:02d}.json").write_text(json.dumps(words, indent=1), encoding="utf-8")


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", type=Path)
    p.add_argument("--out", type=Path, help="the composition's assets/voice folder")
    p.add_argument("--work", type=Path, help="the work folder (take, transcripts, narration.json)")
    p.add_argument("--take", type=Path, help="elevenlabs: a take generated with the ElevenLabs connector from --script's text")
    p.add_argument("--script", action="store_true", help="elevenlabs: print the take's text with pause markers and stop")
    p.add_argument("--teaser", action="store_true", help="voice the plan's ## Teaser lines (promo, update) instead of its scenes")
    p.add_argument("--elevenlabs-plan", help="elevenlabs: the ElevenLabs subscription tier, for work/sources.md")
    args = p.parse_args(argv)
    if not args.script and not (args.out and args.work):
        p.error("--out and --work are required unless --script")
    return args


def main(argv: list[str] | None = None, run: Run = run_cli, client: Voice | None = None, env=None) -> None:
    args = parse(sys.argv[1:] if argv is None else argv)
    text = args.plan.read_text(encoding="utf-8")
    plan = parse_plan(text)
    if plan["errors"]:
        raise SystemExit("the plan doesn't parse; run plan_gates.py first:\n" + "\n".join(plan["errors"]))
    audio, scenes = plan["audio"], [sc for sc in plan["scenes"] if filled(spoken(sc))]
    if args.teaser:
        if not has_teaser(plan):
            raise SystemExit("--teaser needs a promo or update plan with '## Teaser' lines ('- <scene> - Ns: <line>')")
        scenes = [{"n": k, "narration": m[3], "secs": float(m[2])} for k, m in enumerate(teaser_lines(plan["teaser"]), 1) if m and filled(m[3])]
    if args.script:
        if audio["tts"] != "elevenlabs":
            raise SystemExit(f"--script prints the take text for --tts elevenlabs; this plan uses {audio['tts']}, which narrate.py voices scene by scene")
        print(script(scenes, audio["model"]))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    stem = "teaser" if args.teaser else "scene"
    if audio["tts"] == "elevenlabs":
        eleven(scenes, audio, args.out, args.work, run, client or voice_for(args.take, os.environ if env is None else env), args.elevenlabs_plan, stem)
    else:
        kokoro(scenes, audio, args.out, args.work, run, kokoro_voice(text, audio), stem)
    if args.teaser:  # teaser lines have no heading to lengthen: report each clip against its line's length
        report = [{"line": sc["n"], "clip": f"teaser-{sc['n']:02d}.wav", "length": round(length(run, args.out / f"teaser-{sc['n']:02d}.wav"), 2),
                   "secs": sc["secs"], "caption": plain(sc["narration"])} for sc in scenes]
        (args.work / "narration-teaser.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        for r in report:
            over = r["length"] + HOLD > r["secs"]
            print(f"teaser line {r['line']}: clip {r['length']:.2f}s, line {r['secs']:g}s" + (" -> too long: shorten the line or raise its length" if over else ""))
        return
    lines, report = text.splitlines(keepends=True), []
    for sc in scenes:
        clip = args.out / f"scene-{sc['n']:02d}.wav"
        took = length(run, clip)
        secs = sc["secs"]
        if took + HOLD > secs:
            secs = math.ceil((took + HOLD) * 10 - 1e-6) / 10
            # The heading is "### Scene N - name - Ns" (P-parse); only the seconds change.
            lines[sc["line"] - 1] = re.sub(r"\d+(?:\.\d+)?(?=[ \t]*s\s*$)", f"{secs:g}", lines[sc["line"] - 1])
        report.append({"scene": sc["n"], "clip": clip.name, "length": round(took, 2), "secs": secs, "caption": plain(sc["narration"]), "spoken": spoken(sc)})
        print(f"scene {sc['n']}: clip {took:.2f}s, scene {sc['secs']:g}s" + (f" -> {secs:g}s (lengthened in the plan)" if secs != sc["secs"] else ""))
    args.plan.write_text("".join(lines), encoding="utf-8")
    (args.work / "narration.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    if any(r["secs"] != sc["secs"] for r, sc in zip(report, scenes)):
        # A longer scene can break a time limit: re-run the plan gates and stop on what the lengthening broke.
        # the composition folder next to the plan, as plan_gates.main uses, so both runs see the per-video props
        failing = lambda t: {n: msg for n, ok, msg in check_plan(parse_plan(t), args.plan.parent / "composition") if not ok}
        before = failing(text)
        broke = [f"{n}: {msg}" for n, msg in failing("".join(lines)).items() if n not in before]
        if broke:
            raise SystemExit("lengthening the scenes broke plan gates; trim words (never steps) and narrate again:\n" + "\n".join(broke))
        print("plan gates re-run after lengthening: nothing new fails")


if __name__ == "__main__":
    main()
