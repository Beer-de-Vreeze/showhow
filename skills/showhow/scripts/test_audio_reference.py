"""Self-check: every sound file references/audio.md names exists in assets/sfx. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_audio_reference.py
"""

import re
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SFX = SKILL / "assets" / "sfx"
DOC = (SKILL / "references" / "audio.md").read_text(encoding="utf-8")


def table_names(section: str, row: str) -> list[str]:
    """The file names one row of a `### \\`<dir>/\\`` table names: `a_001–003.ogg` is a range, `_004.ogg` reuses the prefix before it."""
    names, prefix = [], ""
    for token in re.findall(r"`([^`]+)`", row.split("|")[1]):
        # a pattern (footstep_carpet_*) hides which numbers exist; the table names files
        assert token.endswith(".ogg") and "*" not in token, f"audio.md: `{token}` in the {section} table is not a file name; list the files"
        m = re.fullmatch(r"(.*?)(\d+)(?:–(\d+))?\.ogg", token)
        if not m:  # a name without a number
            names.append(f"{section}/{token}")
            continue
        head, a, b = m.groups()
        if head.startswith("_") and prefix:
            head = prefix + head
        prefix = re.sub(r"_[^_]*$", "", head) if "_" in head else head
        for n in range(int(a), int(b or a) + 1):
            names.append(f"{section}/{head}{str(n).zfill(len(a))}.ogg")
    return names


def main() -> None:
    names, section = [], None
    for line in DOC.splitlines():
        m = re.match(r"### `(\w+)/`", line)
        if m:
            section = m.group(1)
        elif line.startswith("#"):
            section = None
        elif section and line.startswith("| `"):
            names += table_names(section, line)
    assert len(names) > 100, f"read only {len(names)} names from audio.md's tables; did the table format change?"
    missing = [n for n in names if not (SFX / n).is_file()]
    # dir-qualified names in the prose and the cue tables (interface/drop_001, impact/impactSoft_medium_*) match a file too
    for name in set(re.findall(r"\b((?:casino|impact|interface|ui|keyboard)/[\w*.–-]+)", DOC)):
        stem = re.sub(r"–\d+$", "", re.sub(r"[.–-]+$", "", name))  # error_005–006: the first of the range
        if not list(SFX.glob(stem if "." in stem.split("/")[1] else stem + ".*")) and not list(SFX.glob(stem + "*")):
            missing.append(name)
    assert not missing, f"audio.md names sound files that do not exist in assets/sfx: {missing}"
    print("ok")


if __name__ == "__main__":
    main()
