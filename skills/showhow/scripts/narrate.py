#!/usr/bin/env python3
"""Turn a plan's scenes into one narration clip per voiced scene, for the plan's tts engine.

  uv run --project <skill-dir>/scripts <skill-dir>/scripts/narrate.py showhow-plan.md \
      --out <output-dir>/composition/assets/voice --work <output-dir>/work [--take <file>] [--script]

With the ElevenLabs SDK: uv run --project <skill-dir>/scripts --group elevenlabs ... (key from ELEVENLABS_API_KEY).

Each voiced scene (a "Narration:" line) is voiced from its "Spoken:" line when it has one, else from the narration;
captions keep the narration as written ("6.7" shown, "six point seven" spoken).

kokoro      one `hyperframes tts` call per scene, then `hyperframes transcribe` per clip.
elevenlabs  one take for the whole narration with a pause marker between scenes, transcribed once, split at the
            pauses (the longest silences ffmpeg's silencedetect finds, confirmed by the transcript: no word may
            straddle a cut and every clip has words). The take comes from the SDK when ELEVENLABS_API_KEY is set, or
            from --take <file> when the agent generated it with its ElevenLabs connector (print the text to send with
            --script). With neither, the run stops; it never falls back to Kokoro.

The plan's language is its "- languages:" line (one code per language plan, showhow-plan.<lang>.md): a language other than en
transcribes with a multilingual whisper model and -l <code>, never the CLI's English-only default.

Writes <out>/scene-NN.wav, <work>/tx/words-NN.json (word times per clip, for captions and the mispronunciation
check) and <work>/narration.json ([{scene, clip, length, secs, caption, spoken}]). A scene whose clip plus HOLD is
longer than the scene is lengthened in the plan's heading, never shortened.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Callable, Protocol

from plan_gates import filled, parse_plan, section
from render import HYPERFRAMES, run_cli

KEY = "ELEVENLABS_API_KEY"
KOKORO_VOICE = "af_heart"
HOLD = 0.8  # 0.3s before the voice starts plus 0.5s after it ends (references/step-3-compose.md)
PAUSE = 1.5  # seconds between scenes in a take; a cut needs a silence well over a breath
MIN_GAP = 0.5  # silencedetect's shortest silence
WHISPER_MULTI = "small"  # multilingual whisper model (hyperframes transcribe --help, 0.9.85)
PAD = 0.05  # kept on each side of a clip so a cut never clips a consonant

Run = Callable[[list[str]], tuple[int, str]]


class Voice(Protocol):
    def take(self, text: str, voice: str, model: str, dest: Path) -> None: ...
    # music and sfx are used by elevenlabs_audio.py through this same client.
    def music(self, prompt: str, model: str, length_ms: int, instrumental: bool, dest: Path) -> None: ...
    def sfx(self, prompt: str, seconds: float | None, dest: Path) -> None: ...


SFX_MODEL = "eleven_text_to_sound_v3"


class SdkVoice:
    """ElevenLabs through the official SDK; the key comes from the environment and is never printed."""

    def __init__(self, key: str):
        self.key = key

    def take(self, text: str, voice: str, model: str, dest: Path) -> None:
        try:
            from elevenlabs.client import ElevenLabs
        except ImportError:
            raise SystemExit("the ElevenLabs SDK is not installed; run narrate.py with `uv run --group elevenlabs`")
        audio = ElevenLabs(api_key=self.key).text_to_speech.convert(voice_id=voice, text=text, model_id=model, output_format="mp3_44100_128")
        dest.write_bytes(b"".join(audio))

    def music(self, prompt: str, model: str, length_ms: int, instrumental: bool, dest: Path) -> None:
        dest.write_bytes(b"".join(self._client().music.compose(prompt=prompt, music_length_ms=length_ms, model_id=model, force_instrumental=instrumental)))

    def sfx(self, prompt: str, seconds: float | None, dest: Path) -> None:
        dest.write_bytes(b"".join(self._client().text_to_sound_effects.convert(text=prompt, duration_seconds=seconds, model_id=SFX_MODEL)))

    def _client(self):
        try:
            from elevenlabs.client import ElevenLabs
        except ImportError:
            raise SystemExit("the ElevenLabs SDK is not installed; run with `uv run --group elevenlabs`")
        return ElevenLabs(api_key=self.key)


class ConnectorTake:
    """Files the agent generated with its ElevenLabs connector: a narration take (--take), a music bed (--music-file)
    and sound effects named by elevenlabs_audio.py --prompts (--sfx-dir)."""

    def __init__(self, path: Path | None, music: Path | None = None, sfx_dir: Path | None = None):
        for p, ok in ((path, path and path.is_file()), (music, music and music.is_file()), (sfx_dir, sfx_dir and sfx_dir.is_dir())):
            if p and not ok:
                raise SystemExit(f"no connector file at {p}")
        self.path, self.music_path, self.sfx_dir = path, music, sfx_dir

    def take(self, text: str, voice: str, model: str, dest: Path) -> None:
        shutil.copyfile(self.path, dest)

    def music(self, prompt: str, model: str, length_ms: int, instrumental: bool, dest: Path) -> None:
        shutil.copyfile(self.music_path, dest)

    def sfx(self, prompt: str, seconds: float | None, dest: Path) -> None:
        src = (self.sfx_dir or Path()) / dest.name
        if not src.is_file():
            raise SystemExit(f"no connector file {src.name} in {self.sfx_dir}; list what to generate with elevenlabs_audio.py --prompts")
        shutil.copyfile(src, dest)


def voice_for(take: Path | None, env, music: Path | None = None, sfx_dir: Path | None = None) -> Voice:
    if take or music or sfx_dir:
        return ConnectorTake(take, music, sfx_dir)
    if env.get(KEY):
        return SdkVoice(env[KEY])
    raise SystemExit(f"--tts elevenlabs needs ElevenLabs: set {KEY} in the environment (never paste it in chat), or generate "
                     "the take with your session's ElevenLabs connector from `narrate.py <plan> --script` and pass it as --take <file>. "
                     "Not falling back to Kokoro.")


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
    return float(checked(run, [shutil.which("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], f"ffprobe {path}"))


def transcribe(run: Run, audio: Path, tx: Path, lang: str = "en") -> list[dict]:
    tx.mkdir(parents=True, exist_ok=True)
    # The CLI's default model, small.en, is English only; any other language needs a multilingual whisper model and -l.
    flags = [] if lang == "en" else ["-e", "whisper", "-m", WHISPER_MULTI, "-l", lang]
    # transcribe overwrites transcript.json in -d on every run; callers rename or slice it right away.
    checked(run, [shutil.which("npx") or "npx", HYPERFRAMES, "transcribe", str(audio), "-d", str(tx), *flags], f"transcribe {audio.name}")
    return json.loads((tx / "transcript.json").read_text(encoding="utf-8"))


def silences(run: Run, take: Path, total: float) -> list[tuple[float, float]]:
    text = checked(run, [shutil.which("ffmpeg") or "ffmpeg", "-hide_banner", "-i", str(take), "-af", f"silencedetect=noise=-40dB:d={MIN_GAP}", "-f", "null", "-"], "silencedetect")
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
        if any(w["start"] < e - PAD and w["end"] > s + PAD for w in words):
            raise SystemExit(f"a word runs through the pause at {s:.2f}-{e:.2f}s; the pauses don't line up with the scenes, regenerate the take")
    for i, (s, e) in enumerate(clips, 1):
        if not any(s <= w["start"] < e for w in words):
            raise SystemExit(f"clip {i} ({s:.2f}-{e:.2f}s) has no words in the transcript; regenerate the take")
    return clips


def eleven(scenes: list[dict], audio: dict, out: Path, work: Path, run: Run, client: Voice) -> None:
    if not audio["voice"] or not audio["model"]:
        raise SystemExit("--tts elevenlabs needs '- voice: <voice id>' and '- model: <model id>' in the plan's ## Audio section")
    take = work / "take.audio"
    client.take(script(scenes, audio["model"]), audio["voice"], audio["model"], take)
    total = length(run, take)
    words = transcribe(run, take, work / "tx", audio["languages"][0])
    for sc, (s, e) in zip(scenes, cuts(silences(run, take, total), words, total, len(scenes))):
        n = sc["n"]
        checked(run, [shutil.which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-i", str(take), "-ss", f"{s:.3f}", "-to", f"{e:.3f}", str(out / f"scene-{n:02d}.wav")], f"cut scene {n}")
        mine = [{**w, "start": round(w["start"] - s, 3), "end": round(w["end"] - s, 3)} for w in words if s <= w["start"] < e]
        (work / "tx" / f"words-{n:02d}.json").write_text(json.dumps(mine, indent=1), encoding="utf-8")


def kokoro_voice(text: str, audio: dict) -> str:
    """The ## Audio voice, else the ## Style "- Voice:" id (the template's Kokoro voice), else KOKORO_VOICE."""
    style = re.search(r"^[-*]\s*Voice:\s*`?([\w-]+)", section(text, "Style"), re.M)  # a "[...]" placeholder has no id
    return audio["voice"] or (style and style[1]) or KOKORO_VOICE


def kokoro(scenes: list[dict], audio: dict, out: Path, work: Path, run: Run, voice: str = KOKORO_VOICE) -> None:
    for sc in scenes:
        clip = out / f"scene-{sc['n']:02d}.wav"
        checked(run, [shutil.which("npx") or "npx", HYPERFRAMES, "tts", spoken(sc), "--voice", voice, "--output", str(clip)], f"tts scene {sc['n']}")
        words = transcribe(run, clip, work / "tx")
        (work / "tx" / f"words-{sc['n']:02d}.json").write_text(json.dumps(words, indent=1), encoding="utf-8")


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", type=Path)
    p.add_argument("--out", type=Path, help="the composition's assets/voice folder")
    p.add_argument("--work", type=Path, help="the work folder (take, transcripts, narration.json)")
    p.add_argument("--take", type=Path, help="elevenlabs: a take generated with the ElevenLabs connector from --script's text")
    p.add_argument("--script", action="store_true", help="elevenlabs: print the take's text with pause markers and stop")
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
    if args.script:
        if audio["tts"] != "elevenlabs":
            raise SystemExit(f"--script prints the take text for --tts elevenlabs; this plan uses {audio['tts']}, which narrate.py voices scene by scene")
        print(script(scenes, audio["model"]))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    if audio["tts"] == "elevenlabs":
        eleven(scenes, audio, args.out, args.work, run, client or voice_for(args.take, os.environ if env is None else env))
    else:
        kokoro(scenes, audio, args.out, args.work, run, kokoro_voice(text, audio))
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


if __name__ == "__main__":
    main()
