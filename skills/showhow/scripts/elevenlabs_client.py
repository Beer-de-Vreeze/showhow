"""The ElevenLabs client narrate.py and elevenlabs_audio.py share: one seam for a narration take, a music bed and
sound effects, served by the official SDK (ELEVENLABS_API_KEY, `uv run --group elevenlabs`) or by files the agent
generated with its ElevenLabs connector. The key comes from the environment and is never printed or logged.

fresh() and remember() keep a paid request from running twice: a file made by the SDK carries its request in
<file>.json, and a re-run with the same request reuses the file instead of calling again.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Protocol

KEY = "ELEVENLABS_API_KEY"
SFX_MODEL = "eleven_text_to_sound_v3"


class Voice(Protocol):
    def take(self, text: str, voice: str, model: str, dest: Path) -> None: ...
    def music(self, prompt: str, model: str, length_ms: int, instrumental: bool, dest: Path) -> None: ...
    def sfx(self, prompt: str, seconds: float | None, dest: Path) -> None: ...


class SdkVoice:
    """ElevenLabs through the official SDK."""

    def __init__(self, key: str):
        self.key = key

    def take(self, text: str, voice: str, model: str, dest: Path) -> None:
        dest.write_bytes(b"".join(self._client().text_to_speech.convert(voice_id=voice, text=text, model_id=model, output_format="mp3_44100_128")))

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


def _stamp(dest: Path) -> Path:
    return dest.with_name(dest.name + ".json")


def fresh(client: Voice, dest: Path, key: dict) -> bool:
    """Whether to ask the client for dest: always for connector files (the agent may have made new ones), else only when
    dest was not made from this exact request."""
    if isinstance(client, ConnectorTake) or not dest.is_file() or not _stamp(dest).is_file():
        return True
    return json.loads(_stamp(dest).read_text(encoding="utf-8")) != key


def remember(dest: Path, key: dict) -> None:
    _stamp(dest).write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
