# Characters

A character is a 2D figure from a local cast kit that moves in the video's own chrome: it hops in beside a title card, waves at the outro, peeks up at the call to action.
Pick them with `--cast <name>[,<name>]`.
Research behind the rules: `docs/research/characters.md`.

## When a character helps, and how free it is

- **Helps:** a recurring mascot that gives a brand or a series a face; a guide that reacts to what each scene shows; a promo or update outro; a beat between chapters; a scenario where the viewer must recognise a behaviour (a character showing the good and the bad way).
- **Free everywhere, covering nothing important.** A character may appear in any scene of any type, for as long as it adds something: pop up from a corner, hang in from the top, point at the thing being explained, react with a face.
  It never rests over anything the viewer must read or watch: a highlighted target, the cursor's path, a counter, a caption, a chart's data, key on-screen text.
  Mark those elements `data-keep-clear` (Step 3 does this for captions, highlights and counters); a move that would rest the character over one throws, naming it, so the composition fails instead of hiding it.
  During a how-to step it stays at the frame's edges (a peek, a corner) and moves less than the step does, so the eye goes to the step.
- Never on a rebuilt product screen: around it, not inside it.
- No speech bubbles; `talk` only while the character's own line plays (it is the narrator, or a scenario gives it a line), never as lip sync to someone else's voice.
- At most two characters on screen at once.

## A cast kit

A kit is a local folder like a brand kit: `~/.showhow/cast/<name>/` (Windows: `%USERPROFILE%\.showhow\cast\<name>\`), never committed to a project.
It holds nothing but these:

- `character.svg`: one `<svg>` with a `viewBox`, flat drawing only: no scripts, event handlers, `<foreignObject>` or outside links (an `href` or `url()` to anything but `#id`, any `src`, a CSS `@import`).
  Each part that moves is a `<g id="<part>">`; `head` is required.
  Usual parts: `head`, `arm-l`, `arm-r`, `leg-l`, `leg-r`, and extras the figure has (`ear-l`, `tail`, `scarf-tail`, a strand of hair).
  For faces: `eyes` (inside `head`; `blink` and `look` move it) and the mouth shapes `mouth-smile`, `mouth-open`, `mouth-flat` and `mouth-frown`, the smile shown and the others with `opacity="0"`; `person.py`'s `mouths()` draws all four from a smile path.
  Optional, drawn by `person.py` for every person: the brow shapes `brows-flat`, `brows-up`, `brows-worry` (inside `head`), the eye shapes `eyes-dot`, `eyes-wide`, `eyes-squint`, `eyes-closed` (inside `eyes`) and per arm the hand shapes `hand-l-open`, `hand-l-grip`, `hand-l-point` (inside `arm-l`; `hand-r-*` inside `arm-r`), the first of each shown and the others with `opacity="0"`.
  A kit without them passes the check and animates: `brows`, `eyes` and `hand` do nothing on it, and `point` and `carry` leave its hands alone.
  A group is shaped only when its rest shape (`brows-flat`, `eyes-dot`, `hand-<side>-open`) exists, and only `arm-l` and `arm-r` have hands.
  Keep every hand shape inside the open hand's box: the arm's box places its pivot and the hand `carry` holds a prop in.
  Draw it front-facing, in the video's line weight, with the feet on the bottom edge.
- `cast.json`: `name` (the folder name), `source` (who drew it, from what), `licence` (and the permission for a character you do not own), and `pivots`: the point each part turns around, as a percentage of that part's box (`"arm-r": "30% 6%"` is the shoulder).

Check a kit: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/cast.py check <kit-dir>` prints `PASS`, or one `FAIL` line per problem.
A kit to copy the shape from: `assets/cast/bear/`.

## Starter cast

CC0 starters ship with the skill in `assets/cast/`: showhow's own chibi mascots `bear` and `owl` (fur and feathers of their own, the brand accent on the kerchief and bow tie), the mascots `blob`, `robot` and `fox`, and the people `person`, `librarian`, `developer`, `nurse` and `presenter` (the concepts and when each fits: `docs/research/business-characters.md`).
`--cast blob` uses the starter when there is no kit of that name in `~/.showhow/cast/`; a kit of your own with the same name wins.
The mascots take their colours from the video's theme (body `--accent`, outline `--ink`, face `--paper`, shading a tint of the accent), so they wear whatever brand kit the video is staged with; the people keep their own palette and wear the accent on one small thing (People, below).
To make one yours, copy its folder to `~/.showhow/cast/<your-name>/` and change the shapes, the marking and the name; keep the part ids so the moves still work.
`assets/cast/make_starters.py` builds the whole starter cast, the mascots and (through `scripts/person.py`) the people; edit those and re-run it rather than editing the SVGs by hand.
`test_person.py` fails when a committed kit differs from a fresh build.
A `scenario` scene with no `--cast` and no house-style `cast:` default gets the starter pair: `person` (the doer) and `librarian` (the passer-by), two `geo` people with different silhouettes; `--no-cast` turns scenario off (`SKILL.md`, "Cast lookup order").

## People

A person is one base body in a style, dressed by a role; `scripts/person.py` builds it as an ordinary cast kit.

`uv run --project <skill-dir>/scripts python <skill-dir>/scripts/person.py <name> [--style geo|chibi|line] [--role <role>] [--skin 1-5] [--hair brown|black|blond|red|grey]`

| Style | Look | Fits |
|---|---|---|
| `geo` (default) | Geometric: about 5 heads tall, circles, rounded rects, limbs with an elbow | Most business, training and B2B videos |
| `chibi` | About 2 heads tall, a big round head | Consumer apps and education; the most readable small, too cute for finance, legal or healthcare |
| `line` | Editorial line: about 6.5 heads tall, thin line | Serious, corporate brands; its small face gets lost in fast cuts |

A role is a recipe of layers on that body: a body shape (`slim`, `regular`, `broad`), hair (`short`, `bun`, `curly`, `ponytail`, `side`), a top (`tee`, `cardigan`, `hoodie`, `scrubs`, `blazer`), trousers or a skirt, accessories (`glasses`, `stethoscope`, `lanyard`) and a prop in the left hand (`books`, `laptop`, `clipboard`, `clicker`).
The roles: `plain` (regular, tee), `librarian` (slim, bun, cardigan, skirt, glasses, books), `developer` (broad, curly, hoodie, laptop), `nurse` (regular, ponytail, scrubs, stethoscope, clipboard), `presenter` (slim, side-parted bob, blazer, lanyard, clicker).

When the user asks for a role that does not exist yet (a barista, a mechanic), add it as a `ROLES` entry from the existing layers, and add at most one new layer function (a prop or a top) for what makes the role recognisable; never draw a real person, a uniform with a real company's logo, or a protected emblem (a red cross).
Skin, hair and clothes come from the palettes in `person.py`, with one fixed second accent (mustard) for trims and props; the theme's `--accent` goes on one small thing per role (the plain tee, a lanyard, a laptop mark), so a cast reads as people in any brand.
Give a cast of several people different silhouettes (hair, top, prop), not only different colours.

**Making a kit from a reference.**
Draw a new 2D version from the user's character sheet; never trace or reuse someone else's art without their permission, and never draw a real person.
Show the drawing to the user and change what they point at before animating it; a character is approved by its owner, not by you.

## Using characters in a composition

1. Put a placeholder where the character stands, inside the scene: `<svg id="s5b" data-cast="bear"></svg>`.
   Size and place it in the scene's CSS with `left`/`top` (never a CSS transform; keep the kit's aspect ratio), and give it `opacity: 0` when it appears later.
   That resting place is where `enter` lands, and where `peek` takes its position along the edge from.
   The id is the prefix for its parts (`#s5b-arm-r`), so it must be unique in the video.
2. After `stage.py`, run `cast.py inject composition` (and again whenever a kit changes): it fills every placeholder from its kit, prefixes the part ids and sets the `viewBox` and the pivots.
3. Load the moves in the scene, `<script src="assets/kit/showhow-cast.js"></script>` (staging copies the kit), and write them at fixed times.
   Moves chain, and each part remembers the pose the last move left it in, so write a character's moves in time order:

```js
showhowCast(tl, "#s5b")
  .peek(0.4, { from: "bottom-left", hold: 1.5 })        // pops up in the corner, only the head in frame
  .enter(2.4, { from: "right", style: "hop" })          // hops in to its resting place
  .point(3, { at: "#s5-total" }).mouth(3, "open")       // points at the number, surprised
  .pose(4.4, { "arm-r": -40, head: 8 }).blink(4.6)      // any pose the moment needs
  .exit(6, { to: "bottom", style: "hop" });
```

| Move | What it does |
|---|---|
| `enter(t, { from, style, dur })` | Comes in from any side or corner (`top`, `bottom-left`, ...) to its resting place and becomes visible; `style` `slide`, `hop` (an arc and a squash), `pop` (grows from nothing, in place) or `walk` (from `left` or `right`, stepping) |
| `exit(t, { to, style, dur })` | Leaves to any side or corner; `slide`, `hop` (crouches first) or `pop` (shrinks away) |
| `peek(t, { from, show, along, hold, tilt, curious })` | Pops up from an edge or corner with only the head in frame, the body leaning out (from `top` it hangs upside down); `show` how much head (0.5 to 1), `along` where on the edge (0 to 1), `hold` seconds before ducking back (`Infinity` stays), `curious` tilts the head while it waits |
| `pose(t, { part: deg, ... }, { dur, ease })` | Any parts to any angle around their pivots (0 is the drawn pose), or any transform (`{ eyes: { x: 4 } }`) |
| `move(t, { x, y, rotation, scale, dur, ease })` | The whole character relative to its resting place: lean, slide, grow |
| `wave(t, { arm, times, up, swing })` | Raises an arm, waves, lowers it |
| `point(t, { at, angle, arm, hold, touch })` | Aims an arm at an element (`at`, a selector) or an angle; picks the arm on the target's side; the hand shows `point` until the arm lowers, beside a target within reach (people stand behind props, so a hand on one is hidden); `touch: true` is a reach instead: the open hand onto the target |
| `take(t, { part: deg, ... }, { hold })` | An action as a take: each part winds up a little the other way, acts to the pose (as `pose` takes it), holds `hold` seconds (`Infinity` stays) and settles back to the pose before; `head` and `eyes` lead, the other parts follow; the timings are `TAKE` in `showhow-cast.js` |
| `hand(t, shape, { arm })`, `brows(t, shape)`, `eyes(t, shape)` | Hand `open`, `grip` or `point` on one arm (default `arm-r`); brows `flat`, `up` or `worry`; eyes `dot`, `wide`, `squint` or `closed`. Each does nothing on a kit without that shape. A reaction is a combination: surprise is brows `up`, eyes `wide`, mouth `open`; worry is brows `worry`, mouth `frown` |
| `hop(t, { height, dur })`, `squash(t, { amount })` | A hop in place that lands with a squash; a squash on its own (a landing, a crouch) |
| `nod(t, { times })`, `shake(t, { times })`, `look(t, dir, { hold })` | Yes, no, and a glance `left`, `right`, `up` or `down` (head tilt, eyes, and glasses with the eyes) |
| `blink(t, { times })`, `mouth(t, shape)`, `talk(t, { dur, rate })` | Faces: a blink; `smile`, `open`, `flat` or `frown`; the mouth flapping open and shut while its line plays |
| `face(t, "left" \| "right")` | Mirrors the character to face a side |
| `carry(t, { prop, to, arm, dur, ease })` | Carries a placed prop (`prop`, a selector) to a slot of the set (`to`, `"desk-left"`): the prop's hold anchor snaps to the hand (the tip of `arm`, default the arm on the prop's side) and the character walks across with the arm held, so the prop is on the hand at every time and its rest anchor lands on the slot at `t + dur`; the hand shows `grip` from `t` and `open` again at `t + dur`. Reach first with `point(t - 0.6, { at: prop, hold: Infinity, touch: true })`; throws when the character or the prop would rest over a `data-keep-clear` element |
| `wiggle(t, part, { deg, times, dur })` | Rocks an ear, a tail or hair around its pivot |
| `idle(t, { dur, sway })` | Stays alive while it waits: a slow sway and a blink every few seconds |

These are building blocks: combine `pose`, `move` and the faces into the gesture a scene needs (a shrug is both arms out and the head tilted; a gasp is `mouth(t, "open")` with a `squash`) rather than reaching for the same wave every time.
Every move writes `fromTo` tweens with `immediateRender: false`, so each frame is a function of time.
A character may stand inside a set that a format's CSS scales and moves (`scenario.md`); its `x` and `y` are then in the set's pixels.
`showhowCast(tl, sel, { inFrame: true })` also throws when `enter`, `move` or `carry` would rest the character's box, or a carried prop's, partly outside the frame, so a format laid out too tight fails its `hyperframes check`.
Both checks measure under the camera of `showhowCast.frame` (`scenario.md`, "Camera") at the time the character or prop comes to rest.
A person a camera shot frames on purpose (a part of them, such as the head, in its region) may have the body cut by the frame while that shot is current, never the head; everyone else keeps the whole-body rule.
Beat-lock entrances and the outro gesture like any other reveal (`audio.md`, "Beat and cue sources").
`scripts/fixtures/cast-demo/` uses the moves on three characters; render it after changing the moves, the kits or the injector.

## Props and the office set

A prop is a thing a character acts with (a monitor, a sticky note), with named states (`unlocked`, `locked`).
`scripts/prop.py` owns the format; nothing else reads a prop's JSON.

- A prop folder holds `prop.svg` and `prop.json`.
  `prop.svg` is one `<svg viewBox="0 0 <w> <h>">`, front view, in set pixels, with a `<g id="state-<state>">` per state (the first shown, the others `opacity="0"`) and a `<g id="shadow">` holding its soft contact shadow, at least one filled shape.
  `prop.json` holds `name` (the folder name), `states` (the first is the default), `anchors` (`rest`, the point that sits on a surface, required; `hold`, where a hand holds it), `source` and `licence`, and optionally `spoken`: the names a narration may call the prop besides its own (the monitor's `["screen"]`), which P-described's focus check accepts.
  The library's spoken names are drawn by `make_props.py` (`SPOKEN`), never edited by hand; a per-video prop may give its own.
- The contract: filled shapes only (every shape and every `<text>` has its own fill, an inherited one from a group fails by design, and a shape with a stroke and no fill fails), colours only from `var(--paper)`, `var(--ink)`, `var(--accent)`, `var(--muted)` and `color-mix()` tints of them (never a hex or an empty value), and the cast kit rule: no scripts, event handlers, `<foreignObject>` or outside links.
- Check one: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/prop.py check <prop-dir>` prints `PASS`, or one `FAIL` line per problem.

The library ships 12 props in `assets/props/`, each with its states (a prop with one state has `default`), and the slot the `office` set gives it:

| Prop | States | Slot |
|---|---|---|
| `desk` | `default` | `desk` (on the floor) |
| `monitor` | `unlocked`, `locked` | `desk-centre` |
| `laptop` | `open`, `closed` | `desk-left` |
| `sticky-note` | `default` | `desk-right` |
| `papers` | `loose`, `stacked` | `desk-front` |
| `phone` | `default` | `desk-front-left` |
| `badge` | `default` | `desk-front-right` |
| `drawer` | `open`, `closed`, `locked` | `desk-drawer` (over the desk's top pedestal drawer) |
| `printer` | `empty`, `page-left` | `cabinet` (on the low cabinet left of the desk) |
| `shredder-bin` | `default` | `under-desk` (on the floor in the knee space) |
| `whiteboard` | `written`, `wiped` | `wall-board` (on the wall, right) |
| `door` | `open`, `closed` | `wall-door` (in the wall, left; its foot on the floor line) |

The `office` set in `assets/sets/office/` has a back layer (wall, door space, window, clock, pinboard, the low cabinet, floor, rug) and a front layer (a plant).
`desk-left`, `desk-centre` and `desk-right` sit at the back of the desk top, the three `desk-front` slots on its front edge, in front of them.
`monitor-corner` is where a note sticks on the lower right corner of the monitor's bezel, with the monitor on `desk-centre`.
Every prop in the library has a `rest` anchor, and every one but the desk, the monitor, the whiteboard and the door a `hold` anchor.
`assets/props/make_props.py` draws them all; edit it and re-run it rather than editing a prop SVG by hand (`test_prop.py` fails when the committed files differ from a fresh build).

Place them like characters, inside one positioned container in set pixels (1920x1080), back layer first and front layer last:

```html
<div id="s4-set" style="position:absolute;left:0;top:0;width:1920px;height:1080px">
  <svg id="s4-back" data-set="office" data-set-layer="back"></svg>
  <svg id="s4-desk" data-prop="desk" data-slot="desk"></svg>
  <svg id="s4m" data-prop="monitor" data-state="unlocked" data-slot="desk-centre"></svg>
  <svg id="s4-front" data-set="office" data-set-layer="front"></svg>
</div>
```

After `stage.py`, run `prop.py inject composition`: it fills each set layer, and each prop in its starting state with its rest anchor on its slot (it owns those elements' `style`).
Write each placeholder with its closing tag, `<svg ...></svg>`; inject stops on a self-closing one, naming it.
Switch a state at a time with the kit, `kit.state(6, "#s4m", "locked")`, a short cross-fade written as `fromTo` tweens with `immediateRender: false`, from the state the prop shows then whatever order the calls are written in.
It throws, naming the element, when the prop would show under a `data-keep-clear` element visible then; it measures with the cast's geometry, so load `assets/kit/showhow-cast.js` in the scene too.
`carry` finds the set beside the carried prop, in the same container (a wrapper inside it is fine), and throws when there is none.
A prop written for one video lives in `composition/props/<name>/`, follows the same contract and must pass `prop.py check`; the plan gate and `prop.py inject` look there, and a library prop of the same name wins (`explainer.md`, "Scenario").
`scripts/fixtures/scenario-demo/` shows the set with every prop, each switching through its states, then a wrong and a right beat in every format (`scenario.md`); render it after changing a prop, the set or the injector.
