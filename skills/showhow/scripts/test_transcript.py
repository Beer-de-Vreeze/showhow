"""Self-check for the descriptive transcript. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_transcript.py
"""

import tempfile
from pathlib import Path

import transcript

PLAN = """# Showhow Plan: Clean desks

## Mode
explainer - clean desks

## Source
general

## Storyboard

### Scene 1 - Outcome - 5s
Narration: A clean desk keeps private information private.
Visual: card
On screen: Clean desk, clear screen
Seen: The title rises over a tidy desk.

### Scene 2 - Screen, wrong - 9s
Narration: Walk away from an unlocked monitor, and anyone passing can read it.
Visual: scenario
Params: {"set": "office", "beat": "wrong", "who": ["person", "librarian"], "props": {"desk": "default", "monitor": "unlocked"}, "focus": "monitor"}
Seen: The passer-by stops and reads the open monitor.
On screen: Wrong; Anyone passing can read it

### Scene 3 - Outro - 3s
Narration: none
Screen: the end card
On screen: Music: Sascha Ende, CC BY 4.0
Seen: [NEED: what the end card shows]
"""


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        plan = Path(d) / "showhow-plan.md"
        plan.write_text(PLAN, encoding="utf-8")
        assert transcript.main([str(plan)]) == 0
        text = (Path(d) / "transcript.md").read_text(encoding="utf-8")
        rows = [l for l in text.splitlines() if l.startswith("| ") and not l.startswith("| Scene")]
        assert len(rows) == 3, text
        # what is heard: the narration verbatim; an unvoiced scene says so
        assert "| A clean desk keeps private information private. |" in rows[0], rows[0]
        assert "| Walk away from an unlocked monitor, and anyone passing can read it. |" in rows[1], rows[1]
        assert "| [no speech] |" in rows[2], rows[2]
        # what is seen: the scenario scene's Seen: line, another scene's screen and on-screen text
        assert rows[1].endswith("| The passer-by stops and reads the open monitor. |"), rows[1]
        # a Seen: line in any scene is used; a placeholder never prints as what is seen
        assert rows[0].endswith("| The title rises over a tidy desk. |"), rows[0]
        # without a Seen: line, what a viewer sees (the on-screen text and the result), never the Screen: production note
        assert rows[2].endswith("| On screen: Music: Sascha Ende, CC BY 4.0 |") and "end card" not in rows[2] and "NEED" not in rows[2], rows[2]
        # -o writes elsewhere
        out = Path(d) / "elsewhere.md"
        assert transcript.main([str(plan), "-o", str(out)]) == 0 and out.read_text(encoding="utf-8") == text
    print("ok")


if __name__ == "__main__":
    main()
