# Motion blocks

Ready-made HyperFrames blocks for layouts, focus, numbers, transitions, captions and logos.
Read this before hand-building any effect: most of what a promo or update needs already exists as editable source.
The block library is the installed `hyperframes-registry` skill (next to this one, `../hyperframes-registry/SKILL.md`); read it for how items mount, take variables and pick up the theme.

## Find and install

Search by what the beat should do, in English, then install into the composition project:

```
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py catalog --query "<what the beat should do>" --json
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py add <name> --json
```

- `add` prints the written files and the mount snippet; dependencies install first.
- Narrow a search with `--type block|component` or `--tag <tag>`.
- When nothing fits, say so before hand-building (the catalog prints a `report_gap` line).
- After installing, set the block's colours and fonts from the video's theme or brand kit (`references/brand-kits.md`), never the block's defaults.

## Blocks by job

Names checked against the registry manifest on 2026-11-30; `catalog` is the source of truth when a name has moved.

| Job | Blocks |
|---|---|
| Kinetic type (hook, word by word) | `kinetic-center-build`, `per-word-rise`, `headline-slam` |
| Product reveal, the one 3D moment | `browser-device-stage`, `ui-3d-reveal`, `parallax-device-dive`, `gloss-sweep` |
| Focus on a real screen region | `ui-focus-zoom`, `push-in`, `cursor-zoom-follow`, `vignette` |
| Numbers | `count-up`, `mk-progress-stat`, `number-wheel` |
| Before and after, change | `before-after-wipe`, `strikethrough-replace`, `comparison-split` |
| Recap grid, CTA | `mk-placeholder-grid`, `grid-card-assemble`, `cta-close` |
| Logo | `logo-sting`, `logo-brand-close` |
| Transitions | `whip-pan-cut`, `whip-pan` (shader), `pull-back-reveal`, `spring-stack-shuffle`, `beat-accent` |
| Captions | promo and update: the kit's `kit.karaoke` (step-3-compose.md, "Caption style"); others: `caption-pill-karaoke`, `caption-editorial-emphasis`, `lt-clean-bar` |
| Texture and ground | `grain-overlay`, `aurora-drift` |
| Busy openers | `overwhelm-surround` |

Wrong fit for showhow: `vfx-iphone-device` and `app-showcase` (phone models, fixed 15s).

## Layout menu

Each scene gets one layout; a promo never uses the same layout twice in a row, and a minute holds 5-7 different ones.
A silent scene between two voiced ones does not break the run: P-layout compares the voiced scenes either side.
A partner screen (`Source: partner`) never takes a layout that zooms the page (`ZOOMS` in plan_gates.py; promo.md, "Partner products"); P-layout checks it.
The same layout is used for a scene in every format, recomposed for 16:9, 4:5 and 9:16 inside the safe zones.

| Layout | What it is | Suits | Recipe |
|---|---|---|---|
| L1 Full-bleed | The real screen fills the frame, a headline floats over a calm area | benefit | |
| L2 Split | Screen on one side, headline and figure on the other | benefit, proof | |
| L3 Big number | The figure fills the frame; a small real crop proves it | benefit with one number, proof | `slam` |
| L4 Device hero | The real screen in a browser frame, tilted in 3D, settling flat; product name large behind it | promise | `lean-scroll` |
| L5 Fan of cards | Several real screens fanning in as cards | promise, recap | |
| L6 Kinetic type | Type only, word by word, no screen | hook, a one-line claim | `hook-type` |
| L7 Before and after | Two states with a wipe between them; the figure counts from one to the other | change, adoption, update | |
| L8 Zoomed detail | A 2x crop of the region that matters, pushed in with the rest dimmed, a rail with the figures | benefit with two figures | `rail-window`; `rail-tilt` mirrors it with a tilted page, for the next benefit scene |
| L9 Glimpse grid | Three tiles recapping the benefits, one per beat | CTA | `deal-cta` |
| L10 Logo sting | The logo builds on the final hit, then holds | end card | `logo-wipe` |
| L11 Pull-back | Start on a detail, pull back to the whole screen | benefit, reveal | |
| L12 Overwhelm | Many small fragments around the hook, then one clean answer | hook (alternative) | |

Research, examples and per-scene reasoning: `docs/research/promo-layouts.md` in the showhow repo.

## Layout recipes

A recipe is a tested scene template for one layout, in the Recipe column above; a layout without one is built by hand from its row.
Every recipe lives in `assets/recipes/` and is staged into `composition/assets/recipes/` with the kit; each renders as is on the Northwind demo screen (`assets/recipes/northwind.png`).

1. Copy it into the composition: `cp composition/assets/recipes/<recipe>.html composition/compositions/<scene-id>.html`.
2. Mount it from `index.html` like any scene file (`data-composition-src="compositions/<scene-id>.html"`), with `data-width`, `data-height`, `data-start` and `data-duration`.
3. Fill every line marked `FILL`: the composition id (in the root, the `ROOT` selector and the timeline name), the screenshot and its page size, the copy, the figures, the camera keys and dim rects in page pixels, and the times from the voice.
   Prefix the recipe's ids per scene when a video uses one recipe twice.
4. Leave the rest as it is: the layout per format (the scene picks wide, feed or tall from its own size), the eases and the kit calls are the tuned part.
5. Video-level chrome goes in `index.html`, once: the mark chip (`kit.chip(el, "mark")`) from the first frame and the grain (`kit.grain(el, d)`) on top of everything, as in `scripts/fixtures/rail-window/index.html`.

Scenes cut on whips (`kit.whip(t, el, "in"|"out")`): the scene slides and blurs in from the right and out to the left, the out 0.23s before the scene ends and the next scene's in on that end; `hook-type` hands over by zooming through instead.
`slam` is the dark hero-number scene (promo.md, "Motion and layout") and carries the video's one visible spring (`kit.slam`, design-floor.md).
Its scrim is near-black at `SLAM_SCRIM` (showhow-kit.js), so the dimmed page shows faintly through, and the figure may carry one short sub-label (`sh-slam-sub`); `kit.slam` throws when the figure or the sub-label falls under 4.5:1 over it.

Screen recipes (`rail-window`, `rail-tilt`, `lean-scroll`, `slam`) are full bleed in every format: the page camera's viewport is the frame and the page runs off at least two of its edges, so the scene reads as a camera on a big page, never a card in a box.
On feed and vertical they keep the landscape keys with a portrait zoom and call `kit.cam(..., { cover: true })`, which moves each key the least so the page covers the frame: no page edge or empty band.
The rail recipes pass `coverTop`, the frame height their scrim holds opaque, so the page's top edge may sit under the scrim and a figure near the page top can still land below the rail.
`kit.dim` throws when the lit region would show under a `data-keep-clear` element of the scene (the rail) or the caption plate's band at any moment of its hold: raise `z` or move `cy` for that format.
Their text sits on the kit's readability scrim (`.sh-scrim`, design-floor.md), and the caption pill floats over the screen below the camera's focus; `scripts/test_recipes.py` checks the viewport and the keys.
Selectors in a recipe's script are plain strings (`root.querySelector(".x")`): `hyperframes check` rejects a template literal in a selector.
Camera keys and dim rects are in page pixels: the screenshot's CSS px, the width it is shown at (a 2x screenshot of a 1440 px page is 1440 wide).
Measure them on the screenshot; the kit throws when a key looks outside the page or a rect falls off it.
A recipe that tilts the page (`rail-tilt`, `lean-scroll`) has a `READ` time, when the voice reads the page: its keys follow the tilt rule in promo.md ("Motion and layout"), every angle (rx, ry, rz) settled by `READ`; `scripts/test_recipes.py` checks them.
Each recipe has a fixture of the same name in `scripts/fixtures/`, checked in landscape, feed and vertical (its README has the command); a new recipe gets one too, on the Northwind screen.
