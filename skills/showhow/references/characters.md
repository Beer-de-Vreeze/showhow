# Characters

A character is a 2D figure from a local cast kit that moves in the video's own chrome: it hops in beside a title card, waves at the outro, peeks up at the call to action.
Pick them with `--cast <name>[,<name>]`.
Research behind the rules: `docs/research/characters.md`.

## When a character helps, and when it hurts

- **Helps:** a recurring mascot that gives a brand or a series a face; a promo or update outro; a beat between chapters; a scenario where the viewer must recognise a behaviour (a character showing the good and the bad way).
- **Hurts:** anything that pulls the eye off a step being taught.
  A character never moves while a how-to step points, acts or shows its result, never covers a highlighted target, a counter or a caption, and never stands on a rebuilt product screen.
- A character that only decorates earns at most a few seconds: an entrance, one gesture, an exit.
- No lip sync and no speech bubbles unless the character is the narrator; the narration stays the voice.
- At most two characters on screen at once.

## A cast kit

A kit is a local folder like a brand kit: `~/.showhow/cast/<name>/` (Windows: `%USERPROFILE%\.showhow\cast\<name>\`), never committed to a project.
It holds nothing but these:

- `character.svg`: one `<svg>` with a `viewBox`, flat drawing only (no scripts, event handlers or outside links).
  Each part that moves is a `<g id="<part>">`; `head` is required.
  Usual parts: `head`, `arm-l`, `arm-r`, `leg-l`, `leg-r`, and extras the figure has (`ear-l`, `tail`, `scarf-tail`, a strand of hair).
  Draw it front-facing, in the video's line weight, with the feet on the bottom edge.
- `cast.json`: `name`, `source` (who drew it, from what), `licence` (and the permission for a character you do not own), and `pivots`: the point each part turns around, as a percentage of that part's box (`"arm-r": "30% 6%"` is the shoulder).

Check a kit: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/cast.py check <kit-dir>` prints `PASS`, or one `FAIL` line per problem.
A fixture kit to copy the shape from: `scripts/fixtures/cast-demo/cast/beertje/`.

## Starter cast

Four CC0 starters ship with the skill in `assets/cast/`: `blob`, `robot`, `fox` and `person` (the concepts and when each fits: `docs/research/business-characters.md`).
`--cast blob` uses the starter when there is no kit of that name in `~/.showhow/cast/`; a kit of your own with the same name wins.
They take their colours from the video's theme (body `--accent`, outline `--ink`, face `--paper`, shading a tint of the accent), so a starter wears whatever brand kit the video is staged with.
To make one yours, copy its folder to `~/.showhow/cast/<your-name>/` and change the shapes, the marking and the name; keep the part ids so the moves still work.
The starters are drawn by `assets/cast/make_starters.py`; edit it and re-run it rather than editing the SVGs by hand.

**Making a kit from a reference.**
Draw a new 2D version from the user's character sheet; never trace or reuse someone else's art without their permission, and never draw a real person.
Show the drawing to the user and change what they point at before animating it; a character is approved by its owner, not by you.

## Using characters in a composition

1. Put a placeholder where the character stands, inside the scene: `<svg id="s5m" data-cast="mika"></svg>`.
   Size and place it in the scene's CSS (keep the kit's aspect ratio); give it `opacity: 0` when it enters later, or rest it just outside the frame for a `peek`.
   The id is the prefix for its parts (`#s5m-arm-r`), so it must be unique in the video.
2. After `stage.py`, run `cast.py inject composition` (and again whenever a kit changes): it fills every placeholder from its kit, prefixes the part ids and sets the `viewBox` and the pivots.
3. Load the moves in the scene, `<script src="assets/kit/showhow-cast.js"></script>` (staging copies the kit), and write them at fixed times:

```js
const mika = showhowCast(tl, "#s5m");
mika.hopIn(2.35);                  // from below, lands with a small overshoot
mika.wave(2.85, { times: 3 });     // arm up, waves, back down
mika.wiggle(2.8, "ahoge");         // rocks one part around its pivot
mika.hopOut(3.75);
```

| Move | What it does |
|---|---|
| `hopIn(t, { from, dist, dur })` | Enters from below (or `from: "top"`) and becomes visible |
| `hopOut(t, { to, dist, dur })` | Leaves the same way |
| `walkIn(t, { fromX, dur, steps, bob })` | Walks in sideways, bobbing once per step, lifting `leg-l` and `leg-r` in turn |
| `wave(t, { arm, times, up, swing })` | Raises an arm, waves, lowers it |
| `hop(t, { height, dur })` | One hop in place |
| `peek(t, { dist, hold, axis })` | Rises from an edge, holds, ducks back |
| `wiggle(t, part, { deg, times, dur })` | Rocks an ear, a tail or hair around its pivot |

Every move writes `fromTo` tweens with `immediateRender: false`, so each frame is a function of time.
Beat-lock entrances and the outro gesture like any other reveal (`audio.md`, "Beat and cue sources").
`scripts/fixtures/cast-demo/` uses every move; render it after changing the moves or the injector.
