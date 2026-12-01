"""Self-check for ElevenLabs music and sound effects. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_elevenlabs_audio.py

No test calls ElevenLabs or spends credits; the client is a fake behind the same seam narrate.py uses.
"""

import contextlib
import io
import re
import tempfile
from pathlib import Path

import elevenlabs_audio as ea


class FakeClient:
    """Stands in for ElevenLabs: records every music and sfx call and writes a stub file."""

    def __init__(self):
        self.music_calls, self.sfx_calls = [], []

    def music(self, prompt, model, length_ms, instrumental, dest):
        self.music_calls.append({"prompt": prompt, "model": model, "length_ms": length_ms, "instrumental": instrumental})
        dest.write_bytes(b"mp3")

    def sfx(self, prompt, seconds, dest):
        self.sfx_calls.append({"prompt": prompt, "seconds": seconds})
        dest.write_bytes(b"mp3")


def plan(audio: list[str], scenes: list[tuple[float, str]]) -> str:
    body = "".join(f"### Scene {i} - s{i} - {secs:g}s\nNarration: Line {i}.\nVisual: card\nAudio: {a}\n\n" for i, (secs, a) in enumerate(scenes, 1))
    return "## Mode\nexplainer\n\n## Source\ncodebase\n\n## Audio\n" + "".join(f"- {l}\n" for l in audio) + f"\n## Storyboard\n\n{body}"


def setup(root: Path, name: str, text: str) -> tuple[Path, Path]:
    d = root / name
    d.mkdir()
    (d / "showhow-plan.md").write_text(text, encoding="utf-8")
    return d / "showhow-plan.md", d


def run(plan_path: Path, out: Path, client, *extra: str) -> None:
    with contextlib.redirect_stdout(io.StringIO()):
        ea.main([str(plan_path), "--work", str(out / "work"), "--sfx-out", str(out / "sfx"), *extra], client=client)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # music: a 56s plan makes one compose call, instrumental, with the plan's music model id and a length of at least 56s.
        p, out = setup(root, "music", plan(["music: elevenlabs", "music-model: music_v2_5", "sent-to: the script is sent to ElevenLabs"],
                                           [(20, "none"), (20, "none"), (16, "none")]))
        fake = FakeClient()
        run(p, out, fake, "--music")
        assert len(fake.music_calls) == 1, fake.music_calls
        call = fake.music_calls[0]
        assert call["instrumental"] is True and call["model"] == "music_v2_5" and call["length_ms"] >= 56000, call
        assert (out / "work" / "music" / "elevenlabs-bed.mp3").is_file()
        # music_cache: a re-run with the same prompt and length reuses the bed (0 calls); a new direction composes again.
        run(p, out, fake, "--music")
        assert len(fake.music_calls) == 1, fake.music_calls
        p.write_text(p.read_text(encoding="utf-8").replace("## Audio", "## Style\n- Direction: calm piano\n\n## Audio"), encoding="utf-8")
        run(p, out, fake, "--music")
        assert len(fake.music_calls) == 2 and "calm piano" in fake.music_calls[1]["prompt"], fake.music_calls

        # sfx: scenes naming click, click, whoosh make 2 generations; a re-run makes 0.
        p, out = setup(root, "sfx", plan(["sfx: elevenlabs"], [(5, "click"), (5, "click"), (5, "whoosh")]))
        fake = FakeClient()
        run(p, out, fake, "--sfx")
        assert sorted(c["prompt"] for c in fake.sfx_calls) == ["click", "whoosh"], fake.sfx_calls
        assert len(list((out / "sfx").glob("*.mp3"))) == 2
        run(p, out, fake, "--sfx")
        assert len(fake.sfx_calls) == 2, fake.sfx_calls

        # sfx_clamp: a prompt asking for 45s is generated at 30s; one asking for 0.2s at 0.5s (API range 0.5-30s:
        # the API answered 400 invalid_generation_settings for 0.4s on 2026-11-30).
        p, out = setup(root, "clamp", plan(["sfx: elevenlabs"], [(5, "long rumble, 45s"), (5, "tick, 0.2s")]))
        fake = FakeClient()
        run(p, out, fake, "--sfx")
        assert {c["prompt"]: c["seconds"] for c in fake.sfx_calls} == {"long rumble": 30.0, "tick": 0.5}, fake.sfx_calls

        # credits: paid ElevenLabs music writes no credit line and one sources line with the model and the date.
        p, out = setup(root, "credits", plan(["music: elevenlabs", "music-model: music_v2_5", "sent-to: the script is sent to ElevenLabs"], [(30, "none")]))
        (out / "credits.txt").write_text('Music: "Old" by Someone\nImages: Kenney\n', encoding="utf-8")
        run(p, out, FakeClient(), "--music", "--elevenlabs-plan", "Creator")
        assert "Music:" not in (out / "credits.txt").read_text(encoding="utf-8")
        lines = (out / "work" / "sources.md").read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1 and "music_v2_5" in lines[0] and "Creator" in lines[0] and re.search(r"\d{4}-\d{2}-\d{2}", lines[0]), lines

        # connector: files the agent downloaded stand in for the API; --prompts lists what to generate; no API key is needed.
        p, out = setup(root, "conn", plan(["music: elevenlabs", "music-model: music_v2_5", "sfx: elevenlabs"], [(30, "click")]))
        mfile = out / "dl-music.mp3"
        mfile.write_bytes(b"mp3")
        sdir = out / "dl"
        sdir.mkdir()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ea.main([str(p), "--work", str(out / "work"), "--sfx-out", str(out / "sfx"), "--prompts"])
        names = re.findall(r"^(\S+\.mp3)\b", buf.getvalue(), re.M)
        assert len(names) == 1, buf.getvalue()
        (sdir / names[0]).write_bytes(b"mp3")
        with contextlib.redirect_stdout(io.StringIO()):
            ea.main([str(p), "--work", str(out / "work"), "--sfx-out", str(out / "sfx"), "--music", "--sfx",
                     "--music-file", str(mfile), "--sfx-dir", str(sdir)], env={})
        assert (out / "work" / "music" / "elevenlabs-bed.mp3").read_bytes() == b"mp3"
        assert (out / "sfx" / names[0]).is_file()

        # music without a model id stops naming it, before any call.
        p, out = setup(root, "nomodel", plan(["music: elevenlabs"], [(30, "none")]))
        fake = FakeClient()
        try:
            run(p, out, fake, "--music")
        except SystemExit as e:
            assert "music-model" in str(e), e
        else:
            raise AssertionError("expected a stop")
        assert fake.music_calls == []

    print("ok")


if __name__ == "__main__":
    main()
