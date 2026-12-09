"""What narrate.py, elevenlabs_audio.py and suno_music.py share: the bed numbers and the sources and credits notes.

BED_EXTRA  seconds a generated bed runs beyond the video: the length asked of Suno and of ElevenLabs Music.
DUCK_DB    how far a music bed sits under the quietest narration clip (keeps the voice clear; good practice in the spirit of WCAG 1.4.7 Low or No Background Audio, Level AAA, which covers audio-only content; references/audio.md names it).
"""

from __future__ import annotations

from pathlib import Path

BED_EXTRA = 2
DUCK_DB = 20


def add_source(work: Path, line: str) -> None:
    """Append one line to <work>/sources.md, once."""
    work.mkdir(parents=True, exist_ok=True)
    sources = work / "sources.md"
    old = sources.read_text(encoding="utf-8") if sources.exists() else ""
    if line not in old.splitlines():
        sources.write_text(old + ("\n" if old and not old.endswith("\n") else "") + line + "\n", encoding="utf-8")


def drop_music_credit(credits: Path) -> None:
    """Remove any "Music:" line from credits.txt (a paid or Suno bed needs no credit); delete the file when nothing is left."""
    if credits.exists():
        kept = [l for l in credits.read_text(encoding="utf-8").splitlines(keepends=True) if not l.startswith("Music:")]
        credits.write_text("".join(kept), encoding="utf-8") if kept else credits.unlink()


def elevenlabs_plan(tier: str | None) -> str:
    """The plan tier as a sources line names it."""
    return f"ElevenLabs plan: {tier or 'not recorded, a paid plan is needed'}"
