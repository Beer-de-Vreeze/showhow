# Scenario scenes

How to compose the `scenario` point scenes of an explainer: when to use them and the plan's `Params` are in `explainer.md`, "Scenario"; the props, the set and the moves are in `characters.md`.
The worked example is `scripts/fixtures/scenario-demo/`: `compositions/wrong.html` and `compositions/right.html`, laid out per format in its `index.html`.

## One point, two beats

A point is a `wrong` beat and then a `right` beat with the same focus prop, one scene each.
Each beat is its own composition file with its own copy of the set, so every beat starts from the states its `Params` name.
The reset is that start: the right beat opens on the set as the wrong beat found it, with no animation back.

- **Wrong:** the doer does the behaviour, then the consequence plays, so the viewer sees why the rule exists.
  The consequence is acted by the passer-by (`who`'s second name) where the behaviour left its trace: they stop, `look` at the focus prop, lean in with `move`, `point` at it and `mouth(t, "open")`.
- **Right:** the doer does the correct behaviour on the same set, and the props end in their safe states with `kit.state` (the drawer `locked`, the monitor `locked`).
- At most two people on screen; in the fixture the doer leaves (`exit`) before the passer-by comes in (`enter`), so only one stands there at a time.

## Labels

Each beat has one label: a plate in `var(--paper)` with an `var(--ink)` border, an icon and a word with a short line.
Wrong is a cross in an ink disc and the word "Wrong"; right is a tick in an accent disc and the word "Right".
The word and the icon's shape carry the difference, never the colour alone.
Mark the label `data-keep-clear`, so no cast move rests a person over it.
It eases in once at the start of the beat and stays; nothing flashes, strobes or pulses to mark a wrong beat.
The consequence can add one line to the wrong label when it happens ("Anyone walking past can read it"), so the scene works muted.
Every line on the label is spoken in that scene (P-described): write the plan's `On screen:` one label line per line or `;`, and say each line's words in the narration, not a paraphrase ("Anyone passing can read it" is spoken by "anyone passing can read what is on it").
The beat's own word ("Wrong", "Right") is the icon's word and is never spoken.
The narration also names the focus prop, by its name ("sticky note") or its last word ("note"), and the plan's `Seen:` line says what the people do.
Keep the labels inside the safe zone of `design-floor.md`; in vertical and feed the kit throws when a `data-keep-clear` label rests outside it.

## Where people stand

People stand behind the desk, beside the focus prop, never in front of it.
In the DOM, inside the set's container: the back layer, the people, the desk, the props on it, the props that hide others (the drawer's front over a note dropping in), the front layer.
The desk then hides their legs, and every prop the scene is about stays whole.
Place a person so the shoulder of the reaching arm is about one arm's length (the arm with the hand, about 167px for a `geo` person 600px tall) from the prop's `hold` anchor: `point` and `carry` then put the hand on the prop without a jump.
A `carry` moves the person as far as the prop moves, down included; pick a target slot near the prop's height, or the person sinks behind the desk or out of the frame.
A step that carries a person past the end of the desk shows them beside it, legs and all; that reads as stepping out, so let it happen only on the floor in front of the back wall.

## The moves for a beat

- Create every acting person with `showhowCast(tl, sel, { inFrame: true })`: a move that would rest the person's box, or a carried prop, partly outside a format's frame then throws, and that format's `hyperframes check` fails.
- Arrive with `enter(t, { from: "right", style: "walk" })` from the side they stand on, after `face(0, "left")` to face the props.
- Reach with `point(t, { at: prop, hold: Infinity })` and then `carry(t + 0.6, { prop, to: slot })`.
- Bring a prop in (the fixture's wrong beat brings the note): give it `opacity: 0` in CSS, raise the arm with `pose` to the angle where the hand is at the height the prop's `hold` anchor will have on its slot, then `carry` from that time and fade the prop in over 0.2s at the same time, so it shows in the hand and the carry neither lifts nor sinks the person.
- Put a prop away (into a drawer, a bin) by wrapping it in a `<div>` the carry does not move and tweening that wrapper down behind the hiding prop with `fromTo` and `immediateRender: false`; fade it only once it is mostly hidden.
- Switch a prop's state with `kit.state(t, sel, state)` at the moment the action lands (the drawer opens as the hand reaches, locks after the note is in).
- The rig has no elbow, grip, bend or sit: reading is `look`, a lean and a `point`, putting away is a lowered arm while the prop drops.
  Do not promise a gesture the rig cannot show.

## Per-format layout

Lay each format out with CSS in `index.html`, not by cropping (`step-3-compose.md`, "Several formats").
The set's container is 1920x1080 set pixels with `transform-origin: 0 0`; each format gives it one `transform: translate(tx, ty) scale(s)` and marks it `data-layout-allow-overflow`.

1. Find the region that must show: the focus prop's box and the doer's box over the whole beat (where they stand and where each `carry` ends), plus the props whose state changes.
2. Pick `s` so that region fills the frame's narrow side: in vertical and square the width, `s = frame width / region width`.
3. Set `tx = -x0 * s` and `ty = -y0 * s` for the region's top-left set pixel; where the set is shorter than the frame (vertical), put the set at the bottom and the label in the band above it.
4. Keep the labels clear of the people: each format may place the label (`.sc-label` in the fixture) elsewhere, in the same `index.html` block.
5. Leave a set feature either whole or out of the frame: a sliver of a clock at the edge reads as a mistake.

The fixture's numbers: landscape `s` 1.4 from set pixel (549, 200); vertical `s` 1.5 from x 1050, the set under a 300px band; square `s` 1.244 from (935, 100).

## Check

Add `composition/index.motion.json` with a `staysInFrame` assertion for each focus prop, so `hyperframes check` fails a format where it leaves the frame:

```json
{ "assertions": [{ "kind": "staysInFrame", "selector": "#wr-note" }, { "kind": "staysInFrame", "selector": "#rt-note" }] }
```

Then check every format and look at a still of each beat's consequence and end in each one (`render.py ... --stills`).
For the fixture: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/check_fixture.py scenario-demo --format landscape,vertical,square --at 3,22,23.1,27,31.9,33,36,3`.
