"""Self-check for the narration module. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_narrate.py

Needs ffmpeg and ffprobe on PATH: the one-take split runs real silence detection on a generated take.
No test calls ElevenLabs or spends credits; the client is a fake and transcription is faked.
"""

import contextlib
import io
import json
import math
import re
import struct
import tempfile
import wave
from datetime import date
from pathlib import Path

import narrate

RATE = 16000
GAP = 1.5  # the pause between scenes in the fake take, as a break marker gives
LEAD, TAIL = 0.2, 0.4


class FakeVoice:
    """Stands in for ElevenLabs: records each text and writes a take of tones, one per scene, with GAP silence between."""

    def __init__(self, lengths: list[float]):
        self.lengths, self.texts, self.words = lengths, [], []

    def take(self, text: str, voice: str, model: str, dest: Path) -> None:
        self.texts.append(text)
        frames, t = [], 0.0

        def add(secs: float, tone: bool) -> None:
            frames.extend(int(8000 * math.sin(2 * math.pi * 440 * i / RATE)) if tone else 0 for i in range(round(secs * RATE)))

        add(LEAD, False)
        t = LEAD
        for k, length in enumerate(self.lengths):
            # Two words per scene; a fake transcript of the take reports them.
            self.words += [{"text": f"w{k}a", "start": round(t, 3), "end": round(t + length / 2 - 0.05, 3)},
                           {"text": f"w{k}b", "start": round(t + length / 2, 3), "end": round(t + length, 3)}]
            add(length, True)
            t += length
            if k < len(self.lengths) - 1:
                add(GAP, False)
                t += GAP
        add(TAIL, False)
        with wave.open(str(dest), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(struct.pack(f"<{len(frames)}h", *frames))


class TakeRunner:
    """Runs ffmpeg and ffprobe for real and fakes `hyperframes transcribe` from the fake voice's word times."""

    def __init__(self, voice: FakeVoice):
        self.voice, self.calls = voice, []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        if "transcribe" in cmd:
            if Path(cmd[cmd.index("transcribe") + 1]).suffix.lower() not in (".mp3", ".wav", ".m4a", ".ogg", ".flac"):
                return 1, "Unsupported file type"  # as hyperframes transcribe answers take.audio (Dutch howto run, 2026-11-30)
            out = Path(cmd[cmd.index("-d") + 1])
            out.mkdir(parents=True, exist_ok=True)
            (out / "transcript.json").write_text(json.dumps(self.voice.words), encoding="utf-8")
            return 0, ""
        return narrate.run_cli(cmd)


class FakeKokoro:
    """Stands in for the HyperFrames CLI and ffprobe: tts writes the clip, ffprobe answers its length (default 2s)."""

    def __init__(self, lengths: dict[str, float]):
        self.lengths, self.calls = lengths, []

    def __call__(self, cmd: list[str]) -> tuple[int, str]:
        self.calls.append(cmd)
        if "tts" in cmd:
            Path(cmd[cmd.index("--output") + 1]).write_bytes(b"wav")
        elif "transcribe" in cmd:
            (Path(cmd[cmd.index("-d") + 1]) / "transcript.json").write_text("[]", encoding="utf-8")
        elif "ffprobe" in Path(cmd[0]).name:
            return 0, f"{self.lengths.get(Path(cmd[-1]).name, 2.0)}\n"
        return 0, ""


def plan_text(scenes: list[tuple[float, str, str | None]], tts: str = "kokoro", lang: str = "en", style: str = "", audio: str = "") -> str:
    audio = ("- tts: elevenlabs\n- voice: v1\n- model: eleven_multilingual_v2\n- sent-to: the script is sent to ElevenLabs\n" if tts == "elevenlabs" else "- tts: kokoro\n") + audio
    audio += f"- languages: {lang}\n"
    audio = (f"## Style\n{style}\n\n" if style else "") + "## Audio\n" + audio
    body = "".join(f"### Scene {i} - s{i} - {secs:g}s\nNarration: {said}\n" + (f"Spoken: {spoken}\n" if spoken else "") + "Visual: card\n\n"
                   for i, (secs, said, spoken) in enumerate(scenes, 1))
    return f"## Mode\nexplainer\n\n## Source\ncodebase\n\n{audio}\n## Storyboard\n\n{body}"


def duration(path: Path) -> float:
    return float(narrate.run_cli(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])[1])


def setup(root: Path, name: str, text: str) -> tuple[Path, Path, Path]:
    d = root / name
    d.mkdir()
    plan = d / "showhow-plan.md"
    plan.write_text(text, encoding="utf-8")
    return plan, d / "voice", d / "work"


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # one_take_split: one ElevenLabs take with 5 pause gaps comes back as 6 clips in plan order with the fake's lengths.
        lengths = [2.0, 3.1, 1.4, 2.6, 4.0, 1.2]
        plan, out, work = setup(root, "take", plan_text([(9, f"Scene {i} line.", None) for i in range(6)], "elevenlabs"))
        voice = FakeVoice(lengths)
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=TakeRunner(voice), client=voice)
        assert len(voice.texts) == 1, voice.texts
        clips = sorted(out.glob("scene-*.wav"))
        assert [c.name for c in clips] == [f"scene-{i:02d}.wav" for i in range(1, 7)], clips
        got = [duration(c) for c in clips]
        assert all(abs(g - want) < 0.15 for g, want in zip(got, lengths)), got

        # take_sources: the take writes one work/sources.md line naming ElevenLabs, the model, the voice id, the date and the
        # plan tier passed; a re-run with the same text, voice and model reuses the take (0 calls) and adds no line.
        plan, out, work = setup(root, "cache", plan_text([(9, "One.", None), (9, "Two.", None)], "elevenlabs"))
        voice = FakeVoice([2.0, 2.0])
        for _ in range(2):
            with contextlib.redirect_stdout(io.StringIO()):
                narrate.main([str(plan), "--out", str(out), "--work", str(work), "--elevenlabs-plan", "Creator"], run=TakeRunner(voice), client=voice)
        assert len(voice.texts) == 1, voice.texts
        lines = (work / "sources.md").read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1 and all(w in lines[0] for w in ("ElevenLabs", "eleven_multilingual_v2", "v1", "Creator", date.today().isoformat())), lines
        # A changed line is a new take.
        plan.write_text(plan.read_text(encoding="utf-8").replace("Narration: Two.", "Narration: Two, changed."), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=TakeRunner(voice), client=voice)
        assert len(voice.texts) == 2 and "changed" in voice.texts[1], voice.texts

        # smeared: whisper puts the next scene's first words inside the 1.2s pause (2.0-3.2s); the silence wins, the words
        # move to just after it, into clip 2. A word running right through the pause is still an error.
        words = [{"text": "a", "start": 0.5, "end": 1.0}, {"text": "b", "start": 1.2, "end": 1.9},
                 {"text": "klik", "start": 2.1, "end": 2.5}, {"text": "in", "start": 2.6, "end": 3.0},
                 {"text": "d", "start": 3.4, "end": 3.8}, {"text": "e", "start": 3.9, "end": 4.5}]
        clips = narrate.cuts([(2.0, 3.2)], words, 5.0, 2)
        assert [w["text"] for w in words if clips[1][0] <= w["start"] < clips[1][1]] == ["klik", "in", "d", "e"], (clips, words)
        assert all(w["start"] >= 3.2 for w in words[2:]) and all(w["end"] > w["start"] for w in words), words
        assert all(a["end"] <= b["start"] for a, b in zip(words, words[1:])), words
        try:
            narrate.cuts([(2.0, 3.2)], [{"text": "a", "start": 0.5, "end": 1.0}, {"text": "long", "start": 1.5, "end": 3.6}, {"text": "e", "start": 3.9, "end": 4.5}], 5.0, 2)
        except SystemExit as e:
            assert "runs through the pause" in str(e), e
        else:
            raise AssertionError("expected a word spanning the whole pause to stop the split")

        # unreadable: ffprobe failing or printing no number stops with "cannot read audio", never a ValueError.
        for answer in ((1, "No such file"), (0, "N/A\n")):
            try:
                narrate.length(lambda cmd, a=answer: a, root / "nothing.wav")
            except SystemExit as e:
                assert "cannot read audio" in str(e), e
            else:
                raise AssertionError(f"expected a stop for {answer}")

        # kokoro_per_scene: kokoro calls the existing tts command once per voiced scene, in plan order, one clip each.
        plan, out, work = setup(root, "kokoro", plan_text([(4, "First line.", None), (5, "Second line.", None), (3, "Third line.", None)]))
        tools = FakeKokoro({})
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools)
        tts = [c for c in tools.calls if "tts" in c]
        assert [(c[c.index("tts") + 1], Path(c[c.index("--output") + 1]).name) for c in tts] == \
            [("First line.", "scene-01.wav"), ("Second line.", "scene-02.wav"), ("Third line.", "scene-03.wav")], tts
        assert all(c[c.index("--voice") + 1] == "af_heart" for c in tts), tts

        # scene_lengthened: a 7s scene whose clip is 7.4s rises to clip + hold (0.8s) = 8.2s in the plan; a scene with room keeps its length.
        plan, out, work = setup(root, "long", plan_text([(7, "A long line.", None), (5, "Short.", None)]))
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=FakeKokoro({"scene-01.wav": 7.4}))
        heads = re.findall(r"^### Scene .*$", plan.read_text(encoding="utf-8"), re.M)
        assert heads == ["### Scene 1 - s1 - 8.2s", "### Scene 2 - s2 - 5s"], heads

        # regate: lengthening re-runs the plan gates; a scene grown past the 180s explainer limit stops naming P-time,
        # after the clips, the plan and narration.json are written.
        plan, out, work = setup(root, "regate", plan_text([(170, "Long.", None), (9, "Short.", None)]))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=FakeKokoro({"scene-02.wav": 12.0}))
        except SystemExit as e:
            assert "P-time" in str(e) and "P-end" not in str(e), e  # P-end failed before lengthening; only new failures count
        else:
            raise AssertionError("expected the re-run gates to stop on P-time")
        assert (work / "narration.json").is_file() and "12.8s" in plan.read_text(encoding="utf-8")

        # spoken_form: the voice gets the scene's "Spoken:" form, the caption text keeps the figures.
        plan, out, work = setup(root, "spoken", plan_text([(9, "Cleanup frees 6.7 gigabytes.", "Cleanup frees six point seven gigabytes.")], "elevenlabs"))
        voice = FakeVoice([2.5])
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=TakeRunner(voice), client=voice)
        assert "six point seven" in voice.texts[0] and "6.7" not in voice.texts[0], voice.texts
        report = json.loads((work / "narration.json").read_text(encoding="utf-8"))
        assert report[0]["caption"] == "Cleanup frees 6.7 gigabytes.", report

        # language: a Dutch plan transcribes with a multilingual whisper model and language nl (the CLI's small.en is English only);
        # an English plan passes neither flag.
        plan, out, work = setup(root, "nl", plan_text([(9, "Eerste regel.", None)], "elevenlabs", "nl"))
        voice = FakeVoice([2.5])
        runner = TakeRunner(voice)
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=runner, client=voice)
        tx = [c for c in runner.calls if "transcribe" in c]
        assert tx and all(c[c.index("-l") + 1] == "nl" and c[c.index("-e") + 1] == "whisper" and c[c.index("-m") + 1] == "small" for c in tx), tx
        plan, out, work = setup(root, "en", plan_text([(9, "First line.", None)], "elevenlabs"))
        voice = FakeVoice([2.5])
        runner = TakeRunner(voice)
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=runner, client=voice)
        assert all("-l" not in c and "-m" not in c for c in runner.calls if "transcribe" in c), runner.calls

        # style_voice: a Kokoro plan reads the "## Style" "- Voice:" id (am_michael); an "## Audio" voice wins; af_heart only with neither.
        plan, out, work = setup(root, "stylevoice", plan_text([(5, "A line.", None)], style="- Preset: clean\n- Voice: am_michael"))
        tools = FakeKokoro({})
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools)
        assert [c[c.index("--voice") + 1] for c in tools.calls if "tts" in c] == ["am_michael"], tools.calls
        plan, out, work = setup(root, "audiovoice", plan_text([(5, "A line.", None)], style="- Voice: am_michael", audio="- voice: bf_emma\n"))
        tools = FakeKokoro({})
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools)
        assert [c[c.index("--voice") + 1] for c in tools.calls if "tts" in c] == ["bf_emma"], tools.calls

        # unvoiced: a scene whose narration is "none", "-" or "n/a" (an outro) gets no clip, no take text and keeps its length.
        plan, out, work = setup(root, "quiet", plan_text([(5, "First line.", None), (4, "none", None), (3, "-", None), (3, "n/a", None)]))
        tools = FakeKokoro({})
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools)
        assert [c[c.index("tts") + 1] for c in tools.calls if "tts" in c] == ["First line."], tools.calls
        assert [r["scene"] for r in json.loads((work / "narration.json").read_text(encoding="utf-8"))] == [1]
        plan, out, work = setup(root, "quiet11", plan_text([(9, "First line.", None), (9, "Second line.", None), (4, "none", None)], "elevenlabs"))
        voice = FakeVoice([2.0, 2.0])
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=TakeRunner(voice), client=voice)
        assert "none" not in voice.texts[0] and len(list(out.glob("scene-*.wav"))) == 2, (voice.texts, list(out.glob("*")))

        # markdown: "**Save**" in a narration with no Spoken: line reaches the voice and the caption without the markup.
        plan, out, work = setup(root, "md", plan_text([(5, "Click **Save** and `Done`.", None)]))
        tools = FakeKokoro({})
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools)
        assert [c[c.index("tts") + 1] for c in tools.calls if "tts" in c] == ["Click Save and Done."], tools.calls
        report = json.loads((work / "narration.json").read_text(encoding="utf-8"))
        assert report[0]["caption"] == report[0]["spoken"] == "Click Save and Done.", report

        # script_kokoro: --script prints ElevenLabs take text; on a Kokoro plan it stops with a clear message instead.
        plan, _, _ = setup(root, "kscript", plan_text([(5, "A line.", None), (5, "Another.", None)]))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                narrate.main([str(plan), "--script"])
        except SystemExit as e:
            assert "elevenlabs" in str(e) and "kokoro" in str(e), e
        else:
            raise AssertionError("expected --script to stop on a kokoro plan")

        # teaser: a promo's "## Teaser" lines get their own take. --script --teaser prints those lines (not the master's) with
        # pause markers; --teaser --take splits the take into teaser-NN.wav and teaser word files, the master's files untouched.
        text = plan_text([(4, "Master hook line.", None), (9, "Master benefit line.", None), (5, "Master CTA line.", None)], "elevenlabs")
        text = text.replace("## Mode\nexplainer", "## Mode\npromo") + \
            "## Teaser\n- s1 - 3s: Teaser **hook**.\n- s2 - 4s: Teaser benefit.\n- s3 - 3s: Teaser CTA.\n"
        plan, out, work = setup(root, "teaser", text)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            narrate.main([str(plan), "--script", "--teaser"])
        assert printed.getvalue().strip() == 'Teaser hook. <break time="1.5s" /> Teaser benefit. <break time="1.5s" /> Teaser CTA.', printed.getvalue()
        take = work / "teaser-download.wav"
        work.mkdir()
        voice = FakeVoice([1.5, 2.0, 1.2])
        voice.take("", "", "", take)
        out.mkdir()
        (out / "scene-01.wav").write_bytes(b"master")
        before = plan.read_text(encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            narrate.main([str(plan), "--teaser", "--take", str(take), "--out", str(out), "--work", str(work)], run=TakeRunner(voice))
        clips = sorted(out.glob("teaser-*.wav"))
        assert [c.name for c in clips] == ["teaser-01.wav", "teaser-02.wav", "teaser-03.wav"], list(out.glob("*"))
        assert all(abs(duration(c) - want) < 0.15 for c, want in zip(clips, [1.5, 2.0, 1.2])), [duration(c) for c in clips]
        assert [json.loads((work / "tx" / f"teaser-words-{i:02d}.json").read_text(encoding="utf-8"))[0]["text"] for i in (1, 2, 3)] == ["w0a", "w1a", "w2a"]
        assert (out / "scene-01.wav").read_bytes() == b"master" and not (work / "tx" / "words-01.json").exists()
        assert plan.read_text(encoding="utf-8") == before, "the teaser never edits the plan"
        # A plan without teaser lines stops clearly.
        plan, _, _ = setup(root, "noteaser", plan_text([(5, "A line.", None)], "elevenlabs"))
        try:
            narrate.main([str(plan), "--script", "--teaser"])
        except SystemExit as e:
            assert "## Teaser" in str(e), e
        else:
            raise AssertionError("expected --teaser to stop on a plan with no teaser")

        # setup_stop: elevenlabs with no ELEVENLABS_API_KEY and no connector take stops naming the env var, before any call.
        plan, out, work = setup(root, "nokey", plan_text([(5, "A line.", None)], "elevenlabs"))
        tools = FakeKokoro({})
        try:
            narrate.main([str(plan), "--out", str(out), "--work", str(work)], run=tools, env={})
        except SystemExit as e:
            assert e.code != 0 and "ELEVENLABS_API_KEY" in str(e), e
        else:
            raise AssertionError("expected a setup stop")
        assert tools.calls == [], tools.calls

    print("ok")


if __name__ == "__main__":
    main()
