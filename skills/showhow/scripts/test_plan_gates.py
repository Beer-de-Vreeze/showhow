"""Self-check for the plan gates. Run:
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/test_plan_gates.py
"""

import re
from pathlib import Path

from plan_gates import FIELDS, LAYOUTS, SCENE3D_KINDS, VISUALS, check_plan, check_render, has_teaser, parse_chapters, parse_plan

SKILL = Path(__file__).resolve().parent.parent


def scene(n: int, name: str, secs: float, counter: str = "none", action: str = "none", on_screen: str = "", narration: str = "", visual: str = "", params: str = "", layout: str | None = "auto",
          seen: str = "", spoken: str = "") -> str:
    layout = f"L{(n - 1) % 12 + 1}" if layout == "auto" else layout  # varied, one L3 at most, so promo and update plans pass P-layout
    extra = (f"Layout: {layout}\n" if layout else "") + (f"On screen: {on_screen}\n" if on_screen else "") + (f"Narration: {narration}\n" if narration else "") + (f"Spoken: {spoken}\n" if spoken else "") + (f"Visual: {visual}\n" if visual else "") + (f"Params: {params}\n" if params else "") + (f"Seen: {seen}\n" if seen else "")
    return f"### Scene {n} - {name} - {secs}s\nCounter: {counter}\nAction: {action}\nResult: x\n{extra}\n"


def plan(mode: str, scenes: str, preset: str = "clean", source: str = "codebase") -> str:
    return f"# Showhow Plan: t\n\n## Mode\n{mode} - task\n\n## Source\n{source}\n\n## Style\n- Preset: {preset}\n\n## Storyboard\n\n{scenes}## Chapters\n00:00 x\n"


def verdicts(text: str) -> dict:
    return {name: ok for name, ok, _ in check_plan(parse_plan(text)) if name != "P-audio"}  # P-audio has its own cases below


def main() -> None:
    good = plan("howto", scene(1, "Outcome", 4) + scene(2, "Open settings", 8, "Step 1 of 2", "click **Settings**")
                + scene(3, "Save", 7, "Step 2 of 2", "click **Save**") + scene(4, "Now try it", 4))
    assert all(verdicts(good).values()), check_plan(parse_plan(good))

    # The connect-confluence run as it was rendered: bundled actions, a 2s step, ends on a recap.
    bad = plan("howto", scene(1, "Outcome", 10)
               + scene(2, "Account", 5, "Step 2 of 10", "click **Profile picture**, then **Manage account**")
               + scene(3, "Token", 2, "Step 4 of 10", "click **Create API token**")
               + scene(4, "Recap", 9))
    v = verdicts(bad)
    assert not v["P-steps"] and not v["P-action"] and not v["P-time"] and not v["P-end"], v

    # A step may span two scenes (same counter); its time adds up.
    split = plan("howto", scene(1, "Outcome", 4) + scene(2, "Point", 3, "Step 1 of 1", "click **New**")
                 + scene(3, "Result", 3.5, "Step 1 of 1") + scene(4, "Now try it", 4))
    assert all(verdicts(split).values()), check_plan(parse_plan(split))

    # quick-tip: no counter (SKILL.md), its actions are the steps, 5s each, ends on the result.
    tip = plan("howto", scene(1, "Tip", 5, "none", "press **Ctrl+K**") + scene(2, "Result", 3), preset="quick-tip")
    assert parse_plan(tip)["style"] == "quick-tip" and all(verdicts(tip).values()), check_plan(parse_plan(tip))

    # update: 2-5 changes of 10s+, counters written "1 of 2" or "Change 1 of 2".
    upd = plan("update", scene(1, "Hook", 4) + scene(2, "Search", 12, "Change 1 of 2", "type \"invoice\"")
               + scene(3, "Export", 6, "2 of 2", "click **Export**") + scene(4, "Get it", 4), preset="release")
    assert verdicts(upd) == {"P-steps": True, "P-action": True, "P-time": False, "P-layout": True}, verdicts(upd)

    # A credits outro after "Now try it" is fine.
    outro = plan("howto", scene(1, "Outcome", 4) + scene(2, "Save", 7, "Step 1 of 1", "click **Save**")
                 + scene(3, "Now try it", 4) + scene(4, "Outro", 3))
    assert verdicts(outro)["P-end"], check_plan(parse_plan(outro))
    # general is no longer a mode (#42): the failure names the replacement.
    gone = plan("general", scene(1, "Outcome", 4) + scene(2, "Open", 8, "Step 1 of 1", "click **Open**") + scene(3, "Now try it", 4))
    name, ok, msg = check_plan(parse_plan(gone))[0]
    assert name == "P-parse" and not ok and "--mode howto --source general" in msg, msg
    # A former general task, rewritten as howto + Source general, passes the step gates.
    former = plan("howto", scene(1, "Outcome", 4) + scene(2, "Wire", 8, "Step 1 of 2", "press **Start**")
                  + scene(3, "Motor", 8, "Step 2 of 2", "press **Stop**") + scene(4, "Now try it", 4), source="general")
    assert all(verdicts(former).values()), check_plan(parse_plan(former))
    # No topic branch: a howto with no action scenes fails P-steps, whatever its source.
    topic = plan("howto", scene(1, "Outcome", 4) + scene(2, "Wire", 9) + scene(3, "Motor", 9) + scene(4, "Recap", 5), source="general")
    assert not verdicts(topic)["P-steps"], check_plan(parse_plan(topic))
    # "Point 2 of 5" is no longer a readable counter.
    pt = plan("howto", scene(1, "Outcome", 4) + scene(2, "Wire", 9, "Point 2 of 5", "press **Go**"), source="general")
    name, ok, msg = check_plan(parse_plan(pt))[0]
    assert name == "P-parse" and not ok and "Counter" in msg, msg
    # quick-tip howto with Source general keeps the quick-tip limits (5s steps, 60s limit).
    gtip = plan("howto", scene(1, "Tip", 5, "none", "press **Ctrl+K**") + scene(2, "Result", 3), preset="quick-tip", source="general")
    assert all(verdicts(gtip).values()), check_plan(parse_plan(gtip))
    long_tip = plan("howto", scene(1, "Tip", 70, "none", "press **Ctrl+K**") + scene(2, "Result", 3), preset="quick-tip", source="general")
    assert not verdicts(long_tip)["P-time"], check_plan(parse_plan(long_tip))

    # Rendered chapters: the real connect-confluence chapters.txt (84.5s video).
    chapters = parse_chapters(
        "00:00 Connect Confluence to AI Workbench\n00:10 Step 1: Log in to Confluence\n00:17 Step 2: Profile picture, Manage account\n"
        "00:22 Step 3: Security, Create and manage API tokens\n00:27 Step 4: Create API token\n00:29 Step 5: Name, expiry date, Create\n"
        "00:35 Step 6: Copy to clipboard\n00:40 Step 7: Settings, Connections & tools, MCP Servers\n"
        "00:48 Step 8: Atlassian Confluence (UVX), Configure my settings\n00:54 Step 9: Confluence email as username, token, save\n"
        "01:06 Step 10: Enabled for me, Connect\n01:11 Result: Connected\n01:15 Recap\n", 84.5)
    assert chapters[4] == ("Step 4: Create API token", 2) and abs(chapters[-1][1] - 9.5) < 1e-9, chapters
    name, ok, msg = check_render(parse_plan(good), chapters)
    assert name == "P-render" and not ok and "10 rendered steps vs 2 planned" in msg and "'Step 4: Create API token' 2s" in msg, msg

    # A Dutch howto: Counter "Stap 1 van 2" reads, and P-render counts "Stap N" chapters (Dutch howto run, 2026-11-30).
    nl = good.replace("Step 1 of 2", "Stap 1 van 2").replace("Step 2 of 2", "Stap 2 van 2")
    assert [s["counter"] for s in parse_plan(nl)["scenes"]] == [None, (1, 2), (2, 2), None], parse_plan(nl)["errors"]
    name, ok, msg = check_render(parse_plan(nl), parse_chapters("00:00 Licenties vinden\n00:04 Stap 1: Instellingen\n00:12 Stap 2: Opslaan\n00:19 Probeer het nu\n", 23))
    assert ok and "2 rendered steps vs 2 planned" in msg, msg
    upd = plan("update", scene(1, "Hook", 4) + scene(2, "Export", 12, "Wijziging 1 van 2") + scene(3, "Import", 12, "Wijziging 2 van 2") + scene(4, "Ophalen", 4))
    assert check_render(parse_plan(upd), parse_chapters("00:00 Nieuw\n00:04 Wijziging 1: Export\n00:16 Wijziging 2: Import\n00:28 Ophalen\n", 32))[1]

    # P-described: on-screen numbers and bold labels must be spoken in the same scene (WCAG 1.2.5).
    spoken = plan("howto", scene(1, "Outcome", 4, on_screen="**Export**, 40×", narration="click **Export** to speed it up 40 times"))
    assert verdicts(spoken)["P-described"], check_plan(parse_plan(spoken))
    silent = plan("howto", scene(1, "Outcome", 4) + scene(2, "Heat", 5, on_screen="1,700 °C", narration="it gets very hot"))
    name, ok, msg = [r for r in check_plan(parse_plan(silent)) if r[0] == "P-described"][0]
    assert not ok and "scene 2" in msg and "1700" in msg, msg
    # The outro credit line (step-3-compose.md, "Credit line") is a licence notice, not a fact to narrate.
    credit = plan("howto", scene(1, "Outcome", 4) + scene(2, "Outro credits", 3, on_screen="Music: Sascha Ende (ende.app), CC BY 4.0"))
    assert verdicts(credit)["P-described"], check_plan(parse_plan(credit))
    # Backwards compatibility: no On screen: field means nothing to check (existing plans above).
    assert "P-described" not in verdicts(good)

    # explainer: one visual per voiced scene, no counters, a recap at the end, 180s limit.
    def expl(secs: float = 18, **over) -> str:
        sc = [("Outcome", "card"), ("Name the parts", "photo"), ("Air in", "flow"), ("Thrust", "chart"), ("Recap", "card")]
        # The outcome scene carries its claim on screen (P-opening, spec #82).
        return plan("explainer", "".join(scene(i, n, secs, narration=over.get(n, f"Line {i}."), visual=over.get("v" + n, v),
                                               on_screen=over.get(n + "_on", "Jet engines" if n == "Outcome" else ""))
                                         for i, (n, v) in enumerate(sc, 1)) + over.get("tail", ""), preset="friendly")
    good_e = expl()
    assert all(verdicts(good_e).values()) and "P-steps" not in verdicts(good_e), check_plan(parse_plan(good_e))
    assert not verdicts(expl(Thrust="It started in [NEED: launch year]."))["P-need"]
    assert not verdicts(expl(vThrust=""))["P-visual"]
    # Two visuals in one voiced scene (spec #14 Testing Decisions), in each spelling the splitter accepts.
    for two in ("flow, chart", "flow / chart", "flow and chart"):
        name, ok, msg = [r for r in check_plan(parse_plan(expl(vThrust=two))) if r[0] == "P-visual"][0]
        assert not ok and "scene 4 has 2 Visual" in msg, (two, msg)
    name, ok, msg = [r for r in check_plan(parse_plan(expl(vThrust="hologram"))) if r[0] == "P-visual"][0]
    assert not ok and "hologram" in msg, msg
    assert not verdicts(expl(38))["P-time"]
    name, ok, msg = [r for r in check_plan(parse_plan(expl(30))) if r[0] == "P-time"][0]
    assert ok and "outside 60-120s" in msg, msg
    assert not verdicts(expl().replace("Recap", "Wrap-up"))["P-end"]
    assert verdicts(expl() + scene(6, "Outro", 3))["P-end"]
    # The template's empty "Narration:" on a silent outro must not swallow the next line as narration.
    silent = expl() + "### Scene 6 - Outro - 3s\nNarration:\nOn screen: The end\nAudio: music\n\n"
    assert parse_plan(silent)["scenes"][-1]["narration"] == "" and verdicts(silent)["P-visual"], check_plan(parse_plan(silent))

    # P-render in explainer mode: one chapter per "### " section of the narration script (spec #14 "chapters per
    # section"); with no sections in the script, 2-4 chapters (references/explainer.md).
    sectioned = parse_plan(expl() + "## Narration script\n\n### Parts\nLine 1.\n\n### Ratio\nLine 2.\n\n### Trade\nLine 3.\n")
    three = parse_chapters("00:00 Parts\n00:20 Ratio\n00:50 Trade\n", 90)
    assert check_render(sectioned, three)[1], check_render(sectioned, three)
    name, ok, msg = check_render(sectioned, three[:2])
    assert not ok and "2 chapters" in msg and "3 sections" in msg, msg
    assert not check_render(parse_plan(expl()), parse_chapters("00:00 All of it\n", 90))[1]
    assert check_render(parse_plan(expl()), three)[1]

    # 2D motion styles: stroke-reveal is a known visual; parallax is for the first scene only.
    assert verdicts(expl(vThrust="stroke-reveal"))["P-visual"]
    for style in ("kinetic-type", "data-anim", "morph", "flat-scene"):
        assert verdicts(expl(vThrust=style))["P-visual"], style
    name, ok, msg = [r for r in check_plan(parse_plan(expl(vThrust="parallax"))) if r[0] == "P-visual"][0]
    assert not ok and "scene 4" in msg and "parallax" in msg, msg
    assert verdicts(expl(vOutcome="parallax"))["P-visual"]

    # scene3d: every number in Params is spoken (spec #14); Params.kind is known or a model replaces it.
    def s3d(params: str) -> str:
        return expl(Thrust="The compressor has 12 stages.", vThrust="scene3d").replace(
            "Visual: scene3d\n", f"Visual: scene3d\nParams: {params}\n")
    assert all(verdicts(s3d('{"kind": "machine", "stages": 12}')).values()), check_plan(parse_plan(s3d('{"kind": "machine", "stages": 12}')))
    name, ok, msg = [r for r in check_plan(parse_plan(s3d('{"kind": "machine", "stages": 14}'))) if r[0] == "P-params"][0]
    assert not ok and "14" in msg, msg
    name, ok, msg = [r for r in check_plan(parse_plan(s3d('{"kind": "volcano"}'))) if r[0] == "P-params"][0]
    assert not ok and "volcano" in msg, msg

    # Numbers written as strings are checked too ("40%" and "2,500" reach the screen through hero-number), signs and
    # float spelling match the narration's, and a model file name's digits are not figures.
    def said(narration: str, params: str) -> tuple[bool, str]:
        text = expl(Thrust=narration, vThrust="scene3d").replace("Visual: scene3d\n", f"Visual: scene3d\nParams: {params}\n")
        return [r for r in check_plan(parse_plan(text)) if r[0] == "P-params"][0][1:]
    ok, msg = said("Most of it is lost.", '{"kind": "hero-number", "value": "40%"}')
    assert not ok and "40" in msg, msg
    assert not said("It is very old.", '{"kind": "hero-number", "value": "2,500"}')[0]
    assert said("Over 2,500 years old.", '{"kind": "hero-number", "value": "2,500"}')[0]
    assert said("It runs at -40 degrees.", '{"kind": "hero-number", "value": -40}')[0]
    assert said("It runs at -40 degrees.", '{"kind": "hero-number", "value": "-40°C"}')[0]
    assert said("It costs 2.5 euros.", '{"kind": "hero-number", "value": 2.50}')[0]
    assert said("It costs 2.50 euros.", '{"kind": "hero-number", "value": 2.5}')[0]
    assert said("A gap of 0.00001 metres.", '{"kind": "hero-number", "value": 1e-05}')[0]
    assert said("A gearbox.", '{"model": "gear-v2.glb"}')[0]

    # custom kind (spec #59): a one-off module on the scaffold; the every-number-spoken rule still holds, the module's file name is no figure.
    assert said("The helix turns once every 10 base pairs.", '{"kind": "custom", "module": "helix2.js", "pairs": 10}')[0]
    ok, msg = said("The helix turns once every 10 base pairs.", '{"kind": "custom", "module": "helix2.js", "pairs": 10, "turns": 47}')
    assert not ok and "47" in msg and "10" not in msg, msg
    ok, msg = said("A helix.", '{"kind": "custom"}')
    assert not ok and "module" in msg, msg

    # globe kind needs a country or a route of 2+ places (spec #14); route coordinates are not narration numbers.
    def p_params(params: str) -> tuple[bool, str]:
        return [r for r in check_plan(parse_plan(s3d(params))) if r[0] == "P-params"][0][1:]
    ok, msg = p_params('{"kind": "globe", "route": []}')
    assert not ok and "globe" in msg, msg
    assert p_params('{"kind": "globe", "country": "BRA"}')[0]
    assert p_params('{"kind": "globe", "route": [{"name": "A", "lat": 37.39, "lon": -5.98}, {"name": "B", "lat": -22.91, "lon": -43.17}]}')[0]
    assert not p_params('{"kind": "globe", "route": [{"name": "A", "lat": 1, "lon": 2}]}')[0]
    # The spec's plain-name route shape can't be drawn (globe.js needs coordinates): it fails, naming the place.
    ok, msg = p_params('{"kind": "globe", "route": ["Seville", "Rio de Janeiro"]}')
    assert not ok and "Seville" in msg and "lat" in msg, msg
    assert not p_params('{"kind": "globe", "route": [{"name": "A", "lat": "37", "lon": -5.98}, {"name": "B", "lat": -22.91, "lon": -43.17}]}')[0]
    # An unknown country code fails at plan time, not as a broken render; alpha-2 codes and any case are fine.
    ok, msg = p_params('{"kind": "globe", "country": "XYZ"}')
    assert not ok and "XYZ" in msg, msg
    assert p_params('{"kind": "globe", "country": "gr"}')[0]
    # Natural Earth's "-99" (no code) is not a country: it would highlight whichever unnamed shape carries it.
    ok, msg = said("Region 99.", '{"kind": "globe", "country": "-99"}')
    assert not ok and "is not an ISO" in msg, msg

    # scenario (spec #74, ticket #78): the Params checks sit in P-params; the library is whatever prop.py loads, plus the
    # composition's own props/<name>/ folder. The office set ships 12 props; these tests use desk, monitor (unlocked, locked)
    # and sticky-note, and "stapler" stands for a prop no library has.
    def sp(beat="wrong", focus="sticky-note", set_="office", who='["Ana", "Ben"]', props='{"desk": "default", "monitor": "unlocked", "sticky-note": "default"}') -> str:
        return f'{{"set": "{set_}", "beat": "{beat}", "who": {who}, "props": {props}, "focus": "{focus}"}}'

    def scn(*params: str, last: str = "Recap") -> str:
        names = [("Outcome", "card", "")] + [(f"Point {i}", "scenario", p) for i, p in enumerate(params, 1)] + [(last, "card", "")]
        # each scenario scene says what is seen and names its focus prop (P-described, spec #86)
        return plan("explainer", "".join(scene(i, n, 18, narration=f"Line {i}, the note and the monitor.", visual=v, params=p, on_screen="Clean desks" if i == 1 else "",
                                               seen="Ana leaves a note on the monitor." if v == "scenario" else "")
                                         for i, (n, v, p) in enumerate(names, 1)), preset="friendly")

    def p_scn(text: str, comp: Path | None = None) -> tuple[bool, str]:
        return [r for r in check_plan(parse_plan(text), comp) if r[0] == "P-params"][0][1:]

    def bad_scn(params: str, *needles: str, comp: Path | None = None) -> None:
        ok, msg = p_scn(scn(params, sp("right")), comp)
        assert not ok and "scene 2" in msg and all(n in msg for n in needles), (needles, msg)

    assert "scenario" in VISUALS
    pair = (sp("wrong"), sp("right"))
    assert all(verdicts(scn(*pair)).values()), check_plan(parse_plan(scn(*pair)))
    bad_scn(sp(set_="warehouse"), "warehouse", "office")
    bad_scn(sp(props='{"stapler": "default"}', focus="stapler"), "stapler", "desk", "monitor", "sticky-note")
    bad_scn(sp(props='{"monitor": "asleep"}', focus="monitor"), "asleep", "unlocked", "locked")
    bad_scn(sp(focus="phone"), "phone", "focus")
    bad_scn(sp(beat="maybe"), "maybe", "wrong", "right")
    bad_scn(sp(who='["Ana", "Ben", "Cy"]'), "who", "two")
    bad_scn("{}", "set")  # a scenario with no Params names what is missing
    # wrong JSON types are named failures, not crashes: a list focus, a number state, a list set
    bad_scn(sp().replace('"focus": "sticky-note"', '"focus": ["sticky-note"]'), "focus")
    bad_scn(sp(props='{"sticky-note": 3}'), "props")
    bad_scn(sp().replace('"set": "office"', '"set": ["office"]'), "set")
    # a set name never leaves the sets folder: "../sets/office" would find the office set by a path
    bad_scn(sp(set_="../sets/office"), "../sets/office", "office")
    # one set per video: scenario scenes naming different sets fail, naming the scenes
    ok, msg = p_scn(scn(sp("wrong"), sp("right", set_="warehouse")))
    assert not ok and "one set per video" in msg and "scene 2" in msg and "scene 3" in msg, msg
    ok, msg = p_scn(scn(sp("wrong"), last="Recap"))  # a wrong beat straight into the recap
    assert not ok and "scene 2" in msg and "right" in msg, msg
    ok, msg = p_scn(scn(sp("wrong", "sticky-note"), sp("right", "monitor")))
    assert not ok and "scene 2" in msg and "sticky-note" in msg, msg
    assert p_scn(scn(sp("wrong", "sticky-note"), sp("right", "sticky-note"), sp("wrong", "monitor"), sp("right", "monitor")))[0]

    # A prop the library lacks is written for this video: composition/props/<name>/, and it must pass the prop check.
    import tempfile
    from prop import write
    stapler = '<svg viewBox="0 0 100 60"><g id="state-default"><rect x="0" y="20" width="100" height="30" style="fill:var(--ink)"/></g><g id="shadow"><ellipse cx="50" cy="55" rx="45" ry="4" style="fill:var(--muted)"/></g></svg>'
    meta = {"states": ["default"], "anchors": {"rest": [50, 55]}, "source": "test", "licence": "CC0 1.0"}
    with tempfile.TemporaryDirectory() as t:
        comp = Path(t)
        own = sp(props='{"desk": "default", "stapler": "default"}', focus="stapler")
        right = own.replace('"wrong"', '"right"')
        assert not p_scn(scn(own, right), comp)[0]  # nothing in the composition yet
        write(comp / "props", "stapler", stapler, meta)
        assert p_scn(scn(own, right), comp)[0]
        (comp / "props" / "stapler" / "prop.svg").write_text(stapler.replace("var(--ink)", "#ff0000"), encoding="utf-8")
        ok, msg = p_scn(scn(own, right), comp)
        assert not ok and "scene 2" in msg and "stapler" in msg and "#ff0000" in msg, msg

    # Explainer script rules (spec #82): a drafted script opens on a short claim, never runs three instructions in a row,
    # keeps the banned words out; any explainer with a behaviour topic shows somebody acting and is not mostly text.
    def gate(text: str, name: str) -> tuple[bool, str]:
        return next((ok, msg) for n, ok, msg in check_plan(parse_plan(text)) if n == name)

    def source(text: str, how: str = "drafted") -> str:
        return text.replace("## Storyboard", f"## Script source\n{how}\n\n## Storyboard")
    ten = "Put two axolotls together and one may bite the other."  # 10 words (docs/research/explainer-story.md)
    fourteen = "A clean desk and a locked screen keep private information from the wrong eyes."  # the clean desk opening
    assert gate(source(expl(Outcome=ten, Outcome_on="Axolotls bite each other.")), "P-opening")[0]
    ok, msg = gate(source(expl(Outcome=fourteen)), "P-opening")
    assert not ok and "scene 1" in msg and "14 words" in msg and "12" in msg and fourteen in msg, msg
    ok, msg = gate(source(expl(Outcome="This is how to keep an axolotl healthy.")), "P-opening")
    assert not ok and "scene 1" in msg and "'This is how to'" in msg, msg
    ok, msg = gate(source(expl(Outcome=ten, Outcome_on="")), "P-opening")
    assert not ok and "scene 1" in msg and "On screen" in msg, msg
    ok, msg = gate(source(expl(Outcome=ten, Outcome_on="Two axolotls in one tank may bite each other")), "P-opening")
    assert not ok and "9 words" in msg and "8" in msg, msg
    pasted = source(expl(Outcome=fourteen, Outcome_on=""), "pasted")
    assert all(verdicts(pasted).values()) and "P-opening" not in verdicts(pasted), check_plan(parse_plan(pasted))

    def points(a: str, b: str, c: str) -> str:
        return source(expl(**{"Name the parts": a, "Air in": b, "Thrust": c}))
    ok, msg = gate(points("Keep the water cool.", "Feed them twice a week.", "Clean the tank every week."), "P-imperatives")
    assert not ok and "scenes 2, 3, 4" in msg and "Clean the tank every week." in msg, msg
    assert gate(points("Keep the water cool.", "Feed them twice a week.", "Hungry axolotls bite, because legs look like food."), "P-imperatives")[0]
    # A leading clause before the verb still makes an instruction; a sentence the gate can't classify is not one.
    assert not gate(points("At the end of the day, clear your desk.", "Lock your screen.", "Never keep a written password near your device."), "P-imperatives")[0]
    assert gate(points("Papers left on your desk can be read.", "Lock your screen.", "Never keep a written password near your device."), "P-imperatives")[0]
    ok, msg = gate(source(expl(Thrust="It gives seamless thrust.")), "P-words")
    assert not ok and "scene 4" in msg and "seamless" in msg, msg

    FIVE = ["Keep the water cool.", "Feed them twice a week.", "Clean the tank every week.", "Lock the lid at night.", "Check the filter daily."]

    def body(visuals: tuple, params: tuple = ("",) * 5, cast: str = "") -> str:
        rows = ([("Outcome", "photo", ten, "")] + [(f"Point {i}", v, line, p) for i, (v, line, p) in enumerate(zip(visuals, FIVE, params), 1)]
                + [("Recap", "card", "Cool water keeps two axolotls whole.", "")])
        text = plan("explainer", "".join(scene(i, n, 10, narration=line, visual=v, params=p, on_screen="Axolotls bite" if i == 1 else "")
                                         for i, (n, v, line, p) in enumerate(rows, 1)), preset="friendly")
        return source(text).replace("## Storyboard", (f"## Cast\n{cast}\n\n" if cast else "") + "## Storyboard")
    ok, msg = gate(body(("flow",) * 5), "P-actor")
    assert not ok and "5 of 5" in msg and "scenario" in msg and "no-cast" in msg, msg
    assert gate(body(("flow",) * 5, cast="no-cast"), "P-actor")[0]
    acted = body(("scenario", "scenario", "flow", "flow", "flow"), (sp("wrong"), sp("right"), "", "", ""))
    assert gate(acted, "P-actor")[0] and gate(acted, "P-params")[0], check_plan(parse_plan(acted))
    ok, msg = gate(body(("card", "card", "card", "flow")), "P-text")
    assert not ok and "scenes 2, 3, 4" in msg and "3 of 4" in msg, msg
    assert gate(body(("card", "kinetic-type", "flow", "photo")), "P-text")[0]
    # P-picture warns and passes: a text-only outcome or recap, with the split frame named when the plan has a cast (spec #94).
    ok, msg = gate(expl(), "P-picture")
    assert ok and "warning" in msg and "scene 1 (Outcome, card) and scene 5 (Recap, card) are text only" in msg and "picture of the subject" in msg, msg
    ok, msg = gate(expl(vOutcome="kinetic-type", vRecap="flat-scene"), "P-picture")
    assert ok and "scene 1 (Outcome, kinetic-type) is text only" in msg and "scene 5" not in msg, msg
    assert "warning" not in gate(expl(vOutcome="flat-scene", vRecap="flat-scene"), "P-picture")[1]
    ok, msg = gate(acted, "P-picture")
    assert ok and "scene 7 (Recap, card) is text only" in msg and "split frame" in msg, msg
    pasted_text = expl().replace("## Storyboard", "## Script source\npasted\n\n## Storyboard")
    assert "warning" in gate(pasted_text, "P-picture")[1] and "P-opening" not in verdicts(pasted_text)  # a pasted script too
    assert "split frame" not in gate(acted.replace("## Storyboard", "## Cast\nno-cast\n\n## Storyboard"), "P-picture")[1]

    # Warnings print and pass: an instruction with no reason near it, and a recap that does not answer the opening.
    ok, msg = gate(source(expl(**{"Air in": "Keep the water cool."})), "P-reason")
    assert ok and "warning" in msg and "scene 3" in msg, msg
    assert "warning" not in gate(source(expl(**{"Air in": "Keep the water cool.", "Thrust": "Warm water stresses them, which means more bites."})), "P-reason")[1]
    ok, msg = gate(source(expl(Outcome=ten, Recap="Cool water keeps them calm.")), "P-callback")
    assert ok and "warning" in msg and "scene 5" in msg, msg
    assert "warning" not in gate(source(expl(Outcome=ten, Recap="Same size, cool water: that is how two axolotls stay whole.")), "P-callback")[1]
    assert all(verdicts(source(expl(Outcome=ten, Recap="Cool water keeps them calm."))).values())

    # Fix pass (review of #82): each input below was a wrong verdict.
    # 1, 2: a comma only opens a leading clause after a clause opener; a verb that also starts a noun phrase needs an object.
    for plain in ("Axolotls need cool water, clean sand and live food.", "Clean desks stop leaks.", "Clear rules help everyone.",
                  "Store-bought food is fine.", "Lock screens are common.", "Press coverage was wide."):
        ok, msg = gate(points(plain, "Lock your screen.", "Never keep a written password near your device."), "P-imperatives")
        assert ok, (plain, msg)
    for order in ("Clear your desk.", "Lock your screen every time you leave.", "In winter, feed them less."):
        assert not gate(points(order, "Lock your screen.", "Never keep a written password near your device."), "P-imperatives")[0], order
    # 3: a drafted explainer bans only the words with no literal use; hype keeps the full list and its endings.
    assert gate(source(expl(Thrust="An unlocked screen, a powerful magnet and a supercharger.")), "P-words")[0]
    ok, msg = gate(source(expl(Thrust="It works seamlessly.")), "P-words")
    assert not ok and "seamlessly" in msg, msg
    hyped = plan("howto", scene(1, "Outcome", 4) + scene(2, "Save", 7, "Step 1 of 1", "click **Save**", narration="Click Save to unlock your inbox.")
                 + scene(3, "Now try it", 4), preset="hype")
    ok, msg = gate(hyped, "P-words")
    assert not ok and "unlock" in msg, msg
    # 4: the Script source heading in any case, and a value that starts with pasted, is pasted; absent fails closed.
    for heading, value in (("Script Source", "pasted."), ("script source", "pasted (the user's text)")):
        text = expl(Outcome=fourteen).replace("## Storyboard", f"## {heading}\n{value}\n\n## Storyboard")
        assert "P-opening" not in verdicts(text), (heading, value)
    ok, msg = gate(expl(Outcome=fourteen), "P-opening")
    assert not ok and "script source is not `pasted`" in msg, msg
    # 5: no-cast with a note, heading in any case.
    assert gate(body(("flow",) * 5, cast="no-cast (the user gave --no-cast)"), "P-actor")[0]
    assert gate(body(("flow",) * 5).replace("## Storyboard", "## CAST\nno-cast\n\n## Storyboard"), "P-actor")[0]
    # 6: openers match whole words at the start, after quotes or markdown; "Welcome" only as a greeting.
    for fine in ("Welcome mats tell burglars who is away.", "Today weather decides the harvest."):
        assert gate(source(expl(Outcome=fine)), "P-opening")[0], fine
    for opener in ('"This is how to keep axolotls."', "> In this video you see axolotls.", "Welcome, axolotl keepers.", "Welcome to the tank.", "Welcome."):
        ok, msg = gate(source(expl(Outcome=opener)), "P-opening")
        assert not ok and "topic label" in msg, (opener, msg)
    # 7: the outcome is the first body scene; with no narration only its On screen text is checked.
    ok, msg = gate(source(expl(Outcome="", Recap=fourteen)), "P-opening")
    assert ok and "scene 1" in msg and "no narration" in msg, msg
    # 8: a spaced hyphen is no word.
    ok, msg = gate(source(expl(Outcome="Your desk - yes, yours - tells strangers more than you think.")), "P-opening")
    assert ok and "10 words" in msg, msg
    # 9: an abbreviation does not end the sentence.
    ok, msg = gate(source(expl(Outcome="Pets, e.g. axolotls, bite each other when kept in tanks that are too small.")), "P-opening")
    assert not ok and "14 words" in msg, msg
    # 10: P-actor's failure names the scenes and quotes the instructions it counted.
    ok, msg = gate(body(("flow",) * 5), "P-actor")
    assert not ok and "scenes 2, 3, 4, 5, 6" in msg and "'Keep the water cool.'" in msg, msg
    # 11: the docs' worked example passes every new gate with no warning, once its facts are sourced.
    example = re.search(r"```\n(### Scene 1 .*?)```", (SKILL / "references" / "explainer.md").read_text(encoding="utf-8"), re.S).group(1)
    worked = source(plan("explainer", re.sub(r"\s*\[NEED[^\]]*\]", "", example) + "\n", preset="friendly"))
    for name in ("P-opening", "P-imperatives", "P-reason", "P-callback", "P-actor", "P-text", "P-words"):
        ok, msg = gate(worked, name)
        assert ok and "warning" not in msg, (name, msg)

    # What is seen, and spoken (spec #86): a scenario scene says what is seen (Seen:), and its label lines and its focus
    # prop are spoken in its narration (P-described).
    LINE = "Anyone passing can read it"

    def label(on_screen: str, narration: str, focus: str = "sticky-note", seen: str = "The passer-by stops and reads the note on the monitor.",
              spoken: str = "", visual: str = "scenario") -> tuple[bool, str]:
        props = '{"desk": "default", "monitor": "unlocked", "sticky-note": "default"}'
        text = plan("explainer", scene(1, "Outcome", 18, narration="Desks talk.", visual="card", on_screen="Desks talk")
                    + scene(2, "Note, wrong", 18, narration=narration, spoken=spoken, visual=visual, on_screen=on_screen, seen=seen,
                            params=sp("wrong", focus, props=props) if visual == "scenario" else "")
                    + scene(3, "Note, right", 18, narration=f"The {focus.replace('-', ' ')}, the sticky note and the monitor are safe.", visual="scenario", params=sp("right", focus, props=props),
                            seen="Ana puts the note away and locks the monitor.")
                    + scene(4, "Recap", 18, narration="Desks talk.", visual="card"), preset="friendly")
        return gate(text, "P-described")
    ok, msg = label(LINE, "The note stays up. Anyone passing can read what is on it.", seen="")
    assert not ok and "scene 2" in msg and "Seen:" in msg, msg
    assert label(LINE, "The note stays up. Anyone passing can read what is on it.")[0]
    ok, msg = label(LINE, "The note stays up. People nearby see everything.")
    assert not ok and "scene 2" in msg and repr(LINE) in msg and "anyone, passing, read" in msg, msg
    assert label(f"Wrong; {LINE}", "The note stays up. Anyone passing can read what is on it.")[0]  # "Wrong" and "Right" are never spoken
    assert label("Right", "The note goes away.")[0]
    assert label(LINE, "The sticky note stays up. Anyone passing can read it.")[0]
    assert label(LINE, "The note stays up. Anyone passing can read it.")[0]
    ok, msg = label(LINE, "It stays up. Anyone passing can read it.")
    assert not ok and "scene 2" in msg and "sticky-note" in msg, msg
    # a scene that is not a scenario keeps the old rule: only numbers and bold labels must be spoken
    assert label(LINE, "People nearby see everything.", seen="", visual="photo")[0]
    # Label and narration pairs a reasonable author calls spoken (the review attack on the rule): contractions, plurals,
    # hyphens, punctuation, bold, quotes, two lines, a Spoken: line. Each narration names the note, the focus.
    for line, said in (("Don't leave it unlocked", "Do not leave the note unlocked."), ("Doesn't lock itself", "The note does not lock itself."),
                       ("Someone's password", "Someone's password is on the note."), ("Passwords on notes", "A password on a note."),
                       ("Boxes of policies", "A box of policy notes."), ("Log-in details", "Your login details are on the note."),
                       ("E-mail it", "Email the note."), ("Lock it, even briefly!", "Lock it even briefly, note or not."),
                       ("**Windows + L**", "Press **Windows + L** before the note goes up."), ("“Just a minute” is enough", "Even just a minute is enough for the note."),
                       ("Unlocked screen\nAnyone passing can read it", "An unlocked screen and a note: anyone passing can read it."),
                       ("It’s readable", "The note is readable."), ("Re-lock it", "Relock the note drawer."),
                       ("Twenty-four hours", "The note stays up twenty four hours."), ("Wrong: password on a note", "A password on a note."),
                       # fix pass A3: inflection, digits and number words, accents
                       ("Screen locked", "Lock the screen and the note."), ("Reading the note", "Anyone can read the note."),
                       ("Three notes", "There are 3 notes."), ("Step 3", "Step three: the note."), ("Locks in 5 seconds", "The note locks in five seconds."),
                       ("Café note", "The cafe note."), ("Stopped", "The note stopped them."), ("Making copies", "Make copies of the note."),
                       # fix pass A4: the beat word before a separator is the icon's word
                       ("Wrong - share it", "Share the note."), ("Right: share", "Share the note."), ("Right, share", "Share the note.")):
        assert label(line, said)[0], (line, said, label(line, said))
    ok, msg = label("**Windows + L**", "Press **Windows + L** before the note goes up.", spoken="Press Windows and L before the note goes up.")
    assert ok, msg  # the voice reads Spoken:, the captions keep the bold label
    # still literal: a paraphrase, a label word the narration leaves out after "Wrong:", irregular forms
    ok, msg = label("Wrong: password on a note", "A password on the screen, near the note.")
    assert ok, msg
    ok, msg = label("Wrong: password on a sticky note", "A password on the note.")
    assert not ok and "say sticky" in msg, msg
    ok, msg = label("Unlocked screen", "An unlocked monitor and a note.")
    assert not ok and "say screen" in msg, msg
    ok, msg = label("Papers left out", "Leave papers out by the note.")
    assert not ok and "say left" in msg, msg
    # fix pass A1: the bold-label and number rule of every scene still holds in a scenario scene, the word rule on top
    ok, msg = label("**PIN** on the note", "Your code is on the note.")
    assert not ok and "'PIN'" in msg, msg
    ok, msg = label("**Lock screen**", "The screen does not lock, the note stays.")
    assert not ok and "'Lock screen'" in msg, msg
    ok, msg = label("**Windows + L**", "Press Windows and L before the note goes up.")
    assert not ok and "'Windows + L'" in msg, msg
    # fix pass A2: short words and words like "before" carry meaning; only the label stop list is exempt
    for line, missing in (("Log out", "log, out"), ("Sign out", "sign, out"), ("Do it", "do"), ("Before you leave", "before, leave"), ("Only once", "only, once")):
        ok, msg = label(line, "The note stays.")
        assert not ok and f"say {missing}" in msg, (line, msg)
    # fix pass A4: "Right way" is text, not the beat word
    ok, msg = label("Right way", "The note goes.")
    assert not ok and "say right, way" in msg, msg
    # fix pass A5: the focus is its full name or any word of it, whole words, or a spoken name from its prop.json
    assert label(LINE, "The shredder takes it. Anyone passing can read it.", focus="shredder-bin")[0]
    assert label(LINE, "The bin takes it. Anyone passing can read it.", focus="shredder-bin")[0]
    ok, msg = label(LINE, "A notebook stays up. Anyone passing can read it.")
    assert not ok and "sticky-note" in msg, msg
    assert label(LINE, "Lock your screen. Anyone passing can read it.", focus="monitor")[0]  # monitor's spoken name
    ok, msg = label(LINE, "Lock your computer. Anyone passing can read it.", focus="monitor")
    assert not ok and "'monitor'" in msg and "'screen'" in msg, msg
    # fix pass A6: a placeholder is no Seen: line
    for seen in ("[what the people do]", "TBD", "[NEED: what she does]", "none"):
        ok, msg = label(LINE, "The note stays up. Anyone passing can read it.", seen=seen)
        assert not ok and "Seen:" in msg, (seen, msg)
    ok, msg = label(LINE, "The note stays up. Anyone passing can read it.", seen="She [NEED: what she does] at the desk.")
    assert not ok and "[NEED" in msg, msg

    # The label rule's word comparison, one function (fix pass A3): each rule and each exception.
    from plan_gates import word_forms
    def same(a: str, b: str) -> bool:
        return bool(word_forms(a) & word_forms(b))
    for a, b in (("notes", "note"), ("boxes", "box"), ("policies", "policy"), ("locked", "lock"), ("saved", "save"), ("stopped", "stop"),
                 ("reading", "read"), ("making", "make"), ("running", "run"), ("copied", "copy"), ("don't", "do"), ("someone’s", "someone"),
                 ("three", "3"), ("Twenty", "20"), ("zero", "0"), ("Café", "cafe"), ("PIN", "pin")):
        assert same(a, b), (a, b, word_forms(a), word_forms(b))
    for a, b in (("bias", "bia"), ("news", "new"), ("glass", "glas"), ("status", "statu"), ("analysis", "analysi"), ("notes", "not"),
                 ("left", "leave"), ("children", "child"), ("mice", "mouse"), ("colour", "color"), ("twentyone", "21"), ("used", "use")):
        assert not same(a, b), (a, b, word_forms(a), word_forms(b))

    for broken in ("no mode here", "## Mode\nhowto\n\n## Storyboard\nnothing\n"):
        try:
            parse_plan(broken)
        except SystemExit:
            continue
        raise AssertionError(f"expected SystemExit for {broken!r}")

    # Bug 1 (exploration): mode and style are independent; an explainer in the quick-tip style keeps its gates.
    tip_e = expl().replace("Preset: friendly", "Preset: quick-tip")
    p = parse_plan(tip_e)
    assert (p["mode"], p["style"]) == ("explainer", "quick-tip"), (p["mode"], p["style"])
    assert all(verdicts(tip_e).values()) and "P-visual" in verdicts(tip_e) and "P-steps" not in verdicts(tip_e), check_plan(p)
    assert (parse_plan(tip)["mode"], parse_plan(tip)["style"]) == ("howto", "quick-tip")
    assert parse_plan(good)["style"] == "clean"

    # Bug 2: a scene heading the parser can't read is P-parse with its line number, not glued to the scene before.
    sloppy = plan("howto", scene(1, "Outcome", 4) + scene(2, "Open", 8, "Step 1 of 2", "click **Open**")
                  + "### Scene 3 - Save - 7 sec\nCounter: Step 2 of 2\nAction: click **Save** then click **Close**\n\n"
                  + scene(4, "Now try it", 4))
    results = check_plan(parse_plan(sloppy))
    assert [r[0] for r in results] == ["P-parse"] and not results[0][1], results
    line = sloppy.splitlines().index("### Scene 3 - Save - 7 sec") + 1
    assert f"line {line}" in results[0][2] and "Scene 3" in results[0][2], results
    # A field written with markup or the wrong case, a counter that can't be read, a field given twice: P-parse too.
    for field in ("**Narration:** hi", "narration: hi", "Counter: Step one of two", "Action: x"):
        text = plan("howto", scene(1, "Outcome", 4).replace("Result: x\n", f"Result: x\n{field}\n") + scene(2, "Now try it", 4))
        name, ok, msg = check_plan(parse_plan(text))[0]
        assert name == "P-parse" and not ok and "line " in msg, (field, msg)
    assert "errors" in parse_plan(good) and not parse_plan(good)["errors"]

    # Bug 3: a field spans lines up to the next "Field:" line, so a two-line Narration is read whole.
    two = plan("howto", scene(1, "Outcome", 4) + "### Scene 2 - Rows - 6s\nCounter: none\nAction: none\n"
               "Narration: The import is done.\nIt now holds 40 rows.\nOn screen: 40 rows\n\n" + scene(3, "Now try it", 4))
    assert parse_plan(two)["scenes"][1]["narration"] == "The import is done. It now holds 40 rows.", parse_plan(two)["scenes"][1]
    assert verdicts(two)["P-described"], check_plan(parse_plan(two))

    # What render.py needs: formats and each scene's start time (the sum of the durations before it).
    assert [s["start"] for s in parse_plan(good)["scenes"]] == [0.0, 4.0, 12.0, 19.0]
    assert parse_plan(good)["formats"] == ["landscape"] and parse_plan(good_e)["formats"] == ["landscape", "vertical", "square"]
    assert parse_plan(good_e + "## Formats\nvertical, square\n")["formats"] == ["vertical", "square"]
    assert parse_plan(good.replace("## Storyboard", "## Format: vertical - 1080x1920\n\n## Storyboard"))["formats"] == ["vertical"]
    pf = parse_plan(good_e + "## Formats\nfeed\n")
    assert pf["formats"] == ["feed"] and not pf["errors"], pf["errors"]
    assert check_plan(parse_plan(good_e + "## Formats\nportrait\n"))[0][0] == "P-parse"
    # "## Formats" never counts in a howto: one that keeps the template's section, filled, empty or n/a,
    # renders its own "## Format:" line (review finding 1).
    def howto_with(section: str, line: str = "## Format: vertical - 1080x1920") -> dict:
        return parse_plan(good.replace("## Storyboard", f"{section}\n{line}\n\n## Storyboard"))
    for kept in ("## Formats (explainer only)\n[landscape, vertical, square]\n", "## Formats (explainer only)\nn/a\n", "## Formats\n\n"):
        p = howto_with(kept)
        assert (p["formats"], p["errors"]) == (["vertical"], []), (kept, p["formats"], p["errors"])
    # An unedited "## Format:" placeholder, or a line naming two formats, is a named P-parse failure, not three renders.
    p = howto_with("", "## Format: [landscape / vertical / square] - [width]x[height]")
    assert len(p["errors"]) == 1 and "placeholder" in p["errors"][0], p["errors"]
    p = howto_with("", "## Format: landscape, vertical - 1920x1080")
    assert len(p["errors"]) == 1 and "one format" in p["errors"][0], p["errors"]
    # An update reads "## Formats" only when it names formats: the template's placeholder, empty or n/a falls back to
    # its "## Format:" line (or landscape without one), not every format named in the placeholder.
    upd = plan("update", scene(1, "Hook", 10) + scene(2, "Change 1", 12, "Change 1 of 2", "click **A**") + scene(3, "Change 2", 12, "Change 2 of 2", "click **B**"))
    placeholder = "## Formats (explainer, promo and update only)\n[explainer: landscape, vertical, square (the default); promo: landscape, feed, vertical]\n"
    for kept in (placeholder, "## Formats\nn/a\n", "## Formats\n\n"):
        p = parse_plan(upd.replace("## Storyboard", f"{kept}\n## Format: vertical - 1080x1920\n\n## Storyboard"))
        assert (p["formats"], p["errors"]) == (["vertical"], []), (kept, p["formats"], p["errors"])
        p = parse_plan(upd.replace("## Storyboard", f"{kept}\n## Storyboard"))
        assert (p["formats"], p["errors"]) == (["landscape"], []), (kept, p["formats"], p["errors"])
    assert parse_plan(upd.replace("## Storyboard", "## Formats\nvertical, square\n\n## Storyboard"))["formats"] == ["vertical", "square"]

    # hype: an opt-in style that parses in every mode; P-words fails a banned hype word and names it.
    hype = plan("howto", scene(1, "Outcome", 4) + scene(2, "Save", 7, "Step 1 of 1", "click **Save**", narration="Click Save to supercharge your inbox.")
                + scene(3, "Now try it", 4), preset="hype")
    assert parse_plan(hype)["style"] == "hype" and parse_plan(hype)["errors"] == []
    assert parse_plan(plan("explainer", scene(1, "Hook", 4), preset="hype"))["style"] == "hype"
    words = [(n, ok, m) for n, ok, m in check_plan(parse_plan(hype)) if n == "P-words"]
    assert len(words) == 1 and not words[0][1] and "supercharge" in words[0][2], words
    assert "P-words" not in verdicts(hype.replace("Preset: hype", "Preset: clean"))

    # promo: hook, promise, 2-3 benefits, at most one proof, exactly one CTA; product named by 5s; <= 90s.
    TEASER = "- Hook - 3s: Still copying data by hand?\n- Benefit 1 - 8s: AI Workbench answers from your files.\n- CTA - 3s: Book a demo.\n"

    def promo(roles=None, extra: str = "", product: str = "AI Workbench", teaser: str = TEASER, **over) -> str:
        roles = roles or [("Hook", 3), ("Promise", 6), ("Benefit 1", 13), ("Benefit 2", 13), ("CTA", 10)]
        body = ""
        for i, (name, secs) in enumerate(roles, 1):
            hook = name.startswith("Hook")
            body += scene(i, name, secs, on_screen=over.get(name + "_on", "Still copying data by hand?" if hook else ""),
                          narration=over.get(name, "Still copying data by hand?" if hook else "AI Workbench answers from your files." if name == "Promise" else f"Line {i}."))
        return plan("promo", body, preset="release").replace("## Storyboard", f"## Product\n{product}\n\n{extra}## Teaser\n{teaser}\n## Storyboard")

    def pv(text: str) -> dict:
        return {n: (ok, msg) for n, ok, msg in check_plan(parse_plan(text)) if n != "P-audio"}
    good_p = promo()
    assert all(ok for ok, _ in pv(good_p).values()) and set(pv(good_p)) == {"P-need", "P-shape", "P-hook", "P-time", "P-teaser", "P-described", "P-words", "P-layout"}, pv(good_p)
    assert parse_plan(good_p)["formats"] == ["landscape", "feed", "vertical"]
    # a promo has no step chapters: P-render passes on role chapters instead of crashing
    assert check_render(parse_plan(good_p), parse_chapters("00:00 Hook\n00:03 Promise\n00:09 Benefits\n00:35 Try it\n", 45))[1]
    # P-layout: a layout per voiced body scene, none repeated in a row, one slam at most.
    def lay(*layouts: str) -> tuple[bool, str]:  # "" drops the line; scene i gets layouts[i-1]
        text = promo()
        for i, l in enumerate(layouts, 1):
            new = f"Layout: {l}\n" if l else ""
            text = re.sub(rf"(### Scene {i} - (?:[^\n]*\n)*?)Layout: [^\n]*\n", lambda m: m.group(1) + new, text)
        return pv(text)["P-layout"]
    assert lay("L6", "Device hero", "L8 Zoomed detail", "L2", "l9")[0]
    ok, msg = lay("L6", "L4", "", "L2", "L9")
    assert not ok and "scene 3 has no Layout" in msg, msg
    ok, msg = lay("L6", "L4", "L99", "L2", "L9")
    assert not ok and "scene 3" in msg and "L99" in msg, msg
    ok, msg = lay("L6", "L4", "L8", "L8 Zoomed detail", "L9")
    assert not ok and "scenes 3 and 4 both use L8 Zoomed detail" in msg, msg
    ok, msg = lay("L6", "L3", "L8", "L3", "L9")
    assert not ok and "at most one slam" in msg and "scenes 2 and 4" in msg, msg
    ok, msg = lay("L6", "L4", "L8, L2", "L7", "L9")
    assert not ok and "scene 3" in msg, msg
    # A silent scene between two voiced scenes does not break the run: L8, a silent L2 beat, L8 still fails.
    ok, msg = pv(promo().replace("Layout: L3\n", "Layout: L8\n").replace("### Scene 4 -", "### Scene 9 - Beat - 2s\nCounter: none\nAction: none\nResult: x\nLayout: L2\n\n### Scene 4 -").replace("Layout: L4\n", "Layout: L8\n"))["P-layout"]
    assert not ok and "both use L8" in msg, msg
    # An outro or an unvoiced scene needs no layout; how-to and explainer plans get no P-layout line.
    outro = promo([("Hook", 3), ("Promise", 6), ("Benefit 1", 13), ("Benefit 2", 13), ("CTA", 10), ("Outro", 3)]).replace("Layout: L6\n", "Layout: L99\n")
    assert pv(outro)["P-layout"][0]
    assert "P-layout" not in verdicts(re.sub(r"Layout: .*\n", "", good)) and "P-layout" not in verdicts(good) and "P-layout" not in verdicts(expl())
    # promo-general is gone: P-parse FAIL naming the replacement.
    gen_p = good_p.replace("## Mode\npromo -", "## Mode\npromo-general -")
    ok, msg = pv(gen_p)["P-parse"]
    assert not ok and "--mode promo --source general" in msg, (ok, msg)
    # A promo with Source general gates exactly like one with Source codebase.
    src_p = good_p.replace("## Source\ncodebase", "## Source\ngeneral")
    assert parse_plan(src_p)["source"] == "general" and pv(src_p) == pv(good_p), pv(src_p)
    assert parse_plan(src_p)["formats"] == ["landscape", "feed", "vertical"]
    assert not pv(src_p.replace("Line 4.", "Line 4 is seamless."))["P-words"][0]
    assert parse_plan(good_p + "## Formats\nfeed\n")["formats"] == ["feed"]
    assert "outside 30-60s" not in pv(good_p)["P-time"][1]
    B = ("Benefit 1", 13), ("Benefit 2", 13)
    assert not pv(promo([("Hook", 3), ("Benefit 1", 6), ("Promise", 13), ("Benefit 2", 13), ("CTA", 10)]))["P-shape"][0]
    assert not pv(promo([("Hook", 3), ("Promise", 6), *B, ("Benefit 3", 5), ("Benefit 4", 5), ("CTA", 4)]))["P-shape"][0]
    assert pv(promo([("Hook", 3), ("Promise", 6), *B, ("Benefit 3", 5), ("CTA", 4), ("Outro", 3)]))["P-shape"][0]
    assert not pv(promo([("Hook", 3), ("Promise", 6), *B, ("CTA", 5), ("CTA 2", 5)]))["P-shape"][0]
    assert not pv(promo(Hook_on=""))["P-hook"][0]
    # The product first named in a scene starting at 6s fails; naming it in the hook text is fine.
    late = promo([("Hook", 6), ("Promise", 6), *B, ("CTA", 10)], Hook="Still copying data by hand?")
    assert not pv(late)["P-hook"][0] and "AI Workbench" in pv(late)["P-hook"][1], pv(late)["P-hook"]
    assert pv(promo(Hook_on="AI Workbench ends copying"))["P-hook"][0] is True
    assert not pv(promo(product=""))["P-hook"][0]
    assert not pv(promo([("Hook", 3), ("Promise", 6), ("Benefit 1", 40), ("Benefit 2", 40), ("CTA", 6)]))["P-time"][0]  # 95s
    ok, msg = pv(promo([("Hook", 3), ("Promise", 6), ("Benefit 1", 25), ("Benefit 2", 26), ("CTA", 10)]))["P-time"]  # 70s
    assert ok and "warning" in msg, msg
    assert pv(promo(extra="## CTA\nBook a demo at example.com\n\n"))["P-need"][0]
    assert not pv(promo(extra="## CTA\n[NEED: CTA]\n\n"))["P-need"][0]
    assert not pv(promo(Promise="AI Workbench gives seamless answers."))["P-words"][0]
    # Proof: a sourced number needs no permission; a quote or logo needs both source and permission: yes.
    roles_p = [("Hook", 3), ("Promise", 6), *B, ("Proof", 5), ("CTA", 5)]
    quote = '## Proof\n- quote: "It saves us hours" - Ana, Acme - source: call notes 2026-05-02%s\n\n'
    assert pv(promo(roles_p, quote % ", permission: yes"))["P-proof"][0]
    assert not pv(promo(roles_p, quote % ""))["P-proof"][0]
    assert not pv(promo(roles_p))["P-proof"][0]
    assert pv(promo(roles_p, "## Proof\n- number: 40% faster - source: benchmark.md\n\n"))["P-proof"][0]
    assert not pv(promo(roles_p, "## Proof\n- logo: Acme - permission: yes\n\n"))["P-proof"][0]
    assert "P-proof" not in pv(good_p)
    # P-teaser: one hook, one benefit and the CTA, named from the master's scenes, within the teaser limit.
    assert pv(good_p)["P-teaser"][0]  # worked example: 3 + 8 + 3 = 14s
    ok, msg = pv(promo(teaser=TEASER.replace("Benefit 1 - 8s", "Benefit 1 - 12s")))["P-teaser"]  # 18s
    assert not ok and "18" in msg, msg
    two = TEASER.replace("- CTA", "- Benefit 2 - 2s: Two.\n- CTA")
    assert not pv(promo(teaser=two))["P-teaser"][0]
    assert not pv(promo(teaser=TEASER.split("\n", 1)[1]))["P-teaser"][0]  # no hook
    assert not pv(promo(teaser=""))["P-teaser"][0]
    # A promo with no "## Teaser" section is told the section is missing, not that a line does not read.
    ok, msg = pv(promo().replace("## Teaser\n" + TEASER, ""))["P-teaser"]
    assert not ok and msg == "no ## Teaser section (write the hook, benefit and CTA lines, or none)", msg
    assert pv(promo(teaser="none"))["P-teaser"][0]
    # The teaser has no Promise scene, so its hook or benefit line names the product (docs/research/promo-craft.md).
    ok, msg = pv(promo(teaser=TEASER.replace("AI Workbench answers", "You get answers")))["P-teaser"]
    assert not ok and "AI Workbench" in msg, msg

    # update teaser (ticket #44): the hook scene, exactly one change scene and the last ("how to get it") scene, in that
    # order, named by scene name, within TEASER_MAX, with a line naming the version (or the product).
    UT = "- Hook - 3s: Release 2.4 is here.\n- Change 1 - 8s: Reports now export in one click.\n- How to get it - 3s: Update to get it.\n"

    def update_t(teaser: str | None = UT) -> str:
        scenes = (scene(1, "Hook", 10, narration="Release 2.4 is here.") + scene(2, "Change 1", 12, "Change 1 of 2", "click **A**")
                  + scene(3, "Change 2", 12, "Change 2 of 2", "click **B**") + scene(4, "How to get it", 5))
        return plan("update", scenes).replace("## Storyboard", (f"## Teaser\n{teaser}\n" if teaser is not None else "") + "## Storyboard")
    assert pv(update_t())["P-teaser"][0], pv(update_t())["P-teaser"]  # worked example: 3 + 8 + 3 = 14s
    assert not pv(update_t(UT.replace("- How", "- Change 2 - 2s: Two.\n- How")))["P-teaser"][0]  # two change scenes
    ok, msg = pv(update_t(UT.replace("Change 1 - 8s", "Change 1 - 12s")))["P-teaser"]  # 18s
    assert not ok and "18" in msg, msg
    assert not pv(update_t("\n".join(UT.splitlines()[:2])))["P-teaser"][0]  # no last scene
    assert "P-teaser" not in pv(update_t(None))
    assert "P-teaser" not in pv(update_t("none"))
    # The template's bracketed Teaser placeholder is no teaser: no P-teaser verdict, nothing for render.py to render.
    tmpl_teaser = '[one line per master scene: "- Hook - 3s: <short narration line>"]'
    assert "P-teaser" not in pv(update_t(tmpl_teaser)) and not has_teaser(parse_plan(update_t(tmpl_teaser)))
    # A promo that keeps the placeholder has not written its teaser.
    assert not pv(promo(teaser=tmpl_teaser))["P-teaser"][0]
    # A howto or explainer that keeps the placeholder is not refused.
    assert "P-parse" not in pv(good.replace("## Storyboard", f"## Teaser\n{tmpl_teaser}\n\n## Storyboard"))
    # When the last scene has a Change counter, it is still the "how to get it" scene.
    def update_last_counted(teaser: str) -> str:
        scenes = (scene(1, "Hook", 10, narration="Release 2.4 is here.") + scene(2, "Change 1", 12, "Change 1 of 2", "click **A**")
                  + scene(3, "Change 2", 12, "Change 2 of 2", "click **B**"))
        return plan("update", scenes).replace("## Storyboard", f"## Teaser\n{teaser}\n## Storyboard")
    ok, msg = pv(update_last_counted("- Hook - 3s: Release 2.4 is here.\n- Change 1 - 8s: One click.\n- Change 2 - 3s: Update to get it.\n"))["P-teaser"]
    assert ok, msg
    # "Names the version" needs a version, not any decimal; the product name works too.
    ok, msg = pv(update_t(UT.replace("Release 2.4 is here.", "It saves 6.5 hours.")))["P-teaser"]
    assert not ok and "version" in msg, msg
    for said in ("showhow 3.0", "Meet v2.4 today.", "2.4.0 lands today.", "Showhow3.0 is here."):
        ok, msg = pv(update_t(UT.replace("Release 2.4 is here.", said)))["P-teaser"]
        assert ok, (said, msg)
    # howto and explainer never get a teaser: the section is a P-parse failure with the reason.
    for t in (good, expl()):
        ok, msg = pv(t.replace("## Storyboard", "## Teaser\n" + UT + "\n## Storyboard"))["P-parse"]
        assert not ok and "teasers are for promo and update" in msg, msg

    # P-described runs for promo too.
    assert not pv(promo(Hook_on="Save **40** hours"))["P-described"][0]

    # P-partner: a "## Partner" section turns on the partner rules (docs/research/commercial-video.md section 4).
    ms_card = "Microsoft and Teams are trademarks of the Microsoft group of companies. Used with permission from Microsoft."

    def partner(status: str = "", end: str = ms_card, hl: str = "none", tr: str = "cut", narr: str = "You see the Teams admin screen.", lay3: str = "L7") -> str:
        sec = "## Partner\n- partner: Microsoft\n- products: Microsoft Teams\n" + (f"- status: {status}\n" if status else "") + "\n"
        body = (scene(1, "Hook", 3, on_screen="Still copying data by hand?", narration="Still copying data by hand?")
                + scene(2, "Promise", 6, narration="AI Workbench answers from your files.")
                + scene(3, "Benefit 1", 13, narration=narr, layout=lay3).replace("Result: x", f"Source: partner\nHighlight: {hl}\nResult: x\nTransition: {tr} -> Scene 4")
                + scene(4, "Benefit 2", 13, narration="Line 4.")
                + scene(5, "CTA", 10, narration="Book a demo.")
                + scene(6, "Outro", 4, on_screen=end))
        return plan("promo", body, preset="release").replace("## Storyboard", f"## Product\nAI Workbench\n\n{sec}## Teaser\nnone\n\n## Storyboard")
    assert all(ok for ok, _ in pv(partner()).values()) and "P-partner" in pv(partner()), pv(partner())
    assert pv(partner().replace("## Source\ncodebase", "## Source\ngeneral"))["P-partner"][0] is True
    assert "P-partner" not in pv(good_p)
    assert not pv(partner(hl="ring on **Save**"))["P-partner"][0]
    assert not pv(partner(tr="zoom-out"))["P-partner"][0]
    assert not pv(partner(end="Microsoft and Teams are trademarks. Used with permission from Microsoft."))["P-partner"][0]
    assert not pv(partner(end="Microsoft and Teams are trademarks of the Microsoft group of companies."))["P-partner"][0]
    assert not pv(partner(narr="We are a Microsoft partner."))["P-partner"][0]
    assert pv(partner(status="Microsoft Solutions Partner for Security", narr="We are a Microsoft partner."))["P-partner"][0]
    assert not pv(partner(end=ms_card + " Not affiliated."))["P-partner"][0]
    # A partner screen is shown at 1x: P-layout fails it on a layout that zooms the page (slam, lean-scroll, rail, deal, pull-back).
    for zoom in ("L3", "L4", "L8", "L9", "L11 Pull-back"):
        ok, msg = pv(partner(lay3=zoom))["P-layout"]
        assert not ok and "scene 3 is a partner screen" in msg, (zoom, msg)
    assert pv(partner(lay3="L1"))["P-layout"][0] and pv(partner(lay3="L5"))["P-layout"][0]

    # ## Source (ticket #41): every type parses with both sources and returns it; missing or unknown is P-parse.
    def typed(mode: str, source: str) -> str:
        if mode == "howto":
            return plan("howto", scene(1, "Outcome", 4) + scene(2, "Open", 8, "Step 1 of 1", "click **Open**") + scene(3, "Now try it", 4), source=source)
        if mode == "update":
            return plan("update", scene(1, "Hook", 10) + scene(2, "Change", 12, "Change 1 of 2", "click **A**") + scene(3, "Change", 12, "Change 2 of 2", "click **B**"), source=source)
        return (expl() if mode == "explainer" else promo()).replace("## Source\ncodebase", f"## Source\n{source}")
    for mode in ("howto", "update", "explainer", "promo"):
        for src in ("codebase", "general"):
            sp = parse_plan(typed(mode, src))
            assert sp["source"] == src and not sp["errors"], (mode, src, sp["errors"])
    name, ok, msg = check_plan(parse_plan(good.replace("## Source\ncodebase\n\n", "")))[0]
    assert name == "P-parse" and not ok and "codebase" in msg and "general" in msg, msg
    docs = good.replace("## Source\ncodebase", "## Source\ndocs")
    name, ok, msg = check_plan(parse_plan(docs))[0]
    line = docs.splitlines().index("## Source") + 2
    assert name == "P-parse" and not ok and f"line {line}" in msg and "docs" in msg and "codebase" in msg and "general" in msg, msg

    # P-audio: the "## Audio" section. Absent means the free defaults.
    def audio(*lines: str) -> str:
        return good.replace("## Storyboard", "## Audio\n" + "\n".join(f"- {l}" for l in lines) + "\n\n## Storyboard")

    def p_audio(text: str) -> tuple:
        return next((ok, msg) for name, ok, msg in check_plan(parse_plan(text)) if name == "P-audio")
    free = parse_plan(good)["audio"]
    assert (free["tts"], free["music"], free["sfx"], free["languages"]) == ("kokoro", "bundled", "bundled", ["en"]), free
    assert p_audio(good)[0], p_audio(good)
    ok, msg = p_audio(audio("tts: kokoro", "languages: nl"))
    assert not ok and "--tts elevenlabs" in msg, msg
    ok, msg = p_audio(audio("tts: elevenlabs", "voice: abc", "languages: nl", "sent-to: the script is sent to ElevenLabs"))
    assert not ok and "model" in msg, msg
    ok, msg = p_audio(audio("tts: elevenlabs", "model: eleven_multilingual_v2", "languages: en,nl", "sent-to: the script is sent to ElevenLabs"))
    assert ok, msg
    # --lang: a non-English plan carries its language in "## Audio" and must not ship an untranslated label ([NEED: ...]).
    nl_audio = ("tts: elevenlabs", "model: eleven_multilingual_v2", "languages: nl", "sent-to: the script is sent to ElevenLabs")
    nl_need = audio(*nl_audio).replace("**Settings**", "**[NEED: label for Settings]**")
    need = {name: (ok, msg) for name, ok, msg in check_plan(parse_plan(nl_need))}
    assert not need["P-need"][0] and "label for Settings" in need["P-need"][1], need
    nl_ok = {name: ok for name, ok, _ in check_plan(parse_plan(audio(*nl_audio).replace("**Settings**", "**Instellingen**")))}
    assert nl_ok["P-need"] and nl_ok["P-audio"], nl_ok
    # The voice line carries the id and why it fits; the id is its first word.
    assert parse_plan(audio("tts: elevenlabs", "voice: 21m00Tcm4TlvDq8ikWAM - calm and warm, fits friendly"))["audio"]["voice"] == "21m00Tcm4TlvDq8ikWAM"
    # P-need per language runs in every type: an nl promo or explainer with a [NEED: ...] label in On screen or Spoken fails.
    nl_block = "## Audio\n" + "".join(f"- {l}\n" for l in nl_audio) + "\n## Storyboard"
    nl_promo = good_p.replace("## Storyboard", nl_block)
    assert pv(nl_promo)["P-need"][0], pv(nl_promo)
    ok, msg = pv(nl_promo.replace("Narration: Line 3.", "On screen: **[NEED: Instellingen label]**\nNarration: Line 3 Instellingen label."))["P-need"]
    assert not ok and "Instellingen label" in msg, msg
    ok, msg = pv(nl_promo.replace("Narration: Line 3.", "Narration: Line 3.\nSpoken: [NEED: uitspraak]"))["P-need"]
    assert not ok and "uitspraak" in msg, msg
    nl_expl = expl().replace("## Storyboard", nl_block)
    assert verdicts(nl_expl)["P-need"], check_plan(parse_plan(nl_expl))
    assert not verdicts(nl_expl.replace("Visual: chart", "On screen: [NEED: label]\nVisual: chart", 1))["P-need"]
    # P-end in a Dutch howto: "Probeer het nu" is the "Now try it" scene; a recap still fails.
    nl_howto = audio(*nl_audio).replace("**Settings**", "**Instellingen**")
    assert verdicts(nl_howto.replace("Now try it", "Probeer het nu"))["P-end"], check_plan(parse_plan(nl_howto.replace("Now try it", "Probeer het nu")))
    assert not verdicts(nl_howto.replace("Now try it", "Samenvatting"))["P-end"]
    # nl with Kokoro: P-audio fails and names elevenlabs.
    ok, msg = p_audio(audio("tts: kokoro", "languages: nl").replace("**Settings**", "**Instellingen**"))
    assert not ok and "--tts elevenlabs" in msg, msg
    ok, msg = p_audio(audio("music: spotify"))
    assert not ok and "bundled" in msg and "elevenlabs" in msg and "suno" in msg, msg
    ok, msg = p_audio(audio("music: suno"))
    assert not ok and "waiting for the Suno track" in msg, msg
    assert p_audio(audio("music: suno", "track: work/music/promo.mp3"))[0]
    ok, msg = p_audio(audio("tts: elevenlabs", "model: eleven_multilingual_v2"))
    assert not ok and "sent-to" in msg, msg
    ok, msg = p_audio(audio("music: elevenlabs", "sent-to: the script is sent to ElevenLabs"))
    assert not ok and "music-model" in msg, msg
    assert p_audio(audio("music: elevenlabs", "music-model: music_v2_5", "sent-to: the script is sent to ElevenLabs"))[0]

    # The Source placeholder "[codebase / general]" is no Source.
    name, ok, msg = check_plan(parse_plan(good.replace("## Source\ncodebase", "## Source\n[codebase / general]")))[0]
    assert name == "P-parse" and not ok and "no '## Source' section" in msg, msg

    # The template agents copy parses as shipped (its errors: the format and source placeholders still to fill in), and
    # uses exactly the fields the parser knows.
    doc = (SKILL / "references" / "step-2-plan.md").read_text(encoding="utf-8")
    template = re.search(r"```markdown\n(.*?)```", doc, re.S).group(1)
    t = parse_plan(template)
    assert len(t["errors"]) == 2 and "placeholder" in t["errors"][0] and "no '## Source' section" in t["errors"][1], t["errors"]
    assert len(t["scenes"]) == 2 and t["scenes"][0]["counter"] == (1, 4), t
    assert [s["start"] for s in t["scenes"]] == [0.0, 4.0], t
    used = set(re.findall(r"^([A-Z][A-Za-z ]*):", template.split("## Storyboard")[1].split("## Chapters")[0], re.M))
    assert used == set(FIELDS), used ^ set(FIELDS)

    # The doc tables are the lists the gates check against.
    def table(path: str, heading: str) -> tuple:
        section = (SKILL / "references" / path).read_text(encoding="utf-8").split(heading)[1].split("\n## ")[0]
        return tuple(re.findall(r"^\| `([\w-]+)` \|", section, re.M))
    assert table("explainer.md", "## Visual menu") == VISUALS, table("explainer.md", "## Visual menu")
    assert table("3d-scenes.md", "## Kinds") == SCENE3D_KINDS, table("3d-scenes.md", "## Kinds")
    menu = (SKILL / "references" / "motion-blocks.md").read_text(encoding="utf-8").split("## Layout menu")[1].split("\n## ")[0]
    assert tuple(re.findall(r"^\| L\d+ (.+?) \|", menu, re.M)) == LAYOUTS
    print("ok")


if __name__ == "__main__":
    main()
