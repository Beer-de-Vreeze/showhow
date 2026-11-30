"""Self-check for the Suno hand-off (suno_music.py). Needs ffmpeg; the cue analysis it runs pulls the `music` group through uv. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_suno_music.py

Audio cases use tones generated with ffmpeg: a 220 Hz pad, plus 1 kHz clicks every 0.5s (120 BPM) from `intro` seconds on.
"""

import json
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from plan_gates import check_audio, parse_plan
from suno_music import run


def ffmpeg(*args: str) -> str:
    p = subprocess.run(["ffmpeg", "-nostats", "-y", "-hide_banner", *args], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stderr


def tone(path: Path, secs: float, intro: float = 0.0, art: bool = False) -> None:
    expr = f"0.2*sin(2*PI*220*t)+0.8*gt(t,{intro})*lt(mod(t,0.5),0.02)*sin(2*PI*1000*t)"
    src = ["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=44100:d={secs}"]
    if not art:
        ffmpeg(*src, "-c:a", "libmp3lame", str(path))
        return
    cover = path.with_suffix(".png")  # a cover-art stream rides inside the mp3, as Suno's downloads carry
    ffmpeg("-f", "lavfi", "-i", "color=c=red:s=64x64", "-frames:v", "1", str(cover))
    ffmpeg(*src, "-i", str(cover), "-map", "0:a", "-map", "1:v", "-c:a", "libmp3lame", "-c:v", "png",
           "-disposition:v", "attached_pic", str(path))


def lufs(path: Path, volume: float = 1.0) -> float:
    log = ffmpeg("-i", str(path), "-af", f"volume={volume},ebur128", "-f", "null", "-")
    return float(re.findall(r"I:\s+(-?\d+\.\d+) LUFS", log)[-1])


def level_after(path: Path, start: float, secs: float) -> float:
    log = ffmpeg("-ss", str(start), "-t", str(secs), "-i", str(path), "-af", "volumedetect", "-f", "null", "-")
    return float(re.search(r"mean_volume: (-?\d+\.\d+) dB", log).group(1))


def streams(path: Path) -> list[str]:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return p.stdout.split()


def duration(path: Path) -> float:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(p.stdout)


def project(root: Path, secs: int, music: str = "suno") -> Path:
    """An output dir holding a plan of two scenes totalling `secs` seconds."""
    out = root / "out"
    (out / "work" / "music").mkdir(parents=True)
    (out / "showhow-plan.md").write_text(
        f"# Showhow Plan: Copilot Insights\n\n## Mode\nhowto - task\n\n## Source\ncodebase\n\n"
        f"## Style\n- Preset: release\n- Direction: warm, upbeat product-update energy\n\n## Audio\n- music: {music}\n\n"
        f"## Storyboard\n\n### Scene 1 - Hook - 6s\nCounter: none\nAction: none\nResult: x\n\n"
        f"### Scene 2 - Steps - {secs - 6}s\nCounter: none\nAction: none\nResult: x\n\n## Chapters\n00:00 x\n",
        encoding="utf-8",
    )
    return out


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)

        # No file yet: the copy-ready block, and the run waits (source: spec, length + 2).
        out = project(root / "a", 56)
        code, text = run(out)
        assert code == 2, (code, text)
        assert "instrumental" in text.lower() and "58" in text and "BPM" in text and "Exclude" in text and "Copilot Insights" in text, text
        assert "warm, upbeat product-update energy" in text, text
        assert not (out / "composition" / "assets" / "music" / "suno-bed.mp3").exists()

        # The plan's "- track:" must stay inside work/music: a path outside it fails clearly, before any audio is read.
        out = project(root / "outside", 56)
        tone(out / "secret.mp3", 60)
        plan = out / "showhow-plan.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("- music: suno", "- music: suno\n- track: work/music/../../secret.mp3"), encoding="utf-8")
        code, text = run(out)
        assert code == 1 and "work/music" in text, (code, text)

        # A 40s take for a 56s video: one request for a longer take, nothing rendered, no loop (source: spec).
        out = project(root / "b", 56)
        tone(out / "work" / "music" / "take.mp3", 40)
        code, text = run(out)
        assert code == 3 and text.count("longer take") == 1 and "loop" in text, (code, text)
        assert not (out / "composition" / "assets" / "music" / "suno-bed.mp3").exists()

        # A 72s take: trimmed to the video length plus a tail, faded out, beat grid written (source: Copilot Insights run).
        out = project(root / "c", 56)
        tone(out / "work" / "music" / "take.mp3", 72)
        (out / "credits.txt").write_text("Music: bundled\nImage: x\n", encoding="utf-8")
        code, text = run(out, suno_plan="Pro")
        bed = out / "composition" / "assets" / "music" / "suno-bed.mp3"
        assert code == 0 and bed.exists(), (code, text)
        assert 56.9 <= duration(bed) <= 57.3, duration(bed)
        assert level_after(bed, 56.4, 0.5) < level_after(bed, 30, 0.5) - 15, "no fade-out at the end"
        cues = json.loads((out / "composition" / "assets" / "music" / "cues" / "suno-bed.music-cues.json").read_text(encoding="utf-8"))
        assert len(cues["beats"]) > 20 and 110 < cues["tempo"] < 130, cues["tempo"]
        # The plan now names the track, so P-audio no longer waits for it.
        plan = parse_plan((out / "showhow-plan.md").read_text(encoding="utf-8"))
        assert plan["audio"]["track"] == "work/music/take.mp3", plan["audio"]
        assert check_audio(plan["audio"])[1], check_audio(plan["audio"])

        # credits and sources: a Suno line in work/sources.md, no music line in credits.txt (source: spec).
        sources = (out / "work" / "sources.md").read_text(encoding="utf-8")
        assert "Suno" in sources and "take.mp3" in sources and date.today().isoformat() in sources and "Pro" in sources, sources
        assert (out / "credits.txt").read_text(encoding="utf-8") == "Image: x\n"
        run(out)
        assert (out / "work" / "sources.md").read_text(encoding="utf-8").count("take.mp3") == 1, "sources line repeated"

        # A Suno mp3 with cover art and a beatless 6s intro: art dropped, the bed starts where the beat grid begins.
        out = project(root / "d", 20)
        tone(out / "work" / "music" / "take.mp3", 46, intro=6, art=True)
        assert "video" in streams(out / "work" / "music" / "take.mp3")
        code, text = run(out)
        bed = out / "composition" / "assets" / "music" / "suno-bed.mp3"
        assert code == 0 and streams(bed) == ["audio"], (code, text, streams(bed))
        info = json.loads((out / "work" / "music" / "music.json").read_text(encoding="utf-8"))
        assert 5.0 <= info["start_offset"] <= 7.0, info
        cues = json.loads((out / "composition" / "assets" / "music" / "cues" / "suno-bed.music-cues.json").read_text(encoding="utf-8"))
        assert cues["beats"][0]["time"] < 1.0, cues["beats"][:3]

        # A 72s take whose beat grid starts at 20s for a 56s video (the English promo run, 2026-11-30): starting at the first
        # strong beat leaves 52s, so the bed starts at the latest point that still fits video + tail, 72 - 57 = 15s, keeping
        # some intro; the output says why. No request for a longer take.
        late = project(root / "f", 56)
        tone(late / "work" / "music" / "take.mp3", 72, intro=20)
        code, text = run(late)
        info = json.loads((late / "work" / "music" / "music.json").read_text(encoding="utf-8"))
        assert code == 0 and 14.9 <= info["start_offset"] <= 15.1, (code, text, info)
        assert "intro" in text and "longer take" not in text, text
        assert 56.9 <= duration(late / "composition" / "assets" / "music" / "suno-bed.mp3") <= 57.3

        # --start overrides the choice (a human picked 15.4s); a start that leaves less than the video asks for a longer take.
        code, text = run(late, start=10.0)
        info = json.loads((late / "work" / "music" / "music.json").read_text(encoding="utf-8"))
        assert code == 0 and info["start_offset"] == 10.0 and "--start" in text, (code, text, info)
        code, text = run(late, start=30.0)
        assert code == 3 and "30" in text and "longer take" in text, (code, text)

        # Ducking: the bed sits at least 20 dB under the measured voice (source: audio.md rule).
        voice = root / "d" / "out" / "composition" / "assets" / "voice"
        voice.mkdir(parents=True)
        ffmpeg("-f", "lavfi", "-i", "sine=f=300:d=5", "-af", "volume=0.1", str(voice / "scene-01.wav"))
        code, text = run(out)
        duck = json.loads((out / "work" / "music" / "music.json").read_text(encoding="utf-8"))["duck_volume"]
        assert code == 0 and 0 < duck < 0.5, (duck, text)
        assert lufs(bed, duck) <= lufs(voice / "scene-01.wav") - 20, (lufs(bed, duck), lufs(voice / "scene-01.wav"))

        # An ElevenLabs bed (elevenlabs_audio.py --music) takes the same trim and fade path; the Suno sources line is not written for it.
        out = project(root / "e", 56, music="elevenlabs")
        assert run(out)[0] == 2, "no bed yet"
        tone(out / "work" / "music" / "elevenlabs-bed.mp3", 58)
        code, text = run(out)
        bed = out / "composition" / "assets" / "music" / "elevenlabs-bed.mp3"
        assert code == 0 and bed.exists() and 56.9 <= duration(bed) <= 57.3, (code, text)
        assert not (out / "work" / "sources.md").exists()
    print("ok")


if __name__ == "__main__":
    main()
