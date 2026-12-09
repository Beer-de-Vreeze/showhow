"""Self-check: each threshold has one home. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_one_home.py

The gate scripts own the numbers; the docs name the gate (G-captions, P-time) instead.
At most one doc may still state a threshold (the teaching law in SKILL.md, the measured level in audio.md),
so a threshold change is one gate edit, its test, and at most one doc.
"""

import re
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"

# threshold -> (wording in a doc, the gate that owns the number, the number as the gate writes it)
THRESHOLDS = {
    "caption characters": (r"37 char", "video_gates.py", "CAPTION_LINE_MAX = 37"),
    "caption lines": (r"\b(2|two) lines in every format", "video_gates.py", "CAPTION_LINES_MAX = 2"),
    "caption reading time": (r"0\.3 ?s per word", "video_gates.py", "CAPTION_SECONDS_PER_WORD = 0.3"),
    "duration hard limit": (r"hard limit \d|limit 60 ?s|\d ?s hard limit", "plan_gates.py", '"howto": {"limit": 180.0'),
    "duration target": (r"\b(45|30|60)-(90|120) ?s\b", "plan_gates.py", "60 <= total <= 120"),
    "promo hard limit": (r"(?<![\d-])90 ?s\b|\b90 seconds", "plan_gates.py", '"promo": {"limit": 90.0'),
    "promo target": (r"(?<![\d-])30-60 ?s\b", "plan_gates.py", "PROMO_TARGET = (30, 60)"),
    "beat tolerance": (r"±0\.15", None, None),  # promo, release and hype beat-lock; teaser shares the master's grid
    "promo teaser limit": (r"teaser[^.\n]{0,40}(?<![\d-])15 ?(s\b|seconds)|(?<![\d-])15 ?(s\b|seconds)[^.\n]{0,20}teaser", "plan_gates.py", "TEASER_MAX = 15.0"),
    "music level": (r"0\.035", None, None),
    "duck level": (r"\b20 ?dB\b", "audio_common.py", "DUCK_DB = 20"),  # audio.md names DUCK_DB; suno_music.py imports it
    "bed extra": (r"(plus|\+) ?2 ?s\b", "audio_common.py", "BED_EXTRA = 2"),  # the Suno length and the ElevenLabs bed
    "page tilt": (r"(?<![\d-])24 ?degrees", "test_recipes.py", "TILT = 24"),  # the tilt rule in promo.md
    "flat by the read": (r"under 4 degrees", "test_recipes.py", "FLAT = 4"),
    "opening words": (r"(?<![\d-])12 words", "plan_gates.py", "OPENING_WORDS = 12"),  # explainer.md, "Script rules"
    "opening on-screen words": (r"(?<![\d-])8 words", "plan_gates.py", "OPENING_SCREEN_WORDS = 8"),
    "instruction run": (r"\b(3|three) (imperative|instruction)s? in a row|\b(3|three) imperatives\b", "plan_gates.py", "IMPERATIVE_RUN = 3"),
    "behaviour share": (r"half (of )?(its|the) body", "plan_gates.py", "BEHAVIOUR_SHARE = 0.5"),
    "text-only share": (r"more than half", "plan_gates.py", "TEXT_SHARE = 0.5"),
    "karaoke span": (r"first 70 ?%", "../assets/kit/showhow-kit.js", "KARAOKE_SPAN = 0.7"),  # step-3-compose.md, "Caption style"
    # spec #86: the law in SKILL.md states the flash count; every other doc names G-flash
    "flashes a second": (r"\b(three|3) (general )?flashes(?! or below)|more than (three|3) times in any|\b3 luminance changes", "video_gates.py", "FLASH_MAX = 3"),
    "caption rate": (r"\b160\b", "video_gates.py", "CAPTION_WPM_MAX = 160"),
    "safe-zone margins": (r"\b(14|35|6) ?%[^.\n]{0,40}(top|bottom|side)", "../assets/kit/showhow-kit.js", "const SAFE = { top: 0.14, bottom: 0.35, side: 0.06 };"),
    "first second": (r"(narration|voice) starts within", "video_gates.py", "FIRST_VOICE_MAX = 1.0"),  # step-3-compose.md
}


def docs_stating(pattern: str) -> list[str]:
    return sorted(
        str(p.relative_to(SKILL))
        for p in SKILL.rglob("*.md")
        if re.search(pattern, p.read_text(encoding="utf-8"), re.I)
    )


def main() -> None:
    for name, (pattern, gate, number) in THRESHOLDS.items():
        found = docs_stating(pattern)
        assert len(found) <= (0 if name.startswith("promo") else 1), f"{name} is stated in {len(found)} docs, keep one (promo: none) and name the gate: {found}"
        if gate:
            assert number in (SCRIPTS / gate).read_text(encoding="utf-8"), f"{name}: {gate} must own the number"
    # the P-words: BANNED_WORDS is the one list; a doc names the gate instead of quoting its words
    from plan_gates import BANNED_WORDS
    for word in BANNED_WORDS:
        found = docs_stating(rf'"{re.escape(word)}"')
        assert not found, f'"{word}" is quoted in {found}; name the P-words gate (BANNED_WORDS) instead'
    # the Hyperframes version: tools.py's HYPERFRAMES is the one pin; docs and scripts call tools.py, never bare npx
    readme = SKILL.parent.parent / "README.md"
    texts = [p for p in [*SKILL.rglob("*.md"), *SCRIPTS.glob("*.py"), *SCRIPTS.glob("*.ps1"), readme]
             if p.name not in ("tools.py", "test_one_home.py") and not {".venv", "out"} & set(p.relative_to(SKILL.parent.parent).parts)]
    for p in texts:
        text = p.read_text(encoding="utf-8")
        assert not re.search(r"hyperframes@\d", text), f"{p.name} names a Hyperframes version; the pin lives in tools.py only"
        assert not re.search(r"npx(\.cmd)?\s+(-y\s+)?hyperframes\b", text), f"{p.name} calls npx hyperframes unpinned; use scripts/tools.py"
    print("ok")


if __name__ == "__main__":
    main()
