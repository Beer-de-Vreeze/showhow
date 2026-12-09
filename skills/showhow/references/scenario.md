# Scenario scenes

How to compose the `scenario` point scenes of an explainer: when to use them and the plan's `Params` are in `explainer.md`, "Scenario"; the props, the set and the moves are in `characters.md`.
The worked example is `scripts/fixtures/scenario-demo/`: `compositions/wrong.html` and `compositions/right.html`, laid out per format in its `index.html`.

## One point, two beats

A point is a `wrong` beat and then a `right` beat with the same focus prop, one scene each.
Each beat is its own composition file with its own copy of the set, so every beat starts from the states its `Params` name.
Build its moves and its camera inside `document.fonts.ready`, as the fixture does: a synchronous build measures the set where the render does not lay it out (`step-3-compose.md`, "Place highlights and the cursor by element").
The reset is that start: the right beat opens on the set as the wrong beat found it, with no animation back.

- **Wrong:** the doer does the behaviour, then the consequence plays, so the viewer sees why the rule exists.
  The consequence is acted by the passer-by (`who`'s second name) where the behaviour left its trace: they stop, `look` at the focus prop, lean in with `move`, `point` at it, and react: surprise (`brows(t, "up")`, `eyes(t, "wide")`, `mouth(t, "open")` with a `squash(t, { amount: 0.94 })`) or worry (`brows(t, "worry")`, `mouth(t, "frown")`), held to the end of the beat.
  The face changes on the squash, so it never snaps on a still body.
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
Place a person so the shoulder of the reaching arm is about one arm's length (the arm with the hand, about 167px for a `geo` person 600px tall) from the prop's `hold` anchor: a reach (`point` with `touch: true`) and `carry` then put the hand on the prop without a jump.
For a `point` at a prop, stand just beyond reach (the shoulder an arm and a hand, about 190px, from the prop's near edge): the hand stops short of the prop, where it shows; within reach the arm swings round the prop and can end behind another one.
A `carry` moves the person as far as the prop moves, down included; pick a target slot near the prop's height, or the person sinks behind the desk or out of the frame.
A step that carries a person past the end of the desk shows them beside it, legs and all; that reads as stepping out, so let it happen only on the floor in front of the back wall.

## The moves for a beat

- Create every acting person with `showhowCast(tl, sel, { inFrame: true })`: a move that would rest the person's box, or a carried prop, partly outside a format's frame then throws, and that format's `hyperframes check` fails.
- Arrive with `enter(t, { from: "right", style: "walk" })` from the side they stand on, after `face(0, "left")` to face the props.
- Play the doer's action as one `take(t, { head, eyes, "arm-r": deg }, { hold })`: it winds up, the head leads, the arm follows and holds while the action happens, then everything settles; give `hold` the length of what happens in it (a `carry`).
- Reach with `point(t, { at: prop, hold: Infinity, touch: true })` (a reach: the open hand onto the prop) and then `carry(t + 0.6, { prop, to: slot })`; `carry` grips the prop and lets go by itself.
- Bring a prop in (the fixture's wrong beat brings the note): give it `opacity: 0` in CSS, raise the arm with a `take` (or `pose`) to the angle where the hand is at the height the prop's `hold` anchor will have on its slot, then `carry` from the time the arm gets there and fade the prop in over 0.2s at the same time, so it shows in the hand and the carry neither lifts nor sinks the person.
- Put a prop away (into a drawer, a bin) by wrapping it in a `<div>` the carry does not move and tweening that wrapper down behind the hiding prop with `fromTo` and `immediateRender: false`; fade it only once it is mostly hidden.
- Switch a prop's state with `kit.state(t, sel, state)` at the moment the action lands (the drawer opens as the hand reaches, locks after the note is in).
- The rig has no elbow, bend or sit, and its grip is a fist behind the prop: reading is `look`, a lean and a `point`, putting away is a lowered arm while the prop drops.
  Do not promise a gesture the rig cannot show.

## Camera

`showhowCast.frame(tl, "#wr-set", t, ["#wr-note", "#wr-pass-head"], { dur: 0.8, margin: 1.3 })` is a shot: from t over `dur`, eased both ways, it pushes the set's container in so the elements given (each where it rests by `t + dur`) fill the frame with `margin` around them.
`showhowCast.frame(tl, "#wr-set", t, "wide")` returns to the format's layout; a region that would need less than the layout's scale throws and says to use `"wide"`.
A push keeps the region's horizontal centre and its top where they show already (it grows away from the label above the action), shifted only as far as the frame and the set's edges need, and works out the scale and offset per format.
All the shots on a set are one camera, a function of time: one tween writes it into the set's CSS `translate` and `scale` (leave those two properties to it, the format keeps `transform`), the checks read the same function, and the calls may come in any order; shots on one set may not overlap in time.
The kit's `kit.cam` is not used for sets: it needs its own wrapper markup and works through CSS zoom, which changes the boxes the cast's checks measure.
Labels and captions sit outside the set's container and never move with it.
Each call checks the set under the camera and throws naming what fails, at every rest and from the end of each shot until the next one (a label that appears during the hold counts):

- a person made with `inFrame: true` cut by the frame;
- under one of the scene's own `data-keep-clear` labels: a person, a carried prop or any placed prop (`data-prop`) in view;
- under a `data-keep-clear` caption plate of `index.html`: a person, a carried prop, a prop switched with `kit.state` or a prop in the shot's list; the set's other furniture (the desk under the caption band in a push-in) may pass under it.

The cast checks the `data-keep-clear` elements of the scene's own file and of `index.html`, and no others: write the caption plates as children of `index.html`'s root, never in a sub-composition (a `captions.html` host), or no caption is checked at all.
A person with a part in a shot's list (`#wr-pass-head`) is framed on purpose: while that shot is current their body may leave the frame, their head may not, at the end of the shot or at any later rest.
A peeking person cannot be framed.
It does not check a `data-keep-clear` element inside the set's container, or the frames between rests and shot ends; keep labels outside the set.
Write it after the moves of the people it frames.
- Move the camera only at an action's breakpoint (a person leaves, a person arrives, the consequence lands), never during a gesture, a walk or a carry.
- One push-in per wrong beat, once the consequence lands and the reaction holds, on the focus prop and the head of the person reacting to it, held until the line ends.
- When it throws on a label, raise `margin` (a gentler push) for that frame shape or place the label elsewhere in that format; the fixture reads the shape off the beat's root (`data-width`, `data-height`) and gives square, which has the least room under its label, margin 2.
- The right beat opens wide (its own copy of the set, at the format's layout) and has no camera move.
- Look at a still at the end of the push-in in every format: no set feature cut to a sliver at an edge, the label clear of the action.
  A sliver at one edge and another at the opposite edge are not fixed by the margin (pushing less brings one in, more the other): add an element on the far side to the list, which moves the push's centre (the fixture adds the passer-by's other arm).
- To keep a wall feature of the set (the clock, the window) whole in a push, list it: the set draws it in one SVG, so add an empty absolutely positioned `<div id="s3-clock">` inside the set's container over the feature's box and put `#s3-clock` in the shot's list.
  The boxes are the set's `features` in `assets/sets/<set>/set.json`, `[x0, y0, x1, y1]` in set pixels (`left: x0px; top: y0px`, width `x1 - x0`, height `y1 - y0`); a feature the push cannot keep whole has to leave the frame, by a stronger push or a centre moved away from it.

## Per-format layout

Lay each format out with CSS in `index.html`, not by cropping (`step-3-compose.md`, "Several formats").
The set's container is 1920x1080 set pixels with `transform-origin: 0 0`; each format gives it one `transform: translate(tx, ty) scale(s)` and marks it `data-layout-allow-overflow`.

1. Find the region that must show: the focus prop's box and the doer's box over the whole beat (where they stand and where each `carry` ends), plus the props whose state changes.
2. Pick `s` so that region fills the frame's narrow side: in vertical and square the width, `s = frame width / region width`.
3. Set `tx = -x0 * s` and `ty = -y0 * s` for the region's top-left set pixel; where the set is shorter than the frame (vertical), put the set at the bottom; the label goes at the top of the safe zone (`design-floor.md`) and may overlap the set's wall, as long as it stays clear of the people and the props the beat is about (the cast checks both).
4. Keep the labels clear of the people: each format may place the label (`.sc-label` in the fixture) elsewhere, in the same `index.html` block.
5. Leave a set feature either whole or out of the frame: a sliver of a clock at the edge reads as a mistake.

The fixture's numbers: landscape `s` 1.4 from set pixel (549, 200); vertical `s` 1.5 from x 1050, the set from 300px down, its wall under the label; square `s` 1.244 from (935, 100).

## Opening and recap

The outcome and the recap of a video with a cast are one split frame (`explainer.md`, "Opening and recap picture"): a close-up of the set and a paper panel with the line.
The worked example is `scripts/fixtures/scenario-opening/`: `compositions/opening.html` and `compositions/recap.html`, laid out per format and captioned in its `index.html`.

- **The close-up** is the set's own container, scaled per format onto the desk.
  The opening puts every problem of the video on it at once, each prop in the state its `wrong` beat shows (the monitor `unlocked`, the note on the `monitor-corner` slot, the papers `loose`); the recap has every prop in the state its `right` beat ends in, and what was put away is gone.
  Leave out the set's front layer: a foreground plant is a sliver in a close-up.
- **The person** stands where the passer-by stands, behind the desk and right of the focus, with no `enter`: present on the first frame.
  In the opening it is the stranger: a cast person the point scenes do not use, or the passer-by when the cast has no third person; still one person on screen.
  The stranger looks at the screen, leans in (`move` with a small `x` and `rotation`) and `point`s at it with `hold: Infinity`; in the recap it is the doer, with a glance at the screen, a smile and a `nod`.
  Make both with `inFrame: true`; the close-up is laid out so the whole box, the lean included, is inside every format's frame.
- **The panel** comes after the set in the DOM, in `var(--paper)` with a 6px `var(--ink)` edge on the side that meets the picture, so its edge cuts the close-up.
  The line is the outcome's `On screen:` text in the display face, marked `data-keep-clear`; the one word that carries the claim gets an accent underline that draws (`scaleX` from 0) as the voice says it.
- **Nothing fades in.** No `opacity: 0` start on the scene, the panel, the person or a prop: the scene's first frame is a finished picture, and the poster moment a few seconds in shows the person mid-action.

Per format, in `index.html`:

| Format | Panel | Close-up (fixture) | Captions |
|---|---|---|---|
| Landscape | Left, 800px wide, the line at 112px | Scale 1.367, set pixel (897, 290) at the panel's edge, down to the set's foot | On the panel, bottom left, at most 700px wide |
| Vertical | Top, down to 840px, the line at 96px from 470px, inside the safe zone's 120-888px | Scale 1.33 from set pixel (905, 290), under the panel | The top of the safe zone (288px), on the panel above the line |
| Square | Top, down to 300px, the line at 80px | Scale 0.95 from set pixel (775, 290), under the panel | The bottom band, under the person's feet |

- Start the close-up under a wall feature it cannot show whole (the clock ends at set pixel y 284, so every format starts at 290) and keep the monitor clear of the panel's edge.
  `index.motion.json` holds a `staysInFrame` assertion for the monitor, which catches the frame's edge cutting it; nothing checks the panel's edge, so look at the still.
- The cast counts a person's whole box, the legs behind the desk included, against every caption plate of `index.html`, at all times.
  So the plates go where no person's box rests: on the panel in landscape and vertical, and in square below the feet, which is why square is the least close.
  A bottom-centre caption under a person at the desk fails the check; move the plate, never drop the captions to pass.
- Check it with the caption plates in place, in every format, and look at the stills: the monitor whole, no sliver of a wall feature, the line unbroken, the person's head clear of the panel.

## Check

Add `composition/index.motion.json` with a `staysInFrame` assertion for each focus prop, so `hyperframes check` fails a format where it leaves the frame:

```json
{ "assertions": [{ "kind": "staysInFrame", "selector": "#wr-note" }, { "kind": "staysInFrame", "selector": "#rt-note" }] }
```

Then check every format and look at a still of each beat's consequence and end in each one (`render.py ... --stills`).
For the fixture: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/check_fixture.py scenario-demo --format landscape,vertical,square --at 3,22,23.1,27,31.9,33,36,3`.
