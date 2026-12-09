#!/usr/bin/env python3
"""Check showhow's teaching laws on the plan, and on the render's chapters when given.

  uv run --project <skill-dir>/scripts <skill-dir>/scripts/plan_gates.py showhow-plan.md \
      [--chapters chapters.txt --video <video-name>.mp4]

Run it after writing the plan (Step 2) and again after the render with --chapters and --video,
so the timing the viewer actually gets is checked, not only the timing that was planned.

This module owns the plan format (the template in references/step-2-plan.md; a test parses it as shipped).
Parsing is strict: a "### Scene" heading or a storyboard field it can't read is a P-parse failure naming the line,
and the other gates wait until the plan parses. A field runs from "Field:" at the start of a line up to the next
field line, so narration may span lines. Mode (## Mode) and style (- Preset:) are independent; the quick-tip style
only changes the step limits of a howto.

parse_plan(text) returns a dict other scripts may use (render.py reads formats and scene starts):
  mode     howto | update | explainer | promo
  source   codebase | general: where screens and facts come from (## Source, required; None when missing, unknown or
           still the "[codebase / general]" placeholder)
  style    clean | friendly | release | quick-tip | hype (clean when the plan names none)
  direction  the "## Style" section's "- Direction:" phrase ("" when absent or still the "[...]" placeholder)
  formats  format names in FORMATS order: a plan whose MODE_SPECS record allows "many_formats" has its filled "## Formats" (a placeholder, empty or n/a one
           counts as absent; howto ignores it), else the one "## Format: <name> - WxH", else landscape, vertical,
           square for an explainer, landscape, feed, vertical for a promo and ["landscape"] otherwise
  scenes   in plan order, each {n, name, secs, start, line, counter, action, screen, result, on_screen, screen_lines, seen,
           narration, spoken, visual, params}; on_screen is one line, screen_lines its lines (split at line breaks and ";"),
           seen the "Seen:" line; start is the sum of the durations before it (seconds), line is the heading's line number,
           counter is (k, of) or None (a quick-tip numbers its action scenes itself), spoken is the optional
           "Spoken:" form the voice reads instead of the narration ("" when absent; captions keep the narration)
  script   the "## Narration script" section text
  script_source  "pasted" when the "## Script source" value (heading in any case) starts with pasted, else its first word
           ("" when absent or the placeholder)
  no_cast  True when the "## Cast" section (heading in any case) starts with no-cast (--no-cast)
  product, proof, cta, partner, teaser   the text of the "## Product", "## Proof", "## CTA", "## Partner" and "## Teaser"
           sections ("" when absent); has_teaser(plan) says whether a promo or update has a teaser to render
  audio    the "## Audio" section as {tts, voice, model, music_model, music, track, sfx, languages, sent_to}; absent means the free
           defaults: kokoro, bundled, bundled, ["en"]
  errors   the P-parse messages, "line N: ..."; empty when the plan reads cleanly

P-parse:  the modes removed in 3.0.0 are refused with their replacement: "## Mode general" (--mode howto --source
          general) and "## Mode promo-general" (--mode promo --source general); a written "## Teaser" in a howto or
          explainer is refused (teasers are for the MODE_SPECS records with "teaser"); the "## Source" line is codebase or general; every scene
          heading reads as "### Scene N - name - Ns", fields are written "Field:" at the start of a
          line (no markup, each once per scene), a Counter reads as "Step 1 of 4" (or in the plan's language, "Stap 1 van 4") or none, a Preset is a known
          style and a format line names a known format.
P-steps: the step (or change) counters run 1..N with one N, and N fits the mode
          (howto 1-8 steps, update 2-5 changes).
P-action: each step does one thing; catches the usual joins in its Action line: "then", ";",
          arrows, and "and click/press/select/type/open/choose/drag".
P-time:   each step lasts at least 6s (quick-tip 5s, update changes 10s); the whole video stays
          under the hard limit (MODE_SPECS "limit").
P-end:    a howto, whatever its source, ends on a "Now try it" scene (its name in the plan's language: TRY), not a recap; a credits outro
          after it is fine; quick-tip ends on the result.
P-layout: (promo and update: MODE_SPECS "layouts") every voiced body scene has exactly one "Layout:" from the layout menu
          (LAYOUTS, L1-L12 or the name), no two voiced scenes in a row share one (a silent scene between does not break
          the run), at most one L3 (slam), and a "Source: partner" scene never takes a layout that zooms the page (ZOOMS).
P-teaser: (update, only with a written "## Teaser" section; without it, or with "none", no verdict) the lines
          ("- <master scene> - <N>s: <line>") are the hook (first scene), one change (a scene with a Change counter)
          and the last non-credit scene, in that order, totalling at most TEASER_MAX; the hook or change line names
          the ## Product or a version (VERSION: "v2.4", "release 2.4", "2.4.0", "showhow 3.0", not "6.5 hours").
P-described: every number and **bold label** in a scene's optional "On screen:" line is also in that
          scene's "Narration:" line (WCAG 1.2.5 Audio Description (Prerecorded), Level AA); numbers match by digits ("40x" and "1,700" match
          "40" and "1700"), labels ignore case. Runs in every mode; skipped without "On screen:" lines
          and on outro, credit or end-card scenes (their credit line is not narrated).
          A "Visual: scenario" scene instead needs a "Seen:" line, its numbers spoken, every "On screen:" line (split at line
          breaks and ";"; a lone or leading "Wrong"/"Right" exempt) spoken word for word (scenario_gaps: content words,
          word_forms) and its Params focus named by its last word; literal on purpose, a paraphrase fails.
P-need:   (every mode) in a plan whose languages are not just en: no "[NEED" marker left in the scenes' action,
          on-screen, narration and spoken text; a UI label with no localized string or doc stays "[NEED: ...]" until supplied.
Explainer mode (no counters, so no P-steps or P-action; P-time has no step minimum):
P-need:   no "[NEED" marker left in the narration (scenes or the "## Narration script" section).
P-visual: every voiced scene has exactly one "Visual:" from VISUALS; parallax only on the first scene.
P-time:   total under 180s; a total outside 60-120s passes with a warning.
P-end:    the last scene before the outro is a recap.
P-params: a "Visual: scene3d" scene has a "Params:" JSON object with a known "kind" (SCENE3D_KINDS) or a
          "model"; a custom kind names its "module" (.js); a globe has a known "country" code or a "route" of 2+ {name, lat, lon} places; every number in it, strings included, appears in the narration ("stages": 12 and "value": "40%" need "12" and "40" spoken).
          A "Visual: scenario" scene has Params {"set", "beat", "who", "props", "focus"}: the set is one prop.py loads; "beat" is wrong or
          right; "who" names one or two people; each prop in "props" (prop: state) is in the set's library or is a per-video prop in
          <composition>/props/<name>/ (--composition, default composition/ next to the plan) that passes prop.py's check, and its state is
          one it defines; "focus" is one of "props"; a wrong beat is followed by a right beat with the same focus before the next focus or
          the recap; every scenario scene names the same set (one set per video). A value of the wrong JSON type (a list focus, a
          number state) is a failure like any other. Each failure names the scene and what is allowed. Scenario Params carry no
          figures, so P-described applies as ever.
P-words:  a hype run (P_WORD_STYLES) has none of BANNED_WORDS (or their endings) in any scene's narration or "On screen:"
          text; a drafted explainer in another style has none of EXPLAINER_BANNED_WORDS as whole words; the failure names
          the word and scene. A pasted explainer in another style skips it.
A drafted explainer ("## Script source", any case, not starting with pasted; absent or the placeholder fails closed as
drafted; a pasted script skips these four). The outcome is the first body scene, the recap the last (explainer_parts):
P-opening: the outcome's first sentence has at most OPENING_WORDS words (word_count: a spaced hyphen is none; sentences()
          does not split after ABBREVIATIONS) and starts with none of OPENERS as whole words, and the outcome has an
          "On screen:" text of at most OPENING_SCREEN_WORDS words; an outcome with no narration has only its text checked.
P-imperatives: no IMPERATIVE_RUN instruction sentences in a row in the narration, in scene order (imperative(): VERBS,
          AMBIGUOUS_VERBS, VERB_OBJECTS, CLAUSE_OPENERS); the failure names the scenes and the sentences.
P-reason: (warning) a scene with an instruction where neither it nor the next scene has a REASONS marker and the
          next scene is not a wrong scenario beat.
P-callback: (warning) the recap shares no content noun with the outcome's narration.
Every explainer, pasted too (body: the voiced scenes between the outcome and the recap):
P-actor:  a behaviour topic (at least BEHAVIOUR_SHARE of the body sentences are instructions) has a scenario scene, or
          the plan's "## Cast" starts with no-cast; the failure names the scenes and quotes the instructions.
P-text:   at most TEXT_SHARE of the body scenes use a TEXT_ONLY visual; the failure names them.
P-picture: (warning) the outcome or the recap uses a TEXT_ONLY visual: the outcome is the poster, so it shows the subject
          beside its line; the warning names the split frame when the plan has a scenario scene and no no-cast.
Warnings pass and print, as P-time's does.
Promo mode (scenes named by role: Hook, Promise, Benefit, Proof, CTA, optional Outro; no counters):
P-need:   as explainer, also over the on-screen text and the CTA, Proof and Teaser sections.
P-shape:  hook, promise, 2-3 benefits, at most one proof, exactly one CTA, in that order, then an optional outro.
P-hook:   the first scene is the hook and has an "On screen:" text (up from 0s); the "## Product" name is in the
          narration or on-screen text of a scene that starts by PROMO_NAME_BY seconds.
P-teaser: the "## Teaser" lines ("- <master scene> - <N>s: <line>") are one hook, one benefit and the cta of the master, in
          that order, totalling at most TEASER_MAX, and the hook or benefit line names the ## Product; "none" opts out,
          and a promo with no "## Teaser" section (or only the template placeholder) fails.
P-time:   total within MODE_SPECS["promo"]["limit"]; a total outside PROMO_TARGET passes with a warning.
P-proof:  every entry in the "## Proof" section has "source:", and "permission: yes" unless it is a number; a proof
          scene needs an entry. Skipped when there is no proof beat and no entry.
P-partner: only with a "## Partner" section (partner:, products:, status: only when the user states it). A scene with
          "Source: partner" has no "Highlight:" (other than none) and no zoom in "Transition:"; the last scene's "On screen:"
          has the trademark line and "Used with permission from <partner>" (Microsoft: "trademarks of the Microsoft group of
          companies") and no "Not affiliated."; a "<partner> partner" or "Solutions Partner" claim needs a "status:" line.
P-words:  runs for every promo, whatever its style. P-described runs as in every mode.
P-render: with --chapters, the rendered steps (chapters titled "Step N", "Change N" or the language's word: STEP_WORD,
          CHANGE_WORD) match the plan's count and each lasts the minimum; in explainer
          mode there is one chapter per "### " section of the narration script (2-4 when it has none).
P-audio:  the "## Audio" section ("- key: value" lines: tts, voice, model, music-model, music, track, sfx, languages, sent-to; a plan
          without it passes on the free defaults): tts is kokoro or elevenlabs, music bundled, elevenlabs or suno, sfx
          bundled or elevenlabs; a language other than en with kokoro fails naming "--tts elevenlabs"; tts elevenlabs needs a
          model id, music elevenlabs a music-model id; any elevenlabs use needs the sent-to line (the script goes to ElevenLabs); music suno with no track
          file yet reports "waiting for the Suno track" (not a pass; the run stops until the file is in the work folder).
Exit code 1 when a gate fails.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import prop
from video_gates import video_duration

MODES = ("howto", "update", "explainer", "promo")
SOURCES = ("codebase", "general")
STYLES = ("clean", "friendly", "release", "quick-tip", "hype")  # any style works in any mode (SKILL.md "Styles")
# P-words: hype words that make a video sound like every other ad (SKILL.md, references/tones.md `hype`).
# The one list; it applies to the styles in P_WORD_STYLES and to every promo.
BANNED_WORDS = ("seamless", "powerful", "simply", "revolutionary", "game-changing", "unlock", "supercharge", "next-level")
P_WORD_STYLES = ("hype",)
# A drafted explainer in another style bans only the words with no literal use, as whole words ("an unlocked screen",
# "a powerful magnet" and "revolutionary" in a history topic are facts there).
EXPLAINER_BANNED_WORDS = ("seamless", "seamlessly", "simply", "game-changing", "next-level")
# Explainer script rules (references/explainer.md, "Script rules"); the numbers live here only.
OPENING_WORDS = 12  # P-opening: the outcome scene's first sentence
OPENING_SCREEN_WORDS = 8  # P-opening: the outcome scene's On screen: text
OPENERS = ("This is how to", "Welcome", "In this video", "Today we", "Let's talk about")  # topic labels, not claims
IMPERATIVE_RUN = 3  # P-imperatives: this many instruction sentences in a row fail
BEHAVIOUR_SHARE = 0.5  # P-actor: at least this share of instruction sentences in the body makes a behaviour topic
TEXT_SHARE = 0.5  # P-text: more than this share of text-only body scenes fails
TEXT_ONLY = ("card", "kinetic-type")
# The instruction detector's word lists, the one place they live. A sentence is an instruction only when it starts with a
# verb, after an optional prefix (IMPERATIVE_PREFIXES) or a leading clause that starts with a CLAUSE_OPENERS word and ends
# in a comma ("At the end of the day, clear your desk"). A verb that can also start a noun phrase (AMBIGUOUS_VERBS:
# "Clean desks stop leaks") counts only when VERB_OBJECTS follows it ("Clean your desk"); any other verb counts unless a
# verb such as "is" follows ("Change is hard"). Anything else is not an instruction: a missed one costs a missed failure,
# a false one would block a correct plan. English only.
AMBIGUOUS_VERBS = frozenset("check clean clear close complete cool correct cover drop dry empty feed file fill free hand light lock log "
                            "look open pick place press save secure separate set shred sign stop store switch turn type use wait "
                            "warm wash".split())
VERBS = AMBIGUOUS_VERBS | frozenset("add ask avoid choose click delete give keep leave make move put remember remove rinse select "
                                    "shut take tell throw unplug wipe write".split())
VERB_OBJECTS = frozenset("your the a an it this that these those them all every each any up out off away down in".split())
NOT_AFTER_VERB = frozenset("is are was were can could will would may might must should has have had".split())
IMPERATIVE_PREFIXES = ("never", "always", "do not", "don't", "so")
CLAUSE_OPENERS = ("at", "in", "on", "when", "before", "after", "if", "once", "during", "for", "to", "while", "until", "every time")
ABBREVIATIONS = ("e.g.", "i.e.", "dr.", "mr.", "mrs.", "ms.", "vs.", "u.s.")  # a full stop after these ends no sentence
REASONS = re.compile(r"\b(because|so|otherwise|which means|or else|that way)\b", re.I)  # P-reason
# P-callback: short words that are never the noun the recap shares with the opening.
NOT_NOUNS = frozenset("this that with from your they them their there these those have will what when which where while been "
                      "were into only also more most some than then each every just about after before other over very".split())
TTS_ENGINES = ("kokoro", "elevenlabs")
MUSIC_SOURCES = ("bundled", "elevenlabs", "suno")
SFX_SOURCES = ("bundled", "elevenlabs")
FORMATS = ("landscape", "vertical", "square", "feed")
# The storyboard fields of references/step-2-plan.md; a test holds the template to exactly this list.
FIELDS = ("Source", "Screen", "Counter", "Highlight", "Action", "Result", "Narration", "Spoken", "Visual", "Layout", "Params", "Seen", "Caption", "On screen", "Audio", "Transition", "Hold")
PROMO_TARGET = (30, 60)  # outside it P-time warns
TEASER_MAX = 15.0  # the teaser cut: one hook, one benefit and the CTA, at most this long
# Counters ("Step 1 of 4", "Stap 1 van 4") and P-render's chapter titles ("Step 2: ...", "Wijziging 1: ...") in a
# translated plan's words (en, nl, de, fr, es, it, pt); a new language is one word in each.
STEP_WORD = r"step|stap|schritt|[ée]tape|paso|passo"
CHANGE_WORD = r"change|wijziging|änderung|modification|cambio|modifica"
OF_WORD = r"of|van|von|sur|de|di"
# One record per rule set (gate_mode: a quick-tip is a howto in the quick-tip style); a new type or a changed limit
# is one edit here. limit: hard limit in seconds; step: each step's minimum seconds; steps: (min, max) step count;
# unit and counter: what a step is called and the counter word P-render reads; formats: the default formats;
# many_formats: may list several under "## Formats"; teaser: may have a "## Teaser"; layouts: P-layout runs. Every record has every key;
# None means the type has no steps (P-render then counts "Step N" chapters against none planned).
MODE_SPECS = {
    "howto": {"limit": 180.0, "step": 6.0, "steps": (1, 8), "unit": "steps", "counter": STEP_WORD, "formats": ("landscape",), "many_formats": False, "teaser": False, "layouts": False},
    "quick-tip": {"limit": 60.0, "step": 5.0, "steps": (1, 3), "unit": "steps", "counter": STEP_WORD, "formats": ("landscape",), "many_formats": False, "teaser": False, "layouts": False},
    "update": {"limit": 120.0, "step": 10.0, "steps": (2, 5), "unit": "changes", "counter": CHANGE_WORD, "formats": ("landscape",), "many_formats": True, "teaser": True, "layouts": True},
    "explainer": {"limit": 180.0, "step": None, "steps": None, "unit": None, "counter": None, "formats": FORMATS[:3], "many_formats": True, "teaser": False, "layouts": False},
    "promo": {"limit": 90.0, "step": None, "steps": None, "unit": None, "counter": None, "formats": ("landscape", "feed", "vertical"), "many_formats": True, "teaser": True, "layouts": True},
}
# P-end: "Now try it" as a translated plan names it (en try, nl probeer, de probier, fr essayez/essaie, es prueba,
# it/sv prova, pt experimente/tente); a new language is one word here.
TRY = re.compile(r"\b(try|probeer|probier|essa[iy]|pru[eé]b|prova|experimente|tente)", re.I)
PROMO_NAME_BY = 5.0  # the product is named in a scene starting by then
# The visual menu for explainer scenes; a new type is one entry here and one row in references/explainer.md.
VISUALS = ("flow", "chart", "map", "photo", "card", "stroke-reveal", "kinetic-type", "data-anim", "morph", "flat-scene", "parallax", "scene3d", "scenario")
FIRST_SCENE_ONLY = ("parallax",)  # intro motion; it never competes with an explanation
# The layout menu of references/motion-blocks.md, L1-L12 in order; a Layout: line names one by code, name or both.
LAYOUTS = ("Full-bleed", "Split", "Big number", "Device hero", "Fan of cards", "Kinetic type", "Before and after", "Zoomed detail", "Glimpse grid", "Logo sting", "Pull-back", "Overwhelm")
SLAM = 3  # L3 Big number: at most one per video
# The layouts whose recipe or definition zooms the page: L3 slam, L4 lean-scroll, L8 rail-window and rail-tilt, L9 deal-cta
# (each tile fits its rect), L11 Pull-back. A partner screen is never zoomed (promo.md, "Partner products").
ZOOMS = (3, 4, 8, 9, 11)
# Params.kind values with a recipe in assets/scene3d (references/3d-scenes.md); Params.model replaces any kind.
SCENE3D_KINDS = ("machine", "globe", "hero-number", "custom")
MULTI_ACTION = re.compile(r"\bthen\b|;|->|→|\band\s+(?:click|press|select|type|open|choose|drag)\b", re.I)


def parse_plan(text: str) -> dict:
    """The plan as data; see the module docstring for the fields. Unreadable lines land in "errors" (P-parse)."""
    mode_line = re.search(r"^## Mode\s*\n+\s*\[?(\w[\w-]*)", text, re.M)
    if not mode_line:
        raise SystemExit("no '## Mode' section with howto, update, explainer or promo in the plan")
    mode = mode_line.group(1).lower()
    errors: list[str] = []
    if mode == "general":
        errors.append("'general' was removed in 3.0.0; write '## Mode howto' (or explainer) and '## Source general' (--mode howto --source general)")
        mode = "howto"  # so the rest of the plan still parses
    elif mode == "promo-general":  # keep gating as a promo so the one P-parse failure names the fix
        errors.append("'promo-general' was removed in 3.0.0; write '## Mode promo' and '## Source general' (--mode promo --source general)")
        mode = "promo"
    elif mode not in MODES:
        raise SystemExit(f"unknown mode {mode!r} in the plan")
    lines = text.splitlines()

    style = "clean"
    for i, line in enumerate(lines, 1):
        if m := re.match(r"- Preset:[ \t]*\[?`?([\w-]+)", line):
            style = m.group(1).lower()
            if style not in STYLES:
                errors.append(f"line {i}: unknown Preset {style!r} (styles: {', '.join(STYLES)})")

    scenes: list[dict] = []
    fields: dict = {}
    field = None
    for i, line in enumerate(lines, 1):
        if re.match(r"#{1,6}\s*scene\b", line, re.I):
            m = re.fullmatch(r"### Scene (\d+) - (.+) - (\d+(?:\.\d+)?)\s*s\s*", line)
            if not m:
                errors.append(f"line {i}: can't read scene heading {line.strip()!r}; write '### Scene N - name - Ns'")
                field = fields = None
                continue
            fields = {}
            scenes.append({"n": int(m.group(1)), "name": m.group(2).strip(), "secs": float(m.group(3)), "line": i, "fields": fields})
            field = None
        elif line.startswith("#"):
            field = fields = None  # any other heading ends the scene
        elif fields is None:
            continue
        elif m := re.match(rf"({'|'.join(FIELDS)}):(.*)", line):
            field = m.group(1)
            if field in fields:
                errors.append(f"line {i}: second {field}: in scene {scenes[-1]['n']}")
            fields[field] = m.group(2).strip()
        elif m := re.match(rf"[\s>*_`-]*({'|'.join(FIELDS)})[\s*_`]*:", line, re.I):
            errors.append(f"line {i}: can't read field {line.strip()!r}; write '{m.group(1).capitalize()}:' at the start of the line, no markup")
        elif field and line.strip():
            # a field runs up to the next "Field:" line; On screen keeps its line breaks, each is a label line (P-described)
            fields[field] = (fields[field] + ("\n" if field == "On screen" else " ") + line.strip()).strip()

    start = 0.0
    for sc in scenes:
        f = sc.pop("fields")
        counter = f.get("Counter", "")
        c = re.match(rf"(?:(?:{STEP_WORD}|{CHANGE_WORD})\s+)?(\d+)\s+(?:{OF_WORD})\s+(\d+)", counter.lstrip("[*`\" "), re.I)
        if counter and not c and counter.strip("[]*`\" ").lower() not in ("none", "-", "n/a"):
            errors.append(f"line {sc['line']}: can't read the Counter of scene {sc['n']} ({counter!r}); write 'Step 1 of 4' or none")
        sc.update({
            "start": start,
            "counter": (int(c.group(1)), int(c.group(2))) if c else None,
            "action": f.get("Action", ""),
            "screen": f.get("Screen", ""),
            "result": f.get("Result", ""),
            "on_screen": f.get("On screen", "").replace("\n", " "),
            "screen_lines": [l.strip() for l in re.split(r"[;\n]", f.get("On screen", "")) if l.strip()],
            "seen": f.get("Seen", ""),
            "narration": f.get("Narration", ""),
            "spoken": f.get("Spoken", ""),
            "visual": f.get("Visual", "").strip("[]*` ").lower(),
            "layout": f.get("Layout", "").strip("[]*` "),
            "params": f.get("Params", "").strip("`"),
            "source": f.get("Source", "").strip("[]*` ").lower(),
            "highlight": f.get("Highlight", "").strip("[]*` "),
            "transition": f.get("Transition", ""),
            "audio": f.get("Audio", ""),
            "hold": f.get("Hold", "").strip("[]*` ").lower().startswith("yes"),  # a deliberate still: G-still skips the scene
        })
        start += sc["secs"]
    if not scenes and not errors:
        raise SystemExit("no '### Scene N - name - Ns' blocks in the plan's storyboard")
    if gate_mode({"style": style, "mode": mode}) == "quick-tip":
        # A quick-tip shows no counter (SKILL.md): its action scenes are the steps.
        acts = [sc for sc in scenes if has_action(sc)]
        for k, sc in enumerate(acts, 1):
            sc["counter"] = (k, len(acts))

    formats = list(MODE_SPECS[mode]["formats"])
    # Where the record allows many_formats, a filled "## Formats" wins over the single "## Format: <name> - WxH" line; a "## Formats" that is
    # still the template placeholder, empty or n/a counts as absent, and a howto reads only the single line.
    many = re.search(r"^## Formats\b[^\n]*\n?(.*?)(?=^#|\Z)", text, re.M | re.S) if MODE_SPECS[mode]["many_formats"] else None
    if many and unfilled(many.group(1)):
        many = None
    source = many or re.search(r"^## Format:(.*)$", text, re.M)
    if source:
        where = f"line {text.count(chr(10), 0, source.start()) + 1}"
        found = [f for f in FORMATS if re.search(rf"\b{f}\b", source.group(1))]
        if not many and "[" in source.group(1):
            errors.append(f"{where}: the '## Format:' line is still the template placeholder; write one format, e.g. '## Format: landscape - 1920x1080'")
        elif not many and len(found) > 1:
            errors.append(f"{where}: '## Format:' names {', '.join(found)}; write one format (an explainer lists several under '## Formats')")
        elif found:
            formats = found
        else:
            errors.append(f"{where}: no format name ({', '.join(FORMATS)}) in {source.group(1).strip()!r}")

    # After the storyboard check, so a plan with no scenes still stops with its own message.
    src = None
    if m := re.search(r"^## Source\s*\n+\s*(\w[\w-]*)", text, re.M):  # the "[codebase / general]" placeholder is no Source
        src = m.group(1).lower()
        if src not in SOURCES:
            errors.append(f"line {text[:m.start(1)].count(chr(10)) + 1}: unknown Source {src!r} (allowed: {', '.join(SOURCES)})")
            src = None
    else:
        errors.append(f"no '## Source' section; write one line, {' or '.join(SOURCES)}")

    teaser = section(text, "Teaser")
    if not MODE_SPECS[mode]["teaser"] and teaser_state(teaser) == "lines":
        errors.append("teasers are for promo and update; remove the '## Teaser' section")

    kv = {k.lower().replace("-", "_"): v.strip().strip("`") for k, v in re.findall(r"^[-*]\s*([\w-]+):[ \t]*(.*)$", section(text, "Audio"), re.M)}
    kv = {k: "" if v.startswith("[") else v for k, v in kv.items()}
    # The voice line may say why the voice fits after the id ("<id> - calm and warm"); the id is its first word.
    audio = {"tts": kv.get("tts") or "kokoro", "voice": (kv.get("voice", "").split() or [""])[0], "model": kv.get("model", ""),
             "music_model": kv.get("music_model", ""),
             "music": kv.get("music") or "bundled", "track": kv.get("track", ""), "sfx": kv.get("sfx") or "bundled",
             "languages": [l.strip().lower() for l in (kv.get("languages") or "en").split(",") if l.strip()],
             "sent_to": kv.get("sent_to", "")}

    script = re.search(r"^## Narration script\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    direction = re.search(r"^[-*]\s*Direction:[ \t]*([^\[\n].*)$", section(text, "Style"), re.M)
    written = "" if unfilled(section(text, "Script source", re.I)) else section(text, "Script source", re.I).strip("`* ").lower()
    return {"mode": mode, "source": src, "style": style, "direction": direction[1].strip() if direction else "",
            "script_source": "pasted" if written.startswith("pasted") else written.split()[0].strip("`*.") if written else "",
            "no_cast": section(text, "Cast", re.I).strip("`*- ").lower().startswith("no-cast"),
            "formats": formats, "scenes": scenes, "errors": errors,
            "script": script.group(1) if script else "", "product": section(text, "Product"),
            "proof": section(text, "Proof"), "cta": section(text, "CTA"), "partner": section(text, "Partner"), "teaser": teaser, "audio": audio}


def section(text: str, name: str, flags: int = 0) -> str:
    m = re.search(rf"^## {name}\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S | flags)
    return m.group(1).strip() if m else ""


def unfilled(text: str) -> bool:
    """A section left empty, n/a or as the template's "[...]" placeholder."""
    text = text.strip()
    return not text or text.startswith("[") or text.strip("`* ").lower() in ("n/a", "-")


def teaser_state(teaser: str) -> str:
    """The one teaser rule: "lines" when the "## Teaser" section is written, "none" for the opt-out, "missing" when it
    is absent, empty or still the template placeholder."""
    if teaser.strip("`* ").lower() == "none":
        return "none"
    return "missing" if unfilled(teaser) else "lines"


TEASER_LINE = re.compile(r"[-*]\s*(.+?)\s+-\s+(\d+(?:\.\d+)?)\s*s\s*:\s*(.*)")
UNKNOWN_ROLE = "unknown"  # a teaser or promo scene whose role can't be told
# A version as an update teaser says it: v2.4 or showhow3.0, 2.4.0, "release 2.4", or 2.4 not followed by a word
# ("showhow 3.0", "in 2.4."); a figure such as "6.5 hours" is not a version.
VERSION = re.compile(r"[a-z]\d+\.\d+|\b\d+\.\d+\.\d+|\b(?:version|release|update)\s+\d+\.\d+|\b\d+\.\d+(?![\d.]*\s*[a-z%])", re.I)


def teaser_lines(teaser: str) -> list[re.Match | None]:
    """Each non-blank "## Teaser" line read as "- <master scene> - <N>s: <line>" (name, secs, line); None when it does not read."""
    return [TEASER_LINE.fullmatch(l.strip()) for l in teaser.splitlines() if l.strip()]


def has_teaser(plan: dict) -> bool:
    """A promo or update with a written "## Teaser" section; render.py renders and previews it."""
    return MODE_SPECS[plan["mode"]]["teaser"] and teaser_state(plan["teaser"]) == "lines"


def gate_mode(plan: dict) -> str:
    """The rule set: a quick-tip howto is held to the quick-tip limits."""
    return "quick-tip" if plan["style"] == "quick-tip" and plan["mode"] == "howto" else plan["mode"]


def numbers(text: str) -> set[str]:
    """Digits as spoken: no thousands commas, no sign, no trailing decimal zeros ("2.50" and "2.5" match)."""
    found = re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d{3})", "", text))
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in found}


def described_gaps(scene: dict) -> list[str]:
    shown, said = scene["on_screen"], scene["narration"]
    labels = re.findall(r"\*\*(.+?)\*\*", shown)
    spoken = said.replace("*", "").lower()
    # a figure is spoken as digits or as its number word ("3" or "three")
    said_numbers = numbers(said) | {str(NUMBER_WORDS.index(w)) for w in map(plain, TOKEN.findall(said)) if w in NUMBER_WORDS}
    return sorted(numbers(shown) - said_numbers) + [f"'{b}'" for b in labels if b.lower() not in spoken]


def body_scenes(scenes: list[dict]) -> list[dict]:
    """The scenes minus any credits, outro or end card: P-end judges the last of these."""
    return [sc for sc in scenes if not re.search(r"outro|credit|end card", sc["name"], re.I)] or scenes


def filled(value: str) -> bool:
    """A field with content: not empty, none, - or n/a (an outro's "Narration: none" is unvoiced)."""
    return value.strip("[]*` ").lower() not in ("", "none", "-", "n/a")


def has_action(scene: dict) -> bool:
    return filled(scene["action"])


def step_scenes(plan: dict) -> list[dict]:
    return [s for s in plan["scenes"] if s["counter"]]


def check_words(plan: dict) -> list[tuple[str, bool, str]]:
    """P-words: no banned word (or its ending: "unlocks", "supercharged") in the narration or on-screen text; runs for
    P_WORD_STYLES runs and every promo; a drafted explainer in another style checks EXPLAINER_BANNED_WORDS as whole words."""
    if plan["style"] in P_WORD_STYLES or plan["mode"] == "promo":
        words, ending = BANNED_WORDS, r"\w*"
    elif drafted(plan):
        words, ending = EXPLAINER_BANNED_WORDS, r"(?![\w-])"
    else:
        return []
    found = [f"scene {s['n']}: {w}" for s in plan["scenes"] for w in words
             if re.search(rf"(?<![\w-]){re.escape(w)}{ending}", s["narration"] + " " + s["on_screen"], re.I)]
    return [("P-words", not found, "no banned hype words" if not found else "banned: " + "; ".join(found))]


def check_plan(plan: dict, composition: Path | None = None) -> list[tuple[str, bool, str]]:
    results = check_mode(plan, composition)
    return results if plan["errors"] else results + check_words(plan) + [check_audio(plan["audio"])]


def check_audio(audio: dict) -> tuple[str, bool, str]:
    """P-audio: engine, model id, sources, languages and the sent-to line of the "## Audio" section."""
    bad = []
    for key, allowed in (("tts", TTS_ENGINES), ("music", MUSIC_SOURCES), ("sfx", SFX_SOURCES)):
        if audio[key] not in allowed:
            bad.append(f"{key} {audio[key]!r} is not one of {', '.join(allowed)}")
    langs = audio["languages"]
    if bad_langs := [l for l in langs if not re.fullmatch(r"[a-z]{2,3}", l)]:
        bad.append(f"unknown language code {', '.join(bad_langs)} (two or three letters, e.g. en, nl)")
    if audio["tts"] == "kokoro" and any(l != "en" for l in langs):
        bad.append(f"showhow narrates Kokoro in English only; languages {', '.join(langs)} need --tts elevenlabs")
    if audio["tts"] == "elevenlabs" and not audio["model"]:
        bad.append("tts elevenlabs needs an explicit model id (- model: ...)")
    if audio["music"] == "elevenlabs" and not audio["music_model"]:
        bad.append("music elevenlabs needs an explicit model id (- music-model: ...)")
    if "elevenlabs" in (audio["tts"], audio["music"], audio["sfx"]) and not audio["sent_to"]:
        bad.append("ElevenLabs is used but the sent-to line is missing (- sent-to: the script is sent to ElevenLabs)")
    if bad:
        return ("P-audio", False, "; ".join(bad))
    if audio["music"] == "suno" and not audio["track"]:
        return ("P-audio", False, "waiting for the Suno track: drop the file in the work folder's music folder and write it as '- track: <file>'")
    return ("P-audio", True, f"tts {audio['tts']}, music {audio['music']}, sfx {audio['sfx']}, languages {','.join(langs)}")


def check_mode(plan: dict, composition: Path | None = None) -> list[tuple[str, bool, str]]:
    if plan["errors"]:
        # The other gates would judge a misread plan, so they wait until it parses.
        return [("P-parse", False, "; ".join(plan["errors"]))]
    mode, scenes, steps = gate_mode(plan), plan["scenes"], step_scenes(plan)
    results = []
    layout = [check_layout(plan)] if MODE_SPECS[mode]["layouts"] else []
    if mode == "explainer":
        return check_explainer(plan, composition) + check_described(scenes, composition)
    if mode == "promo":
        return check_promo(plan) + layout + check_described(scenes)

    totals = {c[1] for c in (s["counter"] for s in steps)}
    order = [s["counter"][0] for s in steps]
    # A step may span scenes (same counter), so compare the distinct numbers in order.
    distinct = [n for i, n in enumerate(order) if i == 0 or n != order[i - 1]]
    n = max(totals) if totals else 0
    ok = bool(steps) and len(totals) == 1 and distinct == list(range(1, n + 1))
    spec = MODE_SPECS[mode]
    low, high = spec["steps"]
    ok = ok and low <= n <= high
    results.append(("P-steps", ok, f"{n} {spec['unit']}, counters {distinct or 'none'} of {sorted(totals) or 'none'} (allowed {low}-{high})"))

    bad = [f"scene {s['n']}: {s['action']}" for s in steps if MULTI_ACTION.search(s["action"])]
    results.append(("P-action", not bad, "one action per step" if not bad else "more than one action in " + " | ".join(bad)))

    per_step: dict[int, float] = {}
    for s in steps:
        per_step[s["counter"][0]] = per_step.get(s["counter"][0], 0.0) + s["secs"]
    short = [f"step {k} {v:.1f}s" for k, v in per_step.items() if v < spec["step"]]
    total = sum(s["secs"] for s in scenes)
    over = total > spec["limit"]
    msg = f"total {total:.0f}s (limit {spec['limit']:.0f}s), each step at least {spec['step']:.0f}s"
    if short:
        msg += "; too short: " + ", ".join(short)
    results.append(("P-time", not short and not over, msg))

    if mode == "howto":
        body = body_scenes(scenes)
        last = body[-1]["name"] if body else "none"
        ok = bool(TRY.search(last))
        results.append(("P-end", ok, f"last scene is {last!r}" + ("" if ok else "; end on 'Now try it' with a concrete example, not a recap")))

    if has_teaser(plan):
        product = plan["product"].splitlines()[0].strip("[]*` ") if plan["product"] else ""
        results.append(check_teaser(plan, product, "hook change get", update_role(scenes), ("hook", "change")))
    return results + layout + check_need(plan, []) + check_described(scenes)


def check_need(plan: dict, own: list[str]) -> list[tuple[str, bool, str]]:
    """P-need over the mode's own text, plus every scene's action, on-screen, narration and spoken text in a plan whose
    languages are not just en (a translated plan has no label left to look up); no verdict when there is nothing to check."""
    texts = list(own)
    if plan["audio"]["languages"] != ["en"]:
        texts += [f"{s['action']} {s['on_screen']} {s['narration']} {s['spoken']}" for s in plan["scenes"]]
    if not texts:
        return []
    needs = list(dict.fromkeys(re.findall(r"\[NEED[^\]]*\]?", " ".join(texts))))
    return [("P-need", not needs, "no [NEED] markers left" if not needs else "unfilled: " + "; ".join(needs))]


def check_described(scenes: list[dict], composition: Path | None = None) -> list[tuple[str, bool, str]]:
    if not any(s["on_screen"] or s["visual"] == "scenario" for s in scenes):
        return []
    # The outro's credit line ("CC BY 4.0") is a licence notice, not a fact the voice must say.
    gaps = []
    for s in body_scenes(scenes):
        if s["on_screen"] and (g := described_gaps(s)):
            gaps.append(f"scene {s['n']} missing {', '.join(g)}")
        if s["visual"] == "scenario":  # on top of the numbers and bold labels of every scene
            gaps += scenario_gaps(s, composition)
    return [("P-described", not gaps, "on-screen facts are spoken" if not gaps else "; ".join(gaps))]


# P-described in a scenario scene, the label rule: every word of a label line outside LABEL_STOP is said in the narration
# or the Spoken: line, compared by word_forms. LABEL_STOP holds the words that carry no fact of the label: articles,
# pronouns, auxiliaries and the commonest prepositions and conjunctions; "do", "not", "before" and "only" are not in it.
LABEL_STOP = frozenset("a an the i you he she it we they me him her us them my your his its our their this that these those "
                       "is are was were be been being am has have had will would can could shall should may might must "
                       "of in on at to for with from by as into onto and or but nor so if than".split())
NUMBER_WORDS = tuple("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                     "seventeen eighteen nineteen twenty".split())  # the same word as their digits, both ways
BEAT_WORDS = ("wrong", "right")  # alone on a label line, or before a colon, hyphen, dash or comma: the icon's word, never spoken
TOKEN = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
UNFILLED_SEEN = ("tbd", "todo", "tba", "?", "...")


def written(seen: str) -> bool:
    """A Seen: line with a description in it: not empty, none, a "[...]" placeholder, TBD or a [NEED] marker."""
    seen = seen.strip()
    return filled(seen) and not seen.startswith("[") and "[NEED" not in seen and seen.strip("*` ").lower() not in UNFILLED_SEEN


def plain(word: str) -> str:
    """A word lower-cased, accents folded ("Café" is "cafe") and a contraction's ending dropped ("don't" is "do", "it's" "it")."""
    w = "".join(c for c in unicodedata.normalize("NFKD", word.lower().replace("’", "'")) if not unicodedata.combining(c))
    return re.sub(r"n't$|'\w*$", "", w)


def word_forms(word: str) -> set[str]:
    """The forms a word is compared by: plain(), a number word as its digits, and a simple stem: -s, -es after a hissing
    sound, -ies and -ied as -y, -ed and -ing (with the silent e put back and a doubled consonant undone). A word of four
    letters or fewer, or ending in -ss, -us or -is, is never stemmed ("bias", "news", "glass", "status")."""
    w = plain(word)
    if w in NUMBER_WORDS:
        return {str(NUMBER_WORDS.index(w))}
    forms = {w}
    if len(w) <= 4 or w.endswith(("ss", "us", "is")):
        return forms
    if w.endswith(("ies", "ied")):
        forms.add(w[:-3] + "y")
    if re.search(r"(?:s|x|z|ch|sh)es$", w):
        forms.add(w[:-2])
    if w.endswith("s"):
        forms.add(w[:-1])
    for end in ("ing", "ed"):
        if w.endswith(end):
            base = w[:-len(end)]
            forms |= {base, base + "e"} | ({base[:-1]} if len(base) > 2 and base[-1] == base[-2] else set())
    return forms


def said_forms(text: str) -> set[str]:
    """Every form of every word said, a hyphenated word also as its parts and run together ("sticky-note", "e-mail")."""
    out: set[str] = set()
    for t in TOKEN.findall(text):
        for part in [t, t.replace("-", "")] + t.split("-"):
            out |= word_forms(part)
    return out


def unsaid(line: str, said: set[str]) -> list[str]:
    """The words of a label line, outside LABEL_STOP, that the narration does not say."""
    missing = []
    for t in TOKEN.findall(line):
        parts = [p for p in t.split("-") if plain(p) and plain(p) not in LABEL_STOP]
        if parts and not word_forms(t.replace("-", "")) & said and not all(word_forms(p) & said for p in parts):
            missing.append(plain(t))
    return missing


def focus_names(focus: str, composition: Path | None) -> list[str]:
    """What names the focus prop: its full name, any one word of it, or a spoken name from its prop.json."""
    words = [w for w in re.split(r"[-_\s]+", focus) if w]
    spoken: list[str] = []
    try:
        folder = prop.find(focus, composition)
        spoken = list(prop.load(folder)[2].get("spoken", [])) if folder else []
    except ValueError:  # P-params names a prop that fails its check
        pass
    return list(dict.fromkeys([" ".join(words), *words, *spoken]))


def scenario_gaps(scene: dict, composition: Path | None = None) -> list[str]:
    """A scenario scene's own P-described failures: no Seen: line, a label line not spoken, the focus prop not named."""
    where, gaps = f"scene {scene['n']}", []
    seen = scene["seen"].strip()
    if "[NEED" in seen:
        gaps.append(f"{where} Seen: line still has {re.search(r'\[NEED[^\]]*\]?', seen).group(0)}; fill it")
    elif not written(seen):
        gaps.append(f"{where} has no Seen: line; write one sentence of what the people do that carries the meaning")
    said = said_forms(f"{scene['narration']} {scene['spoken']}") if filled(scene["narration"]) else set()
    for line in scene["screen_lines"]:
        words = re.sub(rf"^[\s*_`]*(?:{'|'.join(BEAT_WORDS)})[\s*_`]*(?:[:,\-–—]|$)", "", line, flags=re.I)
        if missing := unsaid(words, said):
            gaps.append(f"{where} label line {line!r} is not spoken: say {', '.join(missing)}")
    try:
        focus = json.loads(scene["params"] or "{}").get("focus")
    except (json.JSONDecodeError, AttributeError):  # P-params names a broken Params
        focus = None
    if isinstance(focus, str) and focus:
        names = focus_names(focus, composition)
        if not any(all(word_forms(w) & said for w in TOKEN.findall(n)) for n in names):
            gaps.append(f"{where} does not name its focus {focus!r}; say {' or '.join(repr(n) for n in names)}")
    return gaps


def layout_number(value: str) -> int | None:
    """The menu number (1-12) a Layout: value names by code ("L8"), name ("Zoomed detail") or both; None if unknown."""
    m = re.fullmatch(r"L(\d+)(?:\s+(.+))?", value, re.I)
    if m:
        n = int(m.group(1))
        named = not m.group(2) or m.group(2).strip().lower() == LAYOUTS[n - 1].lower() if 1 <= n <= len(LAYOUTS) else False
        return n if named else None
    return next((i for i, name in enumerate(LAYOUTS, 1) if name.lower() == value.lower()), None)


def check_layout(plan: dict) -> tuple[str, bool, str]:
    """P-layout: every voiced body scene has exactly one known layout, no two in a row share one, at most one slam, no
    partner screen on a zooming layout."""
    bad, picked = [], []
    for s in (s for s in body_scenes(plan["scenes"]) if s["narration"]):
        value = s["layout"]
        n = None if re.search(r"[,/+]", value) else layout_number(value)
        if not value:
            bad.append(f"scene {s['n']} has no Layout:")
        elif n is None:
            bad.append(f"scene {s['n']} has no known single layout: {value!r} (menu: L1-L{len(LAYOUTS)} in references/motion-blocks.md)")
        else:
            picked.append((s["n"], n))
            if s["source"] == "partner" and n in ZOOMS:
                bad.append(f"scene {s['n']} is a partner screen on L{n} {LAYOUTS[n - 1]}, which zooms the page; pick a layout that shows it at 1x")
    for (a, x), (b, y) in zip(picked, picked[1:]):
        if x == y:
            bad.append(f"scenes {a} and {b} both use L{x} {LAYOUTS[x - 1]}")
    slams = [str(a) for a, x in picked if x == SLAM]
    if len(slams) > 1:
        bad.append(f"at most one slam (L{SLAM} {LAYOUTS[SLAM - 1]}): scenes {' and '.join(slams)}")
    return ("P-layout", not bad, "; ".join(bad) or "one known layout per scene, no repeat in a row, at most one slam")


def check_explainer(plan: dict, composition: Path | None = None) -> list[tuple[str, bool, str]]:
    scenes = plan["scenes"]
    results = check_need(plan, [plan["script"], *(s["narration"] for s in scenes)])

    bad = []
    for s in scenes:
        if s["visual"].strip() in FIRST_SCENE_ONLY and s is not scenes[0]:
            bad.append(f"scene {s['n']} uses {s['visual'].strip()!r}, allowed only on the first scene")
            continue
        if not s["narration"]:
            continue
        kinds = [v.strip() for v in re.split(r"[,/+]|\band\b", s["visual"]) if v.strip()]
        if len(kinds) != 1:
            bad.append(f"scene {s['n']} has {len(kinds) or 'no'} Visual: values (need exactly one)")
        elif kinds[0] not in VISUALS:
            bad.append(f"scene {s['n']} unknown visual {kinds[0]!r} (allowed: {', '.join(VISUALS)})")
    results.append(("P-visual", not bad, "one known visual per voiced scene" if not bad else "; ".join(bad)))

    total = sum(s["secs"] for s in scenes)
    msg = f"total {total:.0f}s (limit {MODE_SPECS['explainer']['limit']:.0f}s)"
    if not 60 <= total <= 120:
        msg += "; warning: outside 60-120s"
    results.append(("P-time", total <= MODE_SPECS["explainer"]["limit"], msg))

    body = body_scenes(scenes)
    ok = "recap" in body[-1]["name"].lower()
    results.append(("P-end", ok, f"last scene is {body[-1]['name']!r}" + ("" if ok else "; end on a recap")))
    return results + check_params(plan, composition) + (check_script(plan) if drafted(plan) else []) + check_structure(plan)


def drafted(plan: dict) -> bool:
    """An explainer whose script the agent wrote: only "## Script source" pasted exempts it from the script rules."""
    return plan["mode"] == "explainer" and plan["script_source"] != "pasted"


def sentences(text: str) -> list[str]:
    out: list[str] = []
    for piece in re.split(r"(?<=[.!?])\s+", text.replace("*", "").replace("’", "'").strip()):
        if out and out[-1].split()[-1].lower() in ABBREVIATIONS:  # "e.g. axolotls" goes on
            out[-1] += " " + piece
        elif piece:
            out.append(piece)
    return out


def word_count(text: str) -> int:
    """Words that have a letter or digit: a spaced hyphen used as a dash is none."""
    return sum(1 for t in text.split() if re.search(r"[^\W_]", t))


def imperative(sentence: str) -> bool:
    """An instruction, only when the gate is sure (VERBS and the lists after it); a sentence it can't classify is not one."""
    s = sentence.lower()
    head, comma, rest = s.partition(",")
    leading = comma and re.match(rf"(?:{'|'.join(CLAUSE_OPENERS)})\b", head.strip())
    for part in (s, rest) if leading else (s,):  # the sentence, then what follows a leading clause
        part = part.strip()
        part = next((part[len(p):] for p in IMPERATIVE_PREFIXES if part.startswith(p + " ")), part)
        words = re.findall(r"[a-z']+", part) + [""]
        if words[0] in AMBIGUOUS_VERBS:
            if words[1] in VERB_OBJECTS:
                return True
        elif words[0] in VERBS and words[1] not in NOT_AFTER_VERB:
            return True
    return False


def opener(sentence: str) -> str | None:
    """The OPENERS entry a sentence starts with, as whole words after any quote or markdown; "Welcome" only as a greeting."""
    lead = re.sub(r"^[\s>*_`#\"'“‘-]+", "", sentence)
    return next((o for o in OPENERS if re.match(r"welcome(?:,|\s+to\b|[\s.!?]*$)" if o == "Welcome" else rf"{re.escape(o)}\b", lead, re.I)), None)


def wrong_beat(scene: dict) -> bool:
    try:
        return scene["visual"] == "scenario" and json.loads(scene["params"] or "{}").get("beat") == "wrong"
    except (json.JSONDecodeError, AttributeError):  # P-params names a broken Params
        return False


def content_nouns(text: str) -> set[str]:
    return {w.rstrip("s") for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in NOT_NOUNS}


def explainer_parts(scenes: list[dict]) -> tuple[dict, list[dict], dict]:
    """The outcome (the first body scene), the voiced scenes between, and the recap (the last body scene)."""
    body = body_scenes(scenes)
    return body[0], [s for s in body[1:-1] if filled(s["narration"])], body[-1]


def check_script(plan: dict) -> list[tuple[str, bool, str]]:
    """The wording rules of a drafted explainer: P-opening and P-imperatives fail; P-reason and P-callback only warn."""
    scenes = plan["scenes"]
    first, _, recap = explainer_parts(scenes)
    why = "; script source is not `pasted`, so the drafted rules apply"
    voiced = filled(first["narration"])
    opening = (sentences(first["narration"]) or [""])[0] if voiced else ""
    words, shown = word_count(opening), word_count(first["on_screen"])
    bad = []
    if words > OPENING_WORDS:
        bad.append(f"its first sentence has {words} words (limit {OPENING_WORDS}): {opening!r}")
    if found := opener(opening):
        bad.append(f"it opens with {found!r}, a topic label: {opening!r}; open on a claim or question about the viewer's world")
    if not shown:
        bad.append("it has no 'On screen:' text; repeat the opening claim in a few words")
    elif shown > OPENING_SCREEN_WORDS:
        bad.append(f"its 'On screen:' text has {shown} words (limit {OPENING_SCREEN_WORDS}): {first['on_screen']!r}")
    done = f"opens in {words} words, the claim on screen" if voiced else "has no narration; checked its 'On screen:' text only"
    results = [("P-opening", not bad, f"scene {first['n']}: " + ("; ".join(bad) + why if bad else done))]

    runs, run = [], []
    for s in scenes:
        for t in sentences(s["narration"]):
            run = run + [(s["n"], t)] if imperative(t) else []
            if len(run) == IMPERATIVE_RUN:
                runs.append(f"scenes {', '.join(dict.fromkeys(str(n) for n, _ in run))}: " + " ".join(repr(t) for _, t in run))
    results.append(("P-imperatives", not runs, "; ".join(runs) + f"; {IMPERATIVE_RUN} instructions in a row, put a reason or a wrong beat between them" + why
                    if runs else f"no {IMPERATIVE_RUN} instructions in a row"))

    lone = [f"scene {s['n']}" for s, nxt in zip(scenes, scenes[1:] + [None]) if any(imperative(t) for t in sentences(s["narration"]))
            and not REASONS.search(s["narration"]) and not (nxt and (REASONS.search(nxt["narration"]) or wrong_beat(nxt)))]
    results.append(("P-reason", True, "every instruction has a reason in its scene or the next" if not lone else
                    f"warning: no reason in or after {', '.join(lone)}; add a sentence of why that names who or what is affected, or a wrong beat"))

    if recap is not first and voiced:
        shared = content_nouns(first["narration"]) & content_nouns(recap["narration"])
        results.append(("P-callback", True, f"the recap reuses {', '.join(sorted(shared))}" if shared else
                        f"warning: recap scene {recap['n']} shares no noun with the opening; answer it in the opening's own words"))
    return results


def check_structure(plan: dict) -> list[tuple[str, bool, str]]:
    """Every explainer, pasted too: P-actor (a behaviour topic is acted out) and P-text (the body is not mostly text)."""
    _, body, _ = explainer_parts(plan["scenes"])
    said = [(s["n"], t) for s in body for t in sentences(s["narration"])]
    orders = [(n, t) for n, t in said if imperative(t)]
    msg = f"{len(orders)} of {len(said)} body sentences are instructions"
    ok = True
    if said and len(orders) >= BEHAVIOUR_SHARE * len(said):
        acted = any(s["visual"] == "scenario" for s in plan["scenes"])
        ok = acted or plan["no_cast"]
        msg += (", acted in scenario scenes" if acted else ", no-cast" if ok else
                f" (scenes {', '.join(dict.fromkeys(str(n) for n, _ in orders))}: {' '.join(repr(t) for _, t in orders)}), a behaviour topic "
                "with no scenario scene; show it with wrong and right scenario scenes (references/explainer.md, \"Scenario\"), "
                "or write no-cast under '## Cast' when the user gave --no-cast")
    results = [("P-actor", ok, msg)]
    text = [s for s in body if s["visual"] in TEXT_ONLY]
    ok = len(text) <= TEXT_SHARE * len(body)
    results.append(("P-text", ok, f"{len(text)} of {len(body)} body scenes are text only" + ("" if ok else
                    f" (scenes {', '.join(str(s['n']) for s in text)}); give them a picture: a scenario, flow, photo or another visual that is not {' or '.join(TEXT_ONLY)}")))
    first, _, recap = explainer_parts(plan["scenes"])
    bare = [s for s in ([first] if recap is first else [first, recap]) if s["visual"] in TEXT_ONLY]
    cast = any(s["visual"] == "scenario" for s in plan["scenes"]) and not plan["no_cast"]
    how = ("the split frame: the line on a panel beside a close-up of the set with a person (references/scenario.md, \"Opening and recap\")"
           if cast else "a picture of the subject beside the line (photo, flat-scene or another visual)")
    names = " and ".join(f"scene {s['n']} ({s['name']}, {s['visual']})" for s in bare)
    results.append(("P-picture", True, "the opening and the recap show a picture" if not bare else
                    f"warning: {names} {'is' if len(bare) == 1 else 'are'} text only; the opening is the poster and the recap answers it, so show {how}"))
    return results


def role(scene: dict) -> str:
    m = re.match(r"(hook|promise|benefit|proof|cta|call to action|outro|credits?|end card)\b", scene["name"].strip(), re.I)
    return {"call to action": "cta", "credit": "outro", "credits": "outro", "end card": "outro"}.get(m.group(1).lower(), m.group(1).lower()) if m else UNKNOWN_ROLE


def check_promo(plan: dict) -> list[tuple[str, bool, str]]:
    scenes = plan["scenes"]
    texts = [s["narration"] + " " + s["on_screen"] for s in scenes]
    results = check_need(plan, [plan["script"], plan["cta"], plan["proof"], plan["teaser"], *texts])

    roles = [role(s) for s in scenes]
    shape = " ".join(roles)
    ok = bool(re.fullmatch(r"hook promise (?:benefit ){2,3}(?:proof )?cta(?: outro)?", shape))
    results.append(("P-shape", ok, f"scenes run {shape}" + ("" if ok else "; want hook, promise, 2-3 benefit, at most 1 proof, exactly 1 cta, optional outro (each scene name starts with its role)")))

    product = plan["product"].splitlines()[0].strip("[]*` ") if plan["product"] else ""
    named = [s for s, t in zip(scenes, texts) if product and product.lower() in t.lower() and s["start"] <= PROMO_NAME_BY]
    problems = []
    if roles[0] != "hook" or not scenes[0]["on_screen"]:
        problems.append("the first scene must be the hook with an 'On screen:' text")
    if not product:
        problems.append("no '## Product' name in the plan")
    elif not named:
        problems.append(f"{product!r} is not named in a scene starting by {PROMO_NAME_BY:.0f}s")
    results.append(("P-hook", not problems, "; ".join(problems) or f"hook text from 0s, {product} named by {PROMO_NAME_BY:.0f}s"))

    total = sum(s["secs"] for s in scenes)
    msg = f"total {total:.0f}s (limit {MODE_SPECS['promo']['limit']:.0f}s)"
    if not PROMO_TARGET[0] <= total <= PROMO_TARGET[1]:
        msg += f"; warning: outside {PROMO_TARGET[0]}-{PROMO_TARGET[1]}s"
    results.append(("P-time", total <= MODE_SPECS["promo"]["limit"], msg))

    state = teaser_state(plan["teaser"])
    if state == "missing":
        results.append(("P-teaser", False, "no ## Teaser section (write the hook, benefit and CTA lines, or none)"))
    elif state == "lines":
        results.append(check_teaser(plan, product, "hook benefit cta", role, ("hook", "benefit")))
    else:
        results.append(("P-teaser", True, "no teaser (none)"))

    entries = [l.lstrip().lstrip("-*").strip() for l in plan["proof"].splitlines() if l.lstrip().startswith(("-", "*"))]
    if "proof" in roles or entries:
        bad = ["a proof scene has no Proof entry"] if "proof" in roles and not entries else []
        for e in entries:
            if not re.search(r"source:\s*[^\s\[]", e, re.I):
                bad.append(f"no source: {e[:40]!r}")
            if not e.lower().startswith("number") and not re.search(r"permission:\s*yes", e, re.I):
                bad.append(f"no 'permission: yes': {e[:40]!r}")
        results.append(("P-proof", not bad, "proof is sourced and permitted" if not bad else "; ".join(bad)))
    if plan["partner"]:
        results.append(check_partner(plan, texts))
    return results


def check_teaser(plan: dict, product: str, want: str, role_of, naming: tuple[str, ...]) -> tuple[str, bool, str]:
    """P-teaser: the lines name master scenes, run in the order `want` (roles from role_of), total at most TEASER_MAX,
    and a line of a `naming` role says the product (or, for an update, a version)."""
    scenes = plan["scenes"]
    lines = teaser_lines(plan["teaser"])
    by_name = {s["name"].lower(): s for s in scenes}
    picks = [(m.group(1), float(m.group(2)), m.group(3)) for m in lines if m]
    roles = [role_of(by_name.get(n.lower()) or {"name": n}) for n, _, _ in picks]
    bad = ["can't read teaser line (write '- Hook - 3s: <line>')"] if not lines or not all(lines) else []
    shape = " ".join(roles)
    if not bad and shape != want:
        bad.append(f"teaser runs {shape}; want {want}, in that order")
    bad += [f"{n!r} is not a scene of the master" for n, _, _ in picks if n.lower() not in by_name]
    said_lines = [t for (_, _, t), r in zip(picks, roles) if r in naming]
    said = " ".join(said_lines).lower()
    if plan["mode"] == "update":
        if not (product and product.lower() in said) and not any(VERSION.search(t) for t in said_lines):
            bad.append("no hook or change line of the teaser names the product or the version")
    elif product and product.lower() not in said:  # The promo teaser skips the Promise scene, so its hook or benefit line names the product.
        bad.append(f"no hook or benefit line of the teaser names {product!r}")
    total = sum(t for _, t, _ in picks)
    if total > TEASER_MAX:
        bad.append(f"teaser totals {total:.0f}s (limit {TEASER_MAX:.0f}s)")
    return ("P-teaser", not bad, "; ".join(bad) or f"teaser {shape}, {total:.0f}s")


def update_role(scenes: list[dict]):
    """A scene's role in an update teaser: the first scene is the hook, one with a Change counter a change, the last
    non-credit scene "how to get it"."""
    last = body_scenes(scenes)[-1]
    # The last scene is "get" even with a Change counter, so a counter never shadows it.
    return lambda sc: "hook" if sc is scenes[0] else "get" if sc is last else "change" if sc.get("counter") else UNKNOWN_ROLE


def check_partner(plan: dict, texts: list[str]) -> tuple[str, bool, str]:
    scenes = plan["scenes"]
    name = (re.search(r"partner:\s*(.+)", plan["partner"], re.I) or [None, ""])[1].strip("[]*` ")
    bad = []
    for s in scenes:
        if s["source"] == "partner":
            if s["highlight"].lower() not in ("", "none", "-", "n/a"):
                bad.append(f"scene {s['n']}: partner screens stay unaltered, no Highlight ({s['highlight'][:30]!r})")
            if "zoom" in s["transition"].lower():
                bad.append(f"scene {s['n']}: no zoom in a partner scene's Transition")
    card = scenes[-1]["on_screen"]
    if not name:
        bad.append("the Partner section needs 'partner: <name>'")
    elif not re.search(r"trademarks? of", card, re.I) or f"Used with permission from {name}".lower() not in card.lower():
        bad.append(f"the end card needs the trademark line and 'Used with permission from {name}'")
    if name.lower() == "microsoft" and "trademarks of the Microsoft group of companies" not in card:
        bad.append("the end card needs '... trademarks of the Microsoft group of companies.'")
    if re.search(r"not affiliated", " ".join(texts) + plan["script"], re.I):
        bad.append("partner products never carry 'Not affiliated.'")
    claim = re.search(rf"\b(?:{re.escape(name)}\s+(?:solutions\s+)?partner|solutions partner)\b", " ".join(texts) + plan["script"], re.I) if name else None
    if claim and not re.search(r"^[-*\s]*status:\s*[^\s\[]", plan["partner"], re.I | re.M):
        bad.append(f"{claim.group(0)!r} is claimed but the Partner section states no status")
    return ("P-partner", not bad, "; ".join(bad) or "partner screens unaltered, end card has the trademark and permission lines")


def param_numbers(value) -> list[str]:
    """Every figure in Params, normalised like numbers(): strings too ("40%" reaches the screen as text)."""
    if isinstance(value, dict):
        # lat and lon are map coordinates the plan states, not figures; a model's or custom module's file name is not a figure either.
        return [n for k, v in value.items() if k not in ("lat", "lon", "model", "module") for n in param_numbers(v)]
    if isinstance(value, list):
        return [n for v in value for n in param_numbers(v)]
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return sorted(numbers(format(value, "f")))  # "f": 1e-05 is spoken 0.00001
    if isinstance(value, str):
        return sorted(numbers(value))
    return []


COUNTRIES = Path(__file__).resolve().parent.parent / "assets" / "scene3d" / "data" / "ne_110m_admin_0_countries.min.geojson"


def country_codes() -> set[str]:
    """The alpha-3 and alpha-2 codes globe.js can find in the bundled Natural Earth file."""
    features = json.loads(COUNTRIES.read_text(encoding="utf-8"))["features"]
    # Natural Earth writes "-99" for "no code" (N. Cyprus, Somaliland); it names no country.
    return {f["properties"][k] for f in features for k in ("a3", "a2") if str(f["properties"].get(k) or "").isalpha()}


BEATS = ("wrong", "right")


def scenario_problems(plan: dict, composition: Path | None) -> list[str]:
    """The P-params failures of the "Visual: scenario" scenes (references/explainer.md, "Scenario"); prop.py says what exists."""
    problems, beats, sets = [], [], {}  # beats: (scene n, beat, focus) of the scenes whose Params parsed, in order
    own_dir = composition / prop.PROPS if composition else None
    own = sorted(p.name for p in own_dir.iterdir() if p.is_dir()) if own_dir and own_dir.is_dir() else []
    for s in plan["scenes"]:
        if s["visual"] != "scenario":
            continue
        where = f"scene {s['n']}"
        try:
            params = json.loads(s["params"] or "{}")
        except json.JSONDecodeError as e:
            problems.append(f"{where} Params is not JSON ({e.msg})")
            continue
        if not isinstance(params, dict):
            problems.append(f"{where} Params is not a JSON object")
            continue
        mine = []
        who, beat, props, focus = params.get("who"), params.get("beat"), params.get("props"), params.get("focus")
        if beat not in BEATS:
            mine.append(f"beat {beat!r} is not one of {', '.join(BEATS)}")
        if not (isinstance(who, list) and 1 <= len(who) <= 2 and all(isinstance(w, str) and w.strip() for w in who)):
            mine.append(f"who {who!r} must be one or two cast names, the doer first (never more than two people)")
        sets.setdefault(str(params.get("set")), []).append(s["n"])
        try:
            known = prop.load_set(str(params.get("set")))[2]["props"]
        except ValueError as e:
            mine.append(f"set: {e}")
            known = None
        if not (isinstance(props, dict) and props and all(isinstance(v, str) for v in props.values())):
            mine.append('props must be an object of prop: state, like {"monitor": "locked"}')
        else:
            for name, state in props.items() if known is not None else ():
                folder = prop.find(name, composition)
                if folder is None:
                    mine.append(f"prop {name!r} is not in the set's library ({', '.join(known)}) or in the composition's {prop.PROPS}/ folder ({', '.join(own) or 'none'})")
                    continue
                try:
                    states = prop.load(folder)[2]["states"]
                except ValueError as e:
                    mine.append(f"prop {name!r} fails its check: {e}")
                    continue
                if state not in states:
                    mine.append(f"prop {name!r} has no state {state!r} (states: {', '.join(states)})")
            if not isinstance(focus, str) or focus not in props:
                mine.append(f"focus {focus!r} must be one of the scene's props ({', '.join(props)})")
        problems += [f"{where} {m}" for m in mine]
        beats.append((s["n"], beat, focus))
    if len(sets) > 1:  # one set per video, like the one 3D stage
        problems.append("one set per video: the scenario scenes name " + "; ".join(f"{k!r} in scene {', '.join(map(str, v))}" for k, v in sets.items()))
    # A wrong beat is followed by a right beat with the same focus before the next focus or the recap.
    order = [s["n"] for s in plan["scenes"]]
    recap = next((s["n"] for s in plan["scenes"] if "recap" in s["name"].lower()), None)
    for i, (n, beat, focus) in enumerate(beats):
        if beat != "wrong":
            continue
        later = [b for b in beats[i + 1:] if recap is None or order.index(b[0]) < order.index(recap)]
        done = next((b for b in later if b[2] != focus or b[1] == "right"), None)
        if not done or done[2] != focus:
            problems.append(f"scene {n} is a wrong beat on {focus!r} with no right beat on {focus!r} after it before the next focus or the recap; add a right beat with the same focus")
    return problems


def check_params(plan: dict, composition: Path | None = None) -> list[tuple[str, bool, str]]:
    """P-params: a scene3d scene has a known Params.kind or a Params.model, and every number in Params is spoken; a scenario
    scene has a known set, props in states they define, a focus among them, a beat and one or two people (scenario_problems)."""
    scenes = [s for s in plan["scenes"] if s["visual"] == "scene3d"]
    if not scenes and not any(s["visual"] == "scenario" for s in plan["scenes"]):
        return []
    spoken = numbers(plan["script"] + " " + " ".join(s["narration"] for s in plan["scenes"]))
    bad = []
    for s in scenes:
        try:
            params = json.loads(s["params"] or "{}")
        except json.JSONDecodeError as e:
            bad.append(f"scene {s['n']} Params is not JSON ({e.msg})")
            continue
        if not isinstance(params, dict):
            bad.append(f"scene {s['n']} Params is not a JSON object")
            continue
        kind = params.get("kind")
        if not params.get("model") and kind not in SCENE3D_KINDS:
            bad.append(f"scene {s['n']} unknown kind {kind!r} and no model (kinds: {', '.join(SCENE3D_KINDS)})")
        if not params.get("model") and kind == "custom" and not str(params.get("module") or "").endswith(".js"):
            bad.append(f"scene {s['n']} custom kind needs Params.module, the scene's .js file in the composition folder")
        if not params.get("model") and kind == "globe":
            route, country = params.get("route"), params.get("country")
            if not country and not (isinstance(route, list) and len(route) >= 2):
                bad.append(f"scene {s['n']} globe needs Params.country or a Params.route of 2+ places")
            if country and str(country).upper() not in country_codes():
                bad.append(f"scene {s['n']} globe country {country!r} is not an ISO alpha-3 or alpha-2 code in the bundled map")
            for p in route if isinstance(route, list) else []:
                if not (isinstance(p, dict) and all(isinstance(p.get(k), (int, float)) and not isinstance(p.get(k), bool) for k in ("lat", "lon"))):
                    bad.append(f"scene {s['n']} globe route place {p!r} needs {{\"name\", \"lat\", \"lon\"}} with numbers")
        missing = [n for n in param_numbers(params) if n not in spoken]
        if missing:
            bad.append(f"scene {s['n']} Params numbers not in the narration: {', '.join(missing)}")
    bad += scenario_problems(plan, composition)
    return [("P-params", not bad, "Params match the narration" if not bad else "; ".join(bad))]


def parse_chapters(text: str, duration: float) -> list[tuple[str, float]]:
    rows = []
    for line in text.splitlines():
        m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)\s+(.+)", line)
        if m:
            h, mm, ss, title = m.groups()
            rows.append((title.strip(), int(h or 0) * 3600 + int(mm) * 60 + int(ss)))
    if not rows:
        raise SystemExit("no 'MM:SS Title' lines in the chapters file")
    ends = [t for _, t in rows[1:]] + [duration]
    return [(title, end - start) for (title, start), end in zip(rows, ends)]


def check_render(plan: dict, chapters: list[tuple[str, float]]) -> tuple[str, bool, str]:
    mode = gate_mode(plan)
    if mode == "explainer":
        # One chapter per "### " section of the narration script; a script without sections still needs 2-4.
        sections = len(re.findall(r"^### ", plan["script"], re.M))
        ok = len(chapters) == sections if sections else 2 <= len(chapters) <= 4
        return ("P-render", ok, f"{len(chapters)} chapters vs " + (f"{sections} sections in the narration script" if sections else "2-4 sections expected"))
    spec = MODE_SPECS[mode]
    word = rf"^(?:{spec['counter'] or STEP_WORD})\s*\d+"
    steps = [(t, d) for t, d in chapters if re.match(word, t, re.I)]
    planned = max((s["counter"][1] for s in step_scenes(plan)), default=0)
    short = [f"{t!r} {d:.0f}s" for t, d in steps if spec["step"] and d < spec["step"]]
    ok = len(steps) == planned and not short
    msg = f"{len(steps)} rendered steps vs {planned} planned"
    if short:
        msg += "; too short: " + ", ".join(short)
    return ("P-render", ok, msg)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--composition", type=Path, help="the composition folder, where a scenario's own props live (default: composition/ next to the plan)")
    parser.add_argument("--chapters", type=Path, help="chapters.txt of the render")
    parser.add_argument("--video", type=Path, help="the rendered mp4, for the last chapter's length")
    args = parser.parse_args()
    if bool(args.chapters) != bool(args.video):
        raise SystemExit("give --chapters and --video together")

    plan = parse_plan(args.plan.read_text(encoding="utf-8"))
    results = check_plan(plan, args.composition or args.plan.parent / "composition")
    if args.chapters and not plan["errors"]:
        chapters = parse_chapters(args.chapters.read_text(encoding="utf-8"), video_duration(args.video))
        results.append(check_render(plan, chapters))

    for name, ok, msg in results:
        print(f"{name} {'PASS' if ok else 'FAIL'}: {msg}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
