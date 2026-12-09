# Keeping props and sets in one style as the library grows

Research date: 2026-12-08.
Builds on `docs/research/characters.md` and `docs/research/business-characters.md`; their content is not repeated.
Marks: [P] = primary source read in full or in the part cited (the owner's own guideline, spec or source file).
[S] = secondary (search-result summary, third-party page); verify before relying on it.
[G] = general knowledge or my inference or computation, not checked against a source.
Sources are numbered at the end; "(search)" means read as a search-result summary only.

## Summary

- Published systems keep a set consistent with a few numbers, not with taste: one stroke weight (or at most four), a small radius ladder, a grid with a minimum shape size (IBM flat style: 8px), one light direction, one shadow type per set, and a palette with a fixed role for each step [P1, P2, P3, P4].
- Almost no illustration system publishes numbers for shadow, perspective or scale against a person; those are the gaps showhow has to fill itself, and the game-art practice of one pixels-per-unit for the whole project is the best published model [P11, P12].
- The shipped office set already breaks its own rule in measurable ways: 6 raw stroke widths from 2 to 5 (and 5 on the whiteboard alone), 38 distinct tints and 21 distinct opacity values across 13 SVGs, and desk-top props drawn about 1.6x to 3x larger than the door, whiteboard and people imply [G, computed from the files].
- Most of the system is mechanically checkable once it is written as numbers (stroke widths, tint count, minimum feature, size against a declared real size, shadow shape, contrast of meaning-carrying shapes); composition, "does it feel like the set" and perspective need a visual review against a reference sheet.
- Do first: one importable style module plus a short style sheet the agent must read, then the stroke and tint checks, then a declared real-world size per prop; the set brief below is for the new warehouse, kitchen or ward.

## E. Ranked additions to the prop contract, check and docs

Ranked by effect for effort.
"Today" is what `skills/showhow/assets/props/make_props.py` does now, measured on the committed SVGs on 2026-12-08.

### 1. One style module and one style sheet the agent must read (effort: small, effect: largest)

- Rule: move the constants and helpers out of `make_props.py` into an importable `scripts/propstyle.py` (the outline `W`, the named tints, `st()`, `nf()`, `shadow()`, `mix()`, the radius ladder), and write `references/prop-style.md` with the numbers below.
  A per-video prop is written by importing them, never by typing a style attribute.
- Number: none new; it freezes the numbers of items 2 to 6.
- Check: `prop.py check` fails a prop whose `<g id="shadow">` is not the `shadow()` shape (see item 6), and the docs say "import propstyle" in the first line of the agent instructions.
- Today: the constants live at the top of `make_props.py` (`W = 5`, `mix`, `WOOD`, `TINT`, `DARK`, `SILVER`); `characters.md` tells the agent to edit `make_props.py` but gives no style numbers, so a per-video prop starts from nothing.
  `person.py` already owns `st`, `nf`, `n`, `CC0` and `make_props.py` imports them, so half of the module exists.
- Why: the biggest drift risk is an agent writing `style="stroke-width:2"` from memory; the published systems all ship the constants as a kit (IBM ships `.ai` toolkits with the grid layer [P1]; Lucide states 2px strokes as a rule for contributors [P5]).

### 2. A stroke ladder: three weights, scaled correctly (effort: small)

- Rule: outline weights come from a ladder of at most three values at set scale, for example 5 (body), 3 (detail or small prop), 0 (no outline, fills only); a prop uses at most 3 effective widths.
  Effective width is the written width times every enclosing `scale()`.
- Sources for the shape of the rule: IBM line style "no more than four weights within a single illustration" and "don't use weights that are too similar" [P1]; GitLab "a single stroke weight should be used consistently throughout any asset" [P3]; ServiceTitan "all strokes are uniformly set to 2pt" [P7]; Fluent 2 stroke tokens 1, 2, 3 or 4 and 2, 4 or 6 px on web and mobile [P6].
  None of them states a number for a set-pixel illustration at 1920x1080; 5 and 3 are showhow's own choice (`W = 5` matches the geo people).
- Check: parse `stroke-width` and `transform="scale(k)"` with `xml.etree`, multiply down the tree, assert the effective width is within 0.25 of a ladder value; warn when a prop has more than 3 distinct widths.
- Today: raw widths found 2, 2.5, 3, 3.5, 4 and 5, counts 1, 10, 27, 11, 16 and 39.
  The whiteboard alone uses 2.5, 3, 3.5, 4 and 5; the printer 3, 3.5, 4 and 5.
  `phone` and `badge` draw at 5 and 4 inside `scale(0.72)` and `scale(0.75)`, so their real outline is 3.6 and 3.0, which is the right idea (a small prop gets a lighter line) done by accident through `small()`.
  `W * 0.8`, `0.7`, `0.6`, `0.5` and `0.4` are used freely.
  The three people styles also differ: `geo` 5, `chibi` 5.5, `line` 3.5 (`person.py` lines 36 to 38), so the set and the people agree only for geo.

### 3. A named tint ladder, opaque where possible (effort: small)

- Rule: every colour is `paper`, `ink`, `accent`, `muted` or an entry in a named ladder, for example `muted` into `paper` at 12, 24, 42, 62 and `accent` into `paper` at 16, 34, 60; a prop uses at most 8 distinct tints, a whole set at most 24; opacity is allowed only on the shadow group, one glass sheen and the hidden state groups.
- Sources: IBM prefers opaque shapes and says to avoid transparency and multiply "to ensure consistent colors across all our illustrations", implying transparency by swatches [P1]; IBM monochromatic and analogous schemes of "two to three hues" [P2]; Radix gives each of 12 steps a role and fixes the contrast between steps 11 and 12 and the step 2 background [P9].
  Synology uses 10-step scales per hue [P8].
  No source states a tint count limit; 8 and 24 are my proposal [G].
- Check: regex the `color-mix()` triples (the same regex `prop.py` already uses for `TINT`), count distinct (token, percent, token), reject a percent not on the ladder, count `opacity=` values outside the allowed groups.
- Today: 38 distinct tints across the library and 22 in `set.svg` alone; per prop 3 (papers) to 10 (door).
  21 distinct opacity values (0.06 to 0.8) are used on ordinary shapes, for shading (`WOOD_SHADE` at 0.25, 0.3, 0.35, 0.6), glass, and the whiteboard smears.
  Opacity shading also breaks on the dark theme (see B.4).
- Note: `color-mix(in srgb, ...)` is written explicitly; CSS Color 5 says that with no method given the mix is in Oklab [P14], so a hand-written `color-mix(in oklab ...)` would not match the rest of the set.
  The check should require `in srgb` (it already allows srgb and oklab) or the ladder will not look the same.

### 4. A declared real-world size per prop and a pixels-per-metre per set (effort: medium)

- Rule: `prop.json` gains `size_m: [w, h]` (the body of the prop in metres) and optionally `legibility: 1.0-2.5` (a deliberate enlargement, default 1); `set.json` gains `px_per_m`.
  The check measures the drawing's bounding box (without shadow) and fails when `bbox_px / size_m` differs from `px_per_m * legibility` by more than 10 percent.
- Sources: Unity advises one pixels-per-unit "for most of the asset in your project" and mapping one unit to one metre [P11]; a Game Developer article sizes furniture against a fixed 180 cm figure and doors against the same figures [P12]; Skul: The Hero Slayer uses 32 PPU with a 32px tile = 1 unit (search, [S]).
  I found no illustration design system that states a prop-to-person ratio, so the per-prop declaration is showhow's own addition.
- Check: compute the bbox from the SVG (shape extents plus transforms), compare as above; for the set, compare the set's declared `px_per_m` with the people (geo 480 units tall in its 300x~480 viewBox, about 560px in set pixels per the comment in `make_props.py` line 415) at an assumed 1.75 m, which gives about 320 px/m [G].
- Today (assumes 320 px/m from a 560px person; real sizes are my general knowledge, unverified [G]): the door is 320 wide and 750 tall (1.0 m by 2.3 m, plausible), the whiteboard 470 wide (1.5 m, plausible), but the desk top is 820 wide (2.6 m against a real 1.4 to 1.8 m), the monitor 352 wide (1.1 m against about 0.55 m), the laptop 240 (0.75 m against about 0.33 m), the printer 234 (0.73 m against about 0.45 m) and the sticky note 84 (0.26 m against 0.076 m).
  So the desk-top group reads about 1.5x to 3.4x oversize against the door and people.
  That may be a good legibility choice for video; the point is that nothing records it, so a new warehouse or kitchen prop has no rule to follow.
  The laptop-to-monitor ratio (240 to 380 wide) matches reality, so the relative scale inside the group is sound.

### 5. A minimum feature size, checked at both frame shapes (effort: small)

- Rule: no filled shape has a smaller side below 8 set px unless it is a declared detail (a line of "text", a key mark) of at least 3 px; the gap between neighbouring shapes is at least 3 px.
  At a 1080-wide vertical frame the 1920-wide set is scaled by 0.5625, so a 3 px detail is 1.7 px and an 8 px shape is 4.5 px.
- Sources: IBM flat style: "All objects ... should be at least 8px wide or tall", any thinner "will be seen as a line", and spacing between shapes also at least 8px, on an 8px grid [P1]; Lucide: gaps of at least 2px, "2-pixel-wide circle fits" test [P5]; WCAG advises authors "to avoid particularly thin lines and shapes" because of anti-aliasing [P10].
  IBM's 8px is for its own canvas sizes, not for 1920x1080 video; the 3 px floor here is my number [G].
- Check: for each `rect`, `ellipse`, `circle`, read the smaller dimension; for paths use the bounding box; report the count under 8 and fail under 2 (warn between 2 and 3); skip the shadow group.
- Today: 297 `rect` elements, 125 with a smaller side under 8, 48 under 4; the thinnest are the badge barcode bars at 1.4 and laptop and printer text lines at 1.6 to 3.6.
  After the `small()` scale (0.72 or 0.75) the badge bars are about 1 px, and at vertical scale about 0.6 px, so they vanish; they carry no meaning, which is the right use of such a detail, but the check would make that explicit through a "detail" group.

### 6. A shadow and light recipe, checked as a shape (effort: small)

- Rule: one light, from the upper left: a floor or desk prop gets the `shadow()` contact shadow (three stacked ink ellipses, widest faintest, centred on the `rest` anchor's x and on its y); a wall prop gets an offset ink rectangle at +8 px right and +10 px down at 0.07 to 0.08 opacity; nothing else is a shadow.
- Sources: IBM "keep the direction, or source, of light consistent within your illustration or set of illustrations" and "flat shadows have sharp edges, where gradient shadows fade", applied consistently within a set [P1]; ServiceTitan "strategically placed shadows" without numbers [P7].
  Nobody states a shadow offset or opacity, so these values are copied from what `make_props.py` already does.
- Check: the `shadow` group holds only ellipses or one rect filled with `var(--ink)`; its centre x is within 10 percent of the `rest` anchor's x; total opacity at most 0.25; group stays inside the viewBox.
- Today: this is the item the shipped props already keep best: floor props use the same three-ellipse recipe (opacities 0.06, 0.07, 0.09), the whiteboard and pinboard share the same offset (+8, +10, 0.08 and 0.07).
  The risk is the new set: a kitchen drawn by another pass will use a blur filter or a hard offset (design-floor.md already bans hard offset shadows).

### 7. Meaning by shape and outline, not by adjacent fill; checked contrast on three sample themes (effort: medium)

- Rule: a state that carries meaning (locked, open, page left) differs by shape or by an element with 3:1 against what is behind it, never only by a fill step; the check renders the tokens for three sample themes (a light, a dark, a bright-accent brand) and computes the contrast of each flagged group.
- Sources: WCAG 2.2 SC 1.4.11 asks 3:1 for "parts of graphics required to understand the content", with purely aesthetic graphics and graphics whose information is available elsewhere exempt, and says a dark border "is considered to be subsumed into the color closest in brightness" [P10].
  Whether a prop is "required to understand the content" depends on the video's narration, so the check can only flag the declared meaning groups.
- Check: tag the meaning shape with `data-meaning` (the padlock, the page in the tray); resolve `color-mix` in srgb per sample theme; compute (L1+0.05)/(L2+0.05) [P10] against the shape's neighbour.
- Today, my computation (sample tokens in each theme listed under B.3): the ink outline against any fill is 7 to 10:1, so shapes are always bounded; adjacent fills of one ramp are 1.1 to 1.5:1 (wood against wood-light 1.29, tint against tint-light 1.31, wall against floor 1.76).
  The locked screen's white padlock on its deep accent is 10.8:1 on the light theme and 5.3:1 on a yellow brand, so it passes; the accent used as a signal against paper is 1.58:1 on a yellow brand and would fail.
  Meaning that rests on accent colour alone is the one real WCAG risk (the printer's panel light, the drawer's lock key).

## The one-page set brief (fill in before drawing a new set)

Put it in `assets/sets/<name>/BRIEF.md`; it is read by the agent before it writes a line of drawing code.

```
SET BRIEF: <name>                                  date:      author (agent or person):
1. Story        what the set is for (one sentence); which scenes and states it must support (list).
2. Scale        px_per_m = <n> (default 320, from the starter people at 1.75 m); camera: front-facing,
                floor line at y = <n>, wall seam at y = <n>; canvas 1920x1080; one set size only.
3. Cast of props  table: name | real size w x h in m | legibility 1.0-2.5 (why) | slot | states.
                  Reuse office props where they fit (door, whiteboard, phone, badge, papers, sticky-note).
4. Palette      tokens only: paper, ink, accent, muted; ramp names and the percents you use (from the ladder
                in prop-style.md); at most 24 tints in the set; no hex; skin and hair stay in person.py.
5. Line         outline weights 5 / 3 / 0 (from the stroke ladder); round joins and caps; radius ladder.
6. Light        one light, upper left; contact shadow recipe; wall offset shadow +8/+10.
7. Detail       level: how many shapes per prop (target range from the office set: about 20 to 60);
                what is "text" (grey lines at 3 px, never legible words); what you will not draw.
8. Meaning      list of meaning-carrying shapes (data-meaning) and how each differs by shape not colour.
9. Reference    the three office props the new ones must sit next to (for example desk, door, monitor);
                render all props of the new set in one contact sheet next to those three.
10. Done when   prop.py check passes on every prop and on the set; style check passes (strokes, tints,
                size, features); the contact sheet is reviewed against the visual checklist (section C);
                dark and light sample themes both rendered and looked at.
```

## A. How published systems define consistency

The honest finding first: few public systems publish numbers for illustration (as opposed to icons); the best-documented one is IBM's, and its numbers live in images or in the page text of the design-language site, which I read from the site's own source files.

### A.1 IBM Design Language, illustration (the most complete) [P1, P2, P4]

- Three styles (line, flat, isometric), each with its own grid: line style a 4px grid, flat style an 8px grid; both "building off of the 2x Grid" [P1].
- Line weights: "a very limited set of line weights", "no more than four weights within a single illustration", and do not mix weights that are too similar; the page shows a spacing guide between weights only as an image, so I could not read its numbers [P1].
- Minimum shape: "All objects within a flat style illustration should be at least 8px wide or tall", and any space between shapes also at least 8px; when shapes layer, "at least an 8px safe area" so they clearly intersect [P1].
- Angles: 15, 30, 45, 60, 75 and 90 degrees preferred; curves from quarter circles, semicircles and full circles; organic Bezier curves only on top of basic shapes [P1].
- Corners: rounded corners and nested radii follow "specifications" shown as images, whose numbers the page text does not state [P1].
  A search summary of the IBM and Carbon pages says not to mix corner radii in nested shapes (search, [S]).
- Colour: start from the IBM palette; monochromatic (tints of one hue), analogous with "two to three hues" ("additional colors ... should be avoided"), complementary used only as accents; "be cautious using blues" where UI buttons are blue; orange and yellow are reserved for alert colours; additional colours "limited to specific use cases, such as skin tones" [P2].
- Transparency: use opaque shapes, avoid "transparency and multiply", and show transparency by swatches or gradient steps [P1].
- Light and shadow (isometric): "keep the direction, or source, of light consistent within your illustration or set of illustrations"; shadow types are flat (sharp edges) or gradient (fade) and must be applied consistently within a set that "work[s] together" [P1].
- Perspective: isometric on a grid based on an equilateral triangle, snapped to grid; flat style is front-facing with no stated projection [P1].
- People: "an eight-head-high construct", "realistic proportions with minimal detail", neutral expressions, and a People palette (Rose and Almond hues) "reserved specifically for skin, hair and nails" that "shouldn't be considered as an extension of the main IBM color palette" [P4].
- Accessibility: if an illustration conveys information not in the text, "the main concepts must meet 3:1" [P2].
- Canvas: 16:9, 4:3, 3:2, 2:1 and 1:1 "correspond well to the resolution, scale and line weights" [P2].
- Briefing: the toolkits (`.ai` files with the grid layer) are the brief; the pages route by "intent" (featured or supportive) and say a spot illustration "must be easily read ... at glance" [P2].

### A.2 GitLab Pajamas [P3]

- Product illustration frames are 288, 144, 72 and 36 px square, each for a use (feature promotion, empty or error state, banner, a piece to combine) [P3].
- Principles: "less is more", "light and airy", helpful; illustrations are one-to-many, so one piece serves several uses; a Figma library of small components is combined into larger ones [P3].
- Brand illustration: one stroke weight per asset, 2px for digital and 15px for large print; a single rounded corner radius about 25 to 30 percent of the square's width, and 5 to 10 percent when all corners are rounded; detail must be purposeful [P3b].
  The page states no shadow style, perspective or scale rule (I read it for those and it has none) [P3b].

### A.3 ServiceTitan Anvil illustrations [P7]

- All strokes uniformly 2pt; heavier strokes only when "noticeably thicker, leaning towards a shape rather than a line"; corner radii on even numbers (2, 4, 6, 8 px).
- A primary tone plus a secondary accent per illustration; depth from layers at varying opacity or slightly darker shades, 50 percent given as the example; "the foundation is flat, with no skewing or angling of shapes", depth by overlap; textures "rarely used".
- No stated tint steps, shadow numbers, highlight rule or scale against people; the page itself says shadows are "strategically placed" only.

### A.4 Atlassian, Synology, ServiceNow, Mutual of Omaha

- Atlassian's illustration page states purposes (colourful spots for emphasis, neutral for common tasks, low-fi UI from "basic shapes, sharp corners, and mostly gray tones") and routes new or complex work to a brand team; line, scale and perspective rules are in an Atlassian-only library [P13].
- Synology: palette of 10-step scales (gray, blue), gray sets the tone and blue highlights, shades add depth, other families "sparingly"; no stroke, shadow or perspective numbers [P8].
- ServiceNow Horizon "Creating illustrations" returned HTTP 403 to my fetch, so a search summary's claim that it ties strokes to accessibility is unverified [S].
- Mutual of Omaha: spot illustrations with rounded line ends at 1 to 2 pt and one line at 3 pt, a white area and a grey circle; I only have this from a search summary (fetch failed) [S, search].

### A.5 Icon systems (strictest numbers, useful as a model for rules)

- Lucide: 24x24 canvas, 1px padding, 2px strokes "centered on their paths", "Don't mix stroke widths", round caps and joins only, radius 2px on shapes of 8px or more and 1px below 8px, gaps of at least 2px, sharp corners where more than two lines meet [P5].
- Fluent 2: stroke tokens thin 1px, thick 2px, thicker 3px web and 4px mobile, thickest 4px web and 6px mobile; corner radius 4px by default, 2px for shapes under 32px, 8px or 12px for large components; "use the listed radius tokens to round the caps of strokes"; "avoid square stroke caps"; and strokes scale with the element so "the visual weight feels consistent" [P6].
  The Fluent 2 icon page itself states no stroke value; a search summary gives 1.5px for Windows icons (search, [S]).
- Material system icons (2dp stroke, 2dp exterior corner radius, 24dp grid with a 20dp live area, 18dp keyline square): my fetch of the page returned only its title, so these numbers are from a search summary [S].

### A.6 Open illustration libraries

- Open Peeps and Humaaans are mix-and-match component sets; Open Peeps is CC0 and unDraw is free to use without attribution, but not to redistribute (search, [S]).
  I found no published style-consistency rules for them beyond the licence terms; consistency comes from one artist and one component kit.

### A.7 What the systems have in common (my reading)

- A published rule is almost always one of: a count (one stroke weight, at most four, two or three hues), a minimum (8px, 2px), a ladder (even radii, 10-step scales) or a role (blue highlights, skin only from the people palette) [G].
- Perspective is chosen once per style (flat front-facing, or isometric on a grid) and never mixed inside a set [P1, P7].
- Shadows are consistent within a set, and one light source is the stated rule [P1].
- Nobody puts a prop-to-person ratio in public text; scale is solved by one grid or by drawing everything against one character, which is what IBM's eight-head figure and the game-art PPU practice do [P4, P11].

## B. Colour from four tokens

### B.1 A ladder per token, with a role per step

- Radix Colors names the model: 12 steps, steps 1 and 2 for app backgrounds, 3 to 5 for component backgrounds, 6 to 8 for borders, 9 and 10 for solid fills, 11 and 12 for text; steps 11 and 12 are "guaranteed to Lc 60 and Lc 90 APCA contrast" on a step 2 background of the same scale [P9].
- showhow's ladder has no names: 0.12 muted wall, 0.22 muted wall-low, 0.42 muted wood and so on appear as raw percents in code.
  Proposal: name the steps by role (`wall`, `wall-low`, `floor`, `wood`, `wood-light`, `wood-dark`, `shade`, `tint`, `tint-light`, `tint-deep`, `metal`, `metal-dark`) and let the style module hold the percents; a new set picks from those roles, which stops a kitchen using 17 percent where the office used 16 [G].
- IBM says monochromatic schemes of "tints and tones of a single hue" look "logical, systematic and engineered", and analogous schemes should stay at two to three hues [P2]; with four tokens, `muted` and `accent` ramps plus ink and paper is a monochromatic-plus-accent scheme by construction.
- Depth by darker shade of the same ramp, not by black overlay: ServiceTitan uses "slightly darker shades" or layered opacities [P7]; IBM prefers swatches over transparency [P1].
  `make_props.py` uses both: darker ramp steps (`WOOD_DARK`) and ink overlays at 0.25 to 0.35 (`WOOD_SHADE`).

### B.2 Mixing mechanics

- `color-mix(in srgb, var(--a) p%, var(--b))` is standard CSS Color 5 syntax; the spec text says percentages are 0 to 100, omitted ones share equally, and with no method given the mix is Oklab [P14].
  If percentages sum below 100 the result is made transparent by the remainder (so `color-mix(in srgb, var(--ink) 30%, transparent)` is legal, but a missed second colour is not).
  The page I fetched labels it a W3C Working Draft; I did not check browser support, which the render engine (Chromium) would need [P14].
- Why srgb and not oklab here: the shipped drawings use srgb throughout; changing the method re-colours everything, so freeze it in the style module [G].

### B.3 Contrast between adjacent fills

- WCAG's 3:1 applies to parts of a graphic needed to understand the content; it says a dark border "is considered to be subsumed into the color closest in brightness" [P10].
  So an ink outline carries the shape boundary on any fill, and fills may differ softly.
- My computation (WCAG 2.2 formula (L1+0.05)/(L2+0.05) [P10]) with three sample token sets: light (#FFFFFF, #111827, #2563EB, #6B7280), dark (#0F172A, #F1F5F9, #60A5FA, #94A3B8), bright-brand (#FFFBE6, #1A1A1A, #F5C400, #7A7A52) as paper, ink, accent, muted [G]:
  - ink outline against a wood fill: 10.1, 7.2 and 9.9:1; against paper 17.7, 16.3 and 16.7:1.
  - adjacent fills of one ramp: 1.1 to 1.5:1; the wall and floor 1.7 to 2.3:1.
  - the accent against paper: 5.2, 7.0 and 1.58:1.
  - muted against paper: 4.8, 7.0 and 4.3:1.
- So a bright-accent brand (yellow, lime) cannot use accent as the only signal on a light paper; shape, an ink outline or an ink mark must carry it.

### B.4 Dark themes

- Everything in the set derives from `paper` and `ink`, so a dark theme (paper dark, ink light) inverts the ladder; Radix says to map the app background to step 1 or 2 in dark mode with the same step roles [P9].
- Risks in the shipped props [G, from reading the code, not rendered on a dark theme]: shadows are `var(--ink)` ellipses at 6 to 9 percent, so on a dark theme they become light glows rather than shadows; `DARK = mix(ink 88, muted)` for bezels becomes light grey, so the monitor looks like a white device; ink-overlay shading (`WOOD_SHADE`) lightens instead of darkening.
  A check cannot catch this without rendering; the style sheet should say "shading and shadows use `--shade` (a fixed mix toward `--ink` on light and toward `--paper` on dark)" and the style module would need a theme-aware shade token, which the four-token theme does not give.
  I did not render a dark theme (see "Not checked").

### B.5 People outside the brand palette

- IBM keeps skin, hair and nails in a People palette that is "not ... an extension of the main IBM color palette" [P4].
- showhow already does this: `person.py` holds `SKIN`, `HAIR` and `CLOTH` as fixed hex colours and only the accent sits on one small thing per role (`person.py` lines 9 and 26 to 30).
  The prop contract forbids hex in props, which is right, with one gap: a prop that shows a person (a framed photo, an ID badge portrait) must call the `SKIN` and `HAIR` constants, which the contract does not allow today; the badge draws its portrait in `TINT_DEEP`, so a new "doctor's ID card" would need a decision [G].

## C. What can be checked mechanically

### C.1 Checkable on the SVG (proposed `prop.py check` additions)

| Rule | How | Cost |
|---|---|---|
| Effective stroke width in the ladder | parse tree, multiply `scale()`; compare | low |
| At most 3 stroke widths per prop | count distinct | low |
| Distinct `color-mix` triples per prop and per set | regex, as `TINT` already does | low |
| Percent on the ladder, method is `srgb` | regex | low |
| Opacity only on allowed groups | tree walk | low |
| Smaller side of a shape at least 8 (detail 3) | element attributes, path bbox | low to medium |
| Drawing bbox against `size_m` and `px_per_m` | shape extents, transforms | medium |
| Outline present on shapes over 20x20 px | `stroke` not none | low |
| Shadow group shape and position | tree walk | low |
| Contrast of `data-meaning` shapes on 3 sample themes | resolve mixes, WCAG formula | medium |
| Anchors inside viewBox, `rest` at the lowest shape edge | geometry | low |
| Shape count per prop in a band | count | low |

- Path bounding boxes need a path parser (the SVG path grammar has arcs and relative commands); a small dependency such as `svgpathtools` or `svg.path` would be the cost, otherwise only `rect`, `ellipse` and `circle` are measured.
  Not checked in this research: which parser is available in showhow's `uv` project, or its licence [G].
- The effective stroke needs transform handling; `vector-effect="non-scaling-stroke"` would change that arithmetic and should be banned in the contract [G].

### C.2 Needs a visual review

- Whether a prop "feels like" the set: proportion of parts, balance, silhouette read at a glance.
- Perspective consistency: the office set draws a surface band "seen from a little above" on every top (desk, cabinet, laptop deck, papers); a new prop with a flat front or a true 3/4 view is invisible to any attribute check.
  Review step: render the new prop on a contact sheet beside `desk`, `monitor` and `door` at 100 percent and at 56 percent (vertical scale).
- Level of detail: a count band (item 5) catches only extremes.
- Visual checklist for the review (each answer yes or no): same outline weight beside the reference props; same top-view angle; shadow looks like the same light; no colour that is not from the ladder; legible at 56 percent; nothing meaning-bearing is colour-only; the silhouette reads without the interior.
- This follows IBM's approach, where the toolkit and examples carry what text cannot (angles, nesting radii are images on the page) [P1].

### C.3 Contents of the style sheet an agent reads before drawing

`references/prop-style.md`, under about 80 lines:

1. The first instruction: "`from propstyle import ...`; write nothing in `style=` by hand."
2. Numbers: stroke ladder, radius ladder, minimum shape and gap, tint ladder with names, opacity allowlist, `px_per_m`, the shadow recipe, the light direction.
3. The perspective: front view, surfaces seen from slightly above with a band of X px (desk `SURFACE = 26` as the model).
4. The anatomy: outline, body fill, one shade, one highlight, one accent mark; detail groups and "text" lines.
5. Three annotated examples to copy (a floor prop, a desk prop with two states, a wall prop), as file paths.
6. What to do when a prop does not fit: put the exception in `prop.json` `notes`, never loosen the check.
7. The visual checklist of C.2 and the contact-sheet command.
8. The per-video prop rule: write it in `<composition>/props/<name>/` with the same module; a prop used in a second video is proposed for the library, not copied.

## D. Scale and proportion

- Unity's guidance for 2D: choose "one PPU for most of the asset in your project", match "1 Unity unit to 1 meter", with deviations allowed (a lower PPU for large backgrounds); a worked example gives 1080px / 10 units = 108 PPU [P11].
  That is the declared pixels-per-metre in item 4.
- A Game Developer article on adventure-game object scale uses a 180 cm standing figure and a seated one as rulers, places furniture and openings against them, keeps the figure fixed, and allows unnatural sizes for artistic goals [P12].
  That is the contact-sheet review: draw the new prop next to a person.
- Skul: The Hero Slayer is reported to use 32 PPU with 32x32 tiles (search, [S]).
- IBM's people are "eight-head-high" for illustration; showhow's three people styles are about 5, 2 and 6.5 heads tall (`person.py` lines 36 to 38), so there is no one "human" to scale against; the set's `px_per_m` must name which style it assumes [P4, G].
- Real-world dimensions of furniture and fittings (desk height, door height and width, monitor size) are my general knowledge; my attempt to read the ADA 2010 Standards page for work-surface and door figures did not reach those sections, so they are unverified [G].
  A kitchen, warehouse or ward needs a dimension table in the set brief (counter 0.9 m, pallet 1.2 by 1.0 m, hospital bed 2.0 by 0.9 m are typical figures from memory, unverified) [G].

## Not checked

- Material Design icon numbers (2dp stroke, 24dp grid), Fluent icon strokes, Atlassian icon 1.5px and Mutual of Omaha rules came from search summaries; the pages were JavaScript-rendered, blocked or timed out.
- IBM's rendered pages did not load in my fetch tool; I read the page text from the design-language-website repository's `.mdx` files (the site's own source, read 2026-12-08); radii and line-weight spacing numbers there are in images I did not open.
- ServiceNow Horizon (HTTP 403), Shopify Polaris, Salesforce Lightning and Mailchimp illustration guidelines were not reached or not found.
- No dark theme or vertical (1080x1920) render of the office set was made; the dark-theme risks in B.4 and the vertical feature sizes in item 5 are computed from the code.
- Stroke and contrast numbers on the sample themes are my computation with invented sample colours, not showhow's theme files.
- SVG and CSS specifications for `stroke-width` under transforms and for `vector-effect` were not re-read; the arithmetic in item 2 is standard behaviour, unverified here.
- Real-world furniture dimensions, and the 1.75 m and 320 px/m assumption for people, are unverified; the 560px figure is a code comment in `make_props.py`, not a rendered measurement.
- Path bounding-box tooling for the check, test coverage and runtime of the proposed checks were not examined.
- No published system was found that states a prop-to-person ratio, a shadow offset or a tint count; those proposals are mine.

## Sources

Local files read 2026-12-08: `skills/showhow/assets/props/make_props.py`, `skills/showhow/scripts/prop.py`, `skills/showhow/scripts/person.py`, `skills/showhow/references/characters.md` ("Props and the office set"), `skills/showhow/references/design-floor.md`, the generated `assets/props/*/prop.svg`, `assets/sets/office/set.svg` and `set.json`.
Measurements marked "computed" were run over those SVGs with a throwaway Python script (not committed).

- [P1] IBM Design Language, illustration: flat, line and isometric style pages (source `.mdx` from github.com/carbon-design-system/design-language-website, `src/pages/illustration/`; published at https://www.ibm.com/design/language/illustration/flat-style/design and siblings). Read 2026-12-08.
- [P2] IBM Design Language, illustration tips and techniques: https://www.ibm.com/design/language/illustration/tips-and-techniques (source `.mdx`, as above). Read 2026-12-08.
- [P3] GitLab Pajamas, product illustration: https://design.gitlab.com/product-foundations/illustration. Read 2026-12-08.
- [P3b] GitLab Pajamas, brand illustrations: https://design.gitlab.com/brand-design/visual-design-brand-illustrations. Read 2026-12-08.
- [P4] IBM Design Language, illustration people (source `.mdx`): https://www.ibm.com/design/language/illustration/people. Read 2026-12-08.
- [P5] Lucide icon design guide: https://lucide.dev/guide/design/icon-design-guide. Read 2026-12-08.
- [P6] Microsoft Fluent 2, shapes: https://fluent2.microsoft.design/shapes. Read 2026-12-08.
- [P7] ServiceTitan Anvil, illustration foundations: https://anvil.servicetitan.com/docs/kits/illustrations/foundations.md. Read 2026-12-08.
- [P8] Synology design, illustration: https://design.synology.com/elements/illustration. Read 2026-12-08.
- [P9] Radix Colors, understanding the scale: https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale. Read 2026-12-08.
- [P10] WCAG 2.2: Understanding SC 1.4.11 Non-text Contrast https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html; contrast-ratio formula fragment from https://www.w3.org/TR/WCAG22/ (glossary not reached). Read 2026-12-08.
- [P11] Unity blog, choosing the resolution of your 2D art assets: https://unity.com/blog/engine-platform/choosing-the-resolution-of-your-2d-art-assets. Read 2026-12-08.
- [P12] Game Developer, HOPA adventure game art: how to set the right object scale: https://gamedeveloper.com/design/hopa-adventure-game-art-how-to-set-the-right-object-scale. Read 2026-12-08.
- [P13] Atlassian design system, illustrations: https://atlassian.design/foundations/illustrations. Read 2026-12-08.
- [P14] W3C CSS Color Module Level 5, color-mix(): https://www.w3.org/TR/css-color-5/#color-mix (first 100,000 characters only; reported as a Working Draft). Read 2026-12-08.
- [S] Search-result summaries only (2026-12-08): Material system icons https://material.io/design/iconography/system-icons.html; Atlassian icon system https://atlassian.design/foundations/iconography; Microsoft icon blog https://medium.com/microsoft-design/developing-an-open-source-icon-system-at-microsoft-b1796315df9f; Mutual of Omaha https://design.mutualofomaha.com/brand-standards/illustrations; ServiceNow Horizon https://horizon.servicenow.com/workspace/foundations/illustrations/creating-illustrations; Skul PPU (Unity blog, search result); Open Peeps, Humaaans, unDraw licences (https://openpeeps.com, https://undraw.co).
