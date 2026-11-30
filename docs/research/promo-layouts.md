# Promo layout menu for showhow promo mode

Researched 2026-11-30.
Builds on `promo-motion-toolkits.md` (brag, toolkits) and `promo-craft.md` (script, benefits, hook); those are not repeated.
Scope: scene LAYOUTS (how type, product screen, number and brand are composed) so that no two consecutive scenes look alike.
Motion already decided and assumed here: push-in zoom with dim (no highlight rings), count-up numbers, one 3D tilt hero shot, whip transitions on the beat, kinetic word-highlight captions, word-by-word hook, whooshes and riser, logo sting.

## Read this first: evidence quality

- Registry names, descriptions, tags and the `add` flow: read from the installed skills and from the HyperFrames repo manifests (`registry.json` and each `registry-item.json`) on 2026-11-30.
  I did not install or render any block, so "implements this layout" means "its manifest description fits", not "I saw it work".
- brag tone presets and plan format: read from the brag repo (`tones.md`, `step-2-plan.md`).
  brag has no layout vocabulary of its own; it only has tone presets and a scene-count rule.
- Public SaaS videos: I could not watch any video and no page was read in full.
  The Linear, Vercel, Raycast, Arc, Notion and Stripe patterns below come from web-search summaries of third-party blogs (mostly advids.co), which read like generalised analyses.
  Treat them as pattern ideas, not as facts about those companies.
  Before turning any of them into a hard rule, watch the video with a stopwatch.
- Scene timings in the recommended plan are my budget for 56 s, not a measured script.

## 1. What the sources give us

### 1.1 Local house rules that constrain layouts

From `hyperframes/references/types/launch.md`:

- Real UI, never a mockup; the product's own screens or clearly labelled placeholders.
- Establish the workspace, isolate the action at 1.6-2x its real size, return the result.
- Text stays at least 26 px at 1080p after any push.
- "Never a small window in the middle of an empty canvas."
- "Never product UI tilted in 3D."
- Tells to avoid: a feature list as three cards, a title over a dimmed screenshot, the logo docked in a corner.
- End card: mark lands in the last 5-10% of the film, lockup 15-30% of frame width, then the CTA held 1.5-3 s.

Conflicts with Beer's decisions, both resolved here:

- Beer wants one 3D tilt hero shot, which `launch.md` forbids.
  Resolution: allowed once per video, on the real screen, tilt at most about 12 degrees, settling to flat (0 degrees) before any number or label must be read, and logged as a labelled exception in `promo.md`.
- Beer wants a push-in with dim over a screenshot, and `launch.md` lists "a title over a dimmed screenshot" as a tell.
  Resolution: the dim is a spotlight on a real region that the camera pushes into, never a flat dim under a title.
  The layout "Full-bleed screen with floating headline" below must not be a dimmed screenshot plus a centred title.

From `hyperframes/references/types/vertical.md` (9:16):

- Safe area on 1080x1920: 288 to 1248 px from the top and 120 to 888 px across, narrowing to 780 px below 840 px where the TikTok action rail widens.
- Outside it only texture or decoration; `npx hyperframes check` warns with `outside_safe_zone`; `--safe-zone tiktok|reels|shorts` checks one platform.
- Recompose, do not squeeze: one subject, centred, stacked.
- Titles about 1.35x landscape; nothing read under 28 px; about 5 English words per claim line.
- Shots of 1-2 s, a new beat every 2-4 s, frame 0 is the hook, never black or a logo.

From brag (`promo-motion-toolkits.md`): vertical reading content between about 13% and 80% of height; stricter of the two wins, so use the HyperFrames band.

From `promo-craft.md`: cards under 7 words; hold a screen 5-7 s in the benefits; one result per benefit, shown and spoken; start state, action, result state.

### 1.2 brag layout and tone presets

brag does not define layouts.
It defines seven tones that change scene count, hold time, type personality and transition style.
Useful as a layout tone dial:

| Tone | Scenes | Hold | Type | Transition | Layout bias |
|---|---|---|---|---|---|
| default | 4-5 | 3-5 s | mixed case, comfortable | crossfade or slide | any, balanced |
| polished | 3-4 | 4-6 s | light, generous tracking | slow crossfade 0.6-0.8 s | full-bleed, sparse type, big holds |
| yc-parody | 4-5 | one claim per scene | sentence case, mono for data | hard cut, 0.2 s crossfade | big-number, flat data |
| chaotic | 6-8 | under 2-4 s | ALL CAPS, tilted, oversized | hard cut, flash, zoom cut | kinetic type, grids |
| deadpan | 3-4 | 4-7 s | large, sparse | very slow crossfade | one thought, empty space |
| cinematic | 4-5 | 3-5 s | caps, full-bleed, big scale | dramatic wipe | full-bleed, big type |
| app-store | 4-6 | feature cards | clean | clean reveals | grid, device, cards |

For this B2B SaaS promo: `polished` or `app-store` pacing, with the 56 s length stretched to about 7 scenes of 4-12 s each.
brag's own window is 15-25 s, so the 56 s length needs an explicit duration, which brag allows.
brag's "highlight" rule (one idea per scene, no bullets, no lists) is the reason the 3-benefit section must vary layout per benefit instead of stamping one card three times.

### 1.3 Public examples: patterns only (low confidence, search summaries)

- Linear: real UI stays full screen and flat, scales straight in to one task row; flat 2D signals speed. (Moonb, advids.co)
- Notion: one block of kinetic text dead-centre in fast scenes; a Z-axis push into a dark void on a "problem" word, then a bright reveal; pans across a canvas; three coloured multiplayer cursors.
- Vercel: kinetic text riding 3D shapes; zooms deep into one component to crop noise; ends by zooming out to a finished result; snap-without-bounce UI motion.
- Raycast: almost no marketing type, the product's own command bar is the text; a tilt only to catch a simulated light sweep; whip-pans along X or Y instead of cuts; near-black canvas with one accent.
- Arc: typing effect tied to cursor movement; frosted blur over non-essential menus so one control reads.
- Stripe: type placed behind UI layers so the camera flies through it; UI layered in depth with strong background blur; a continuous zoom from a 3D globe into a 2D dashboard; mono overlays in the left third so UI has the right.
- Figma (from `promo-craft.md`): one oversized control with the pointer on it.

The layouts below are my abstractions of these patterns, not copies.

## 2. The menu: 12 layouts

Short codes are used in the plan.
"Registry" lists what implements or helps; every name is from the manifest, and section 4 has the install line.
Motion cites only the already decided motion set, plus the registry primitive.

### L1 - FB: Full-bleed screen with floating headline

- 16:9: the real screen fills the frame edge to edge, pushed in on one region, everything else dimmed to about 35% so the region is the only bright thing; a 3-6 word headline floats in a clear gutter (top-left third), no panel behind it.
- 9:16: screen fills the safe band, headline above it inside the band, region pushed into the middle third.
- Roles: benefit, proof.
- Placement: screen is the background, headline small and quiet, key number floats as a chip next to the pushed region, not over it.
- Registry: `ui-focus-zoom` (zoom and pan to an anchored region, optional soft halo, so set the halo off per Beer's no-rings rule), `cursor-zoom-follow` (auto-zoom to clicks), `push-in`, `vignette`, `per-word-rise` for the headline.
- Motion: push-in with dim, count-up on the chip, whip out on the beat.
- Watch out: this is the layout closest to the `launch.md` tell "title over a dimmed screenshot"; the zoom must land on a real region and the UI must act (a row sorts, a bar fills), not freeze.

### L2 - SP: Split screen

- 16:9: 40/60 vertical split; type column (headline, number, one line) on one side, screen at 1.6x on the other, deliberately bleeding off the edge so it is not a small window.
- 9:16: horizontal split, type top (about 35%), screen bottom (about 55%), both inside the safe band.
- Roles: promise, benefit.
- Placement: number sits at the seam, large, in the type column; screen is cropped, not whole.
- Registry: `mk-specs-list` (rows slide in over a board), `mk-callout-highlight` (word-by-word emphasis driven by one scalar, syncs to voiceover), `browser-device-stage` for the screen slot, `mk-background`.
- Motion: whip onto it, per-word emphasis, count-up.
- Watch out: this is the default the user finds boring; use at most once, and flip the side from any earlier use.

### L3 - BN: Big-number hero

- 16:9: the figure fills 60-70% of the frame height in a heavy weight; the real screen is a small, sharp crop in a corner or under the figure at about 25% of the frame; unit and one-line label under the figure.
- 9:16: figure fills the safe-band width (about 760 px wide), screen crop below it, label under that.
- Roles: benefit, proof; best when the number is the story.
- Placement: number dominates, screen proves it; the crop must show the source of the number (the file list, the row), not decoration.
- Registry: `mk-progress-stat` (big numeral, count-up, thin progress track, label, caption), `count-up`, `number-wheel`, `number-pop-in`, `mk-usage-arc` (gauge variant), `pull-back-reveal` (stat detail first, then pull back to the surrounding dashboard).
- Motion: count-up with a settled scale pulse; riser peaks as the figure lands; `beat-accent` on the landing.
- Watch out: the small screen crop breaks the `launch.md` "never a small window in empty canvas" rule unless the crop is real, at least 1.6x size and tied to the number.

### L4 - T3: 3D tilt device or browser mockup (the one hero)

- 16:9: the real dashboard in a browser or window frame, tilted about 10-12 degrees on Y and X with soft perspective, floats in on the beat, light sweep across the glass, settles flat for the read; product name large behind or beside it.
- 9:16: frame centred in the safe band, tilt on Y only, name above in the band.
- Roles: promise (product reveal).
- Placement: screen is the hero; headline or name behind it in oversized low-contrast type for depth; no number.
- Registry: `browser-device-stage` (browser, window or phone chrome with a screen slot, one settle, a readable hold, an optional screen swap), `ui-3d-reveal` (block, perspective 3D reveal of UI), `device-frame-stage`, `multi-device-splay` (phone, tablet, desktop fan), `parallax-device-dive` (camera pushes through the screen into the UI), `tilt-card`, `gloss-sweep` and `light-sweep-pass` for the sheen, `mk-emphasis-type` for the oversized background word.
- Do not use `vfx-iphone-device` (15 s, GLTF phone and MacBook models, heavy) or `app-showcase` (fitness phones): wrong device and wrong length for a desktop dashboard.
- Motion: whip in on the beat, brief tilt, settle flat, then `parallax-device-dive` or a push-in to hand over to the first benefit.
- Watch out: exactly once per video (Beer's decision); log it as an exception to `launch.md`.

### L5 - FN: Stacked cards fanning in

- 16:9: three to five real UI cards (a table, a chart, a panel) stacked and fanning out left to right with slight rotation and depth, each card a real component crop.
- 9:16: fan vertically, cards overlap down the band, top card largest.
- Roles: promise (breadth), proof (volume), recap.
- Placement: cards are the visual; a single line of type above; number optional on the front card.
- Registry: `spring-stack-shuffle` (stack reshuffles on cues with real mass), `camera-rig-depth-stack`, `multi-device-splay`, `split-tilt-cards` (two mirrored cards, compare), `grid-card-assemble`.
- Motion: fan in on a beat, shuffle on the next beat.
- Watch out: a "feature list as three cards" is a `launch.md` tell; only fan cards that are real screens, never generic icon cards.

### L6 - KT: Kinetic type full screen (no screen)

- 16:9: one phrase fills the frame, words slam or slide in one at a time on a flat or gradient background; the pain word is highlighted; no product, no logo (logo from frame 1 as a tiny mark is allowed by `promo-craft.md` but optional).
- 9:16: same, three or four lines stacked, 5 words per line maximum, titles 1.35x.
- Roles: hook, promise line, CTA line.
- Placement: type is everything; the number if any is one of the words.
- Registry: `kinetic-center-build` (words push the growing phrase left, lock centred), `kinetic-type-swap` (one slot rolls through alternatives), `headline-slam`, `per-word-rise`, `per-word-crossfade`, `text-match-cut`, `type-match-cut`, `caption-kinetic-slam` (single-word full-screen), `shutter-slam`, `mk-emphasis-type`, `overwhelm-surround` (notifications and tabs closing in on the type, pain pressure), block `hw-title` (handwritten, word-by-word sweep, calmer tone).
- Motion: word-by-word hook, whoosh per word, riser under the last word, hard whip out.
- Watch out: frame 0 must already show text; one line under 7 words.

### L7 - BA: Before/after or problem/solution split

- 16:9: two panels side by side or a vertical divider that wipes across and rests at the split; left muted (the problem, old number), right vivid (the fix, new number).
- 9:16: top muted, bottom vivid; the divider is horizontal.
- Roles: benefit (two-state numbers such as 46 to 27), hook variant, proof.
- Placement: each side carries its figure; the screen is full-bleed behind both, cropped to the relevant region on each side.
- Registry: `before-after-wipe` (persistent divider, configurable rest split), `comparison-split`, `split-tilt-cards` (mirrored book-open cards), `strikethrough-replace` (old figure struck, new revealed), `text-state-swap`, `count-up` counting down.
- Motion: divider wipes on the beat, old number counts down to the new one, dim the loser.
- Watch out: both states must be real, sourced values; the "before" side is never invented.

### L8 - ZR: Zoomed detail crop with a caption rail

- 16:9: the screen is cropped to one detail at 2x, the crop occupies about 65% of the width; a narrow rail (about 25% width, either side) carries a mono kicker, the key number and a one-line caption; the rest of the dashboard is visible dimmed at the crop's edges for context.
- 9:16: crop in the safe band's upper two thirds, rail as a strip under it, number large in the rail.
- Roles: benefit, proof.
- Placement: number in the rail, aligned to the crop's row or bar so the eye connects them.
- Registry: `ui-focus-zoom`, `cursor-zoom-follow`, `panel-reveal`, `card-resize` (compact card expands to detail), `state-chip-rail` (mono status chips advancing), `lt-clean-bar` or `lt-side-rule` as the rail styling, `count-up`.
- Motion: push-in with dim from the whole dashboard to the crop, count-up in the rail, caption highlights word by word.
- Watch out: unlike L1, the rail is fixed furniture; do not use L1 and L8 in adjacent scenes, they read alike.

### L9 - G3: Grid of glimpses (3 tiles)

- 16:9: three equal rounded tiles in a row, each a real screen crop with a one or two word label; they build in on three beats; optional hero-plus-two arrangement.
- 9:16: three tiles stacked, each about 28% of the band height, labels left.
- Roles: recap, CTA lead-in, proof of breadth.
- Placement: no per-tile numbers (they were already shown); the CTA capsule lands under or beside the grid.
- Registry: block `mk-placeholder-grid` (N-up media grid, 2-up, 3-up, hero plus two, staggered entrance), `grid-card-assemble`, `dynamic-grid` (grid background), `cta-close`, `cta-lockup`, `trust-strip` only when real customer logos exist (they do not for this promo, see section 6).
- Motion: tiles land on three consecutive beats, then a whip or hold into the end card.
- Watch out: three equal cards as the main benefit section is the exact tell the user dislikes; use only as recap.

### L10 - LS: Centred logo sting

- 16:9 and 9:16: the wordmark centred at 15-30% of the frame width (about 40-50% in 9:16 for legibility), one accent ring and one white impact frame, then dead still; URL or CTA below after the hold.
- Roles: end card, optional promise name drop.
- Placement: nothing else on screen.
- Registry: `logo-sting` (wordmark slams to scale, one ring, one impact frame, holds), `logo-brand-close` (letters cascade into a lockup, tagline and mono URL), block `logo-outro` (piece-by-piece assembly, glow, tagline, URL pill), `titlecard-lockup`, `store-badge-lockup`, `extruded-logo` (3D, heavier).
- Motion: logo sting audio on the slam, music thins or stops, hold 1.5-3 s.
- Watch out: use the brand's own logo file, not a redraw (`launch.md`).

### L11 - PB: Pull-back reveal (detail to whole)

- 16:9: starts on a tight crop of one number on the real UI, then one decelerating camera pull-back reveals the whole dashboard and the headline around it.
- 9:16: the same, the pull-back ends on a vertical composition (headline above, dashboard below).
- Roles: benefit (number first), promise (reveal the whole), proof.
- Placement: number first and large, then it becomes one element of a larger screen.
- Registry: `pull-back-reveal` (tight stat detail, then pull-back reveals headline and supporting cards), `parallax-unzoom`, `camera-dolly-zoom` (block, heavier), `cinematic-zoom` (shader transition block).
- Motion: count-up in the tight crop, pull-back on the beat.
- Watch out: not the same as L3; L3 keeps the number as the hero, L11 demotes it. Do not pair them back to back.

### L12 - OV: Overwhelm surround (problem pressure)

- 16:9: a calm central subject (the question or a file icon) surrounded by tabs, pings and duplicate file names accelerating inward; no product screen, or a blurred one behind.
- 9:16: pressure from the top and bottom edges of the safe band.
- Roles: hook (variant of L6 with a picture), agitate beat.
- Placement: type small and central; the surround is texture, so it may leave the safe zone.
- Registry: `overwhelm-surround`, `notification-pileup`, `notification-stack`, `scroll-feed`, `radial-surround`.
- Motion: surround accelerates on the riser; hard cut or whip at the drop into the promise.
- Watch out: keep to one line of readable type; do not combine with L6 in one scene.

### Quick role matrix

| Layout | Hook | Promise | Benefit | Proof | CTA | End card |
|---|---|---|---|---|---|---|
| L1 FB | - | - | yes | yes | - | - |
| L2 SP | - | yes | yes | - | - | - |
| L3 BN | - | - | yes | yes | - | - |
| L4 T3 | - | yes | - | - | - | - |
| L5 FN | - | yes | - | yes | - | - |
| L6 KT | yes | yes | - | - | yes | - |
| L7 BA | yes | - | yes | yes | - | - |
| L8 ZR | - | - | yes | yes | - | - |
| L9 G3 | - | - | - | yes | yes | - |
| L10 LS | - | yes | - | - | - | yes |
| L11 PB | - | yes | yes | yes | - | - |
| L12 OV | yes | - | - | - | - | - |

## 3. Recommended plan for this exact promo

Assumed timeline (56 s, my budget, adjust to the voiceover): Hook 0-5, Promise 5-11, Licences 11-23, Duplicate files 23-35, Adoption funnel 35-46, CTA 46-52, end card 52-56.
Seven scenes, seven different layouts, no consecutive repeat, and also no repeat anywhere in the video.

| Scene | Layout | 16:9 composition | 9:16 composition | Key figure |
|---|---|---|---|---|
| Hook (pain question) | L6 KT | Question fills the frame word by word, pain word highlighted, flat dark ground with grain; no screen | 4 stacked lines of up to 5 words, inside the 288-1248 px band | none |
| Promise (product name) | L4 T3 | Dashboard in a browser frame tilts in on a beat, product name oversized behind it, light sweep, settles flat | Frame centred in the band, Y-tilt only, name above; settles flat | none |
| Benefit 1 - Licences | L8 ZR | Licence table cropped at 2x with push-in and dim; right rail: mono kicker, "6 of 13" with count-up, one line | Crop in upper two thirds, rail strip below with "6 of 13" | 6 and 13 |
| Benefit 2 - Duplicate files | L3 BN | "6.7 GB" fills the frame, count-up; the duplicate list crop small in the lower corner, "27 files" in the label | "6.7 GB" at about 760 px wide, list crop under it, "27 files" line below | 6.7 GB, 27 |
| Benefit 3 - Adoption funnel | L7 BA | Funnel screen full-bleed; left half muted "46", divider wipes, right half vivid "27", 46 counts down to 27 | Top muted 46, bottom vivid 27, horizontal divider | 46 to 27 |
| CTA | L9 G3 | Three tiles recap the three screens on three beats, then the CTA capsule and URL | Three stacked tiles, capsule below, inside the band | none |
| End card | L10 LS | Wordmark sting centred, URL, hold 2 s | Same, wordmark about 45% of width | none |

Notes on the plan:

- Licences uses L8 instead of L1 so the first benefit already has a rail and a crop; L3 follows with a type-first look, so the three benefits are three different silhouettes: crop plus rail, number fills frame, two-state split.
- Adoption funnel is a before/after in shape (46 to 27), so L7 is the natural fit; a funnel narrowing from 46 to 27 can also be the divider position (the split rests at 27/46, about 59%) as a small data-true touch.
- Hook to Promise is the biggest jump (no screen to screen); the whip on the beat covers it, and it is the one place the shader `whip-pan` block (or the DOM `whip-pan-cut`) is worth the cost.
- Alternates if a scene fails review: Promise L5 FN (fan of three real screens, no tilt) if Beer drops the hero tilt; Licences L1 FB; Duplicate files L11 PB (tight "6.7 GB" then pull-back); Hook L12 OV.
- With these alternates still no consecutive repeats: Hook L12, Promise L4, Licences L1, Duplicates L11, Adoption L7, CTA L9, End L10.
- Format notes: for 4:5 (1080x1350) reuse the 9:16 composition with a wider band (about 920 px usable width) and the figure at about 85% of that; for 16:9 vs 9:16 a layout never changes, only its recomposition.

### Format specifics

| Format | Canvas | Usable area | Basis |
|---|---|---|---|
| 16:9 | 1920x1080 | keep type inside a 96 px margin; no platform UI | my assumption, standard title-safe practice |
| 4:5 | 1080x1350 | keep 64 px side margins, 120 px top and 160 px bottom clear | my assumption; no platform spec read |
| 9:16 | 1080x1920 | 288-1248 px down, 120-888 px across (780 wide below 840 px down) | `vertical.md`, checked by `npx hyperframes check` |

The 4:5 numbers are not verified against any platform; check one still before shipping.

## 4. Registry blocks and components to install

Install command: `npx hyperframes add <name> [<name> ...]` (or `--json` for the written files and the mount snippet).
In this environment run it through `node C:\Users\BeerdeVreeze\.claude\skills\hyperframes\scripts\plugin-cli.mjs add <name>` inside the project, as the registry skill specifies.
`add <tag>` installs every item with that tag, so prefer names.
Components land in `compositions/components/<name>.html` and are merged into a scene; blocks land in `compositions/<name>.html` and are mounted with `data-composition-src`.
Search is `npx hyperframes catalog --query "<english>" --json`; I searched the manifests directly, not the CLI.

### Minimum set for the plan in section 3

| Job | Name | Type | Layout |
|---|---|---|---|
| Hook words | `kinetic-center-build` | component | L6 |
| Hook emphasis | `per-word-rise`, `headline-slam` | component | L6 |
| Hero device | `browser-device-stage` | component | L4 |
| Hero reveal | `ui-3d-reveal` | block | L4 |
| Hero light sheen | `gloss-sweep` | component | L4 |
| Hero hand-over | `parallax-device-dive` | component | L4 to next |
| Push-in with dim | `ui-focus-zoom`, `push-in` | component | L1, L8 |
| Auto zoom to click | `cursor-zoom-follow` | component | L1, L8 |
| Caption rail | `lt-clean-bar` | block | L8 |
| Big number | `mk-progress-stat` | block | L3 |
| Count-up | `count-up` (with `number-pop-in` as an alternate entrance) | component | L3, L8, L7 |
| Pull-back | `pull-back-reveal` | component | L11 alt |
| Before/after | `before-after-wipe` (plus `strikethrough-replace`) | component | L7 |
| Grid | `mk-placeholder-grid` | block | L9 |
| Recap tiles | `grid-card-assemble` | component | L9 |
| CTA | `cta-close` | component | L9 |
| Logo sting | `logo-sting` | component | L10 |
| Lockup with URL | `logo-brand-close` | component | L10 |
| Whip on the beat | `whip-pan-cut` | component | transitions |
| Whip shader (optional, at most 2 shaders per video) | `whip-pan` | block | transitions |
| Beat hit | `beat-accent` | component | all |
| Captions (kinetic word highlight) | `caption-pill-karaoke` or `caption-highlight` or `caption-editorial-emphasis` | component | all |
| Calm captions for emphasis words | `mk-callout-highlight` | block | L2 |
| Texture | `vignette`, `grain-overlay` | component | all |
| Backgrounds | `aurora-drift`, `mesh-gradient-bg`, block `mk-background` | component, block | L6, L10 |

Install line for the minimum set:

`npx hyperframes add kinetic-center-build per-word-rise headline-slam browser-device-stage ui-3d-reveal gloss-sweep parallax-device-dive ui-focus-zoom push-in cursor-zoom-follow lt-clean-bar mk-progress-stat count-up before-after-wipe strikethrough-replace mk-placeholder-grid grid-card-assemble cta-close logo-sting logo-brand-close whip-pan-cut beat-accent caption-pill-karaoke caption-editorial-emphasis vignette grain-overlay aurora-drift`

Optional for the alternates: `pull-back-reveal`, `overwhelm-surround`, `spring-stack-shuffle`, `camera-rig-depth-stack`, `split-tilt-cards`, `comparison-split`, `number-wheel`, `mk-usage-arc`, `state-chip-rail`, `kinetic-type-swap`, `whip-pan` (block), `mk-specs-list`.

Not available and not to be recommended: `hero-device-assemble` is mentioned in `promo-motion-toolkits.md` and is absent from the current registry manifest (2026-11-30); treat that mention as stale.
The registry also holds an example `product-promo` ("multi-scene product showcase with SVG assets") and `kinetic-type` ("bold kinetic typography promo"); both are whole compositions, useful to read for structure, not to install into this promo.

## 5. Rules for showhow's promo.md to adopt

Layout variety:

1. No layout twice in a row, and for a video under 60 s no layout twice at all (this promo has 7 scenes and 12 layouts available).
2. Use at least 5 and at most 8 distinct layouts per video; fewer reads flat, more reads chaotic.
3. Silhouette check: before render, list each scene's layout code; if two consecutive scenes have the same dominant mass (type left, screen right), change one.
4. The three benefits must use three different layouts, drawn from L1, L3, L7, L8, L11.
5. Hook layout must be L6, L7 or L12; it may not contain a product screen unless that screen is the pain (a cluttered real one).
6. End card is L10 only; the CTA scene before it is L6 or L9, never the same layout as a benefit.
7. L2 (split screen with type left, screen right) at most once and never in a benefit if a benefit has a number to hero.
8. One 3D tilt per video (L4), on the real screen, at most about 12 degrees, settling flat before anything is read, logged as an exception to `launch.md`.
9. At most 2 shader transitions per video (`discovery.md`); the other transitions are DOM whips on the beat.

Readability floors:

10. Text 26 px minimum at 1080p after any push; 28 px minimum in 9:16 (`launch.md`, `vertical.md`).
11. Key number at least 6x the size of its label; in L3 the figure is at least 50% of frame height (16:9) or 70% of the safe-band width (9:16).
12. Screen crops are 1.6-2x real size; no screen under 40% of frame width unless it is the small proof crop in L3 and then it is at least 1.6x.
13. A number or label holds still at least 0.8 s after settling; a sentence holds 0.3 s per word (brag).
14. Cards and claim lines under 7 words (`promo-craft.md`); 9:16 lines under 5 words.
15. Tilt, whip and push-in end before any text that must be read; no reading during motion above about 30% of frame per second.

Safe zones:

16. 9:16: everything read stays in 288-1248 px down and 120-888 px across (780 wide below 840 px down); run `npx hyperframes check` and fix `outside_safe_zone`.
17. 4:5: keep 64 px side margins and the top 120 px and bottom 160 px clear until a platform spec is checked.
18. Captions sit at the bottom of the safe band and never over the key number or the pushed region.

Beat and motion:

19. Whip and layout change on the beat, within about 0.10 s; lock at most 1-3 strong cues per video (riser peak at the 3D hero and the big number, logo sting at the end), within about 0.15 s (brag).
20. If beats come under about 0.6 s apart and the content is text, reveal on every other beat.
21. Dim is a spotlight on a real region (push-in with dim), not a highlight ring and not a flat overlay under a title.

Honesty:

22. Every figure in a layout is a real sourced figure; a before side is never invented; empty slots show a labelled placeholder (`launch.md`, `promo-craft.md`).
23. Numbers on screen must match the voiceover and the claim table.

## 6. Licences of everything referenced

| Item | Licence | Basis |
|---|---|---|
| HyperFrames repo and registry code | Apache-2.0 | GitHub API (`/license`) |
| Registry items | Mostly no per-item licence field; `kinetic-center-build` declares author Remocn, licence MIT; the `*-dev-port` and `remocn-port` items carry their upstream's terms | `registry-item.json`, spot-checked 8 items only |
| `mesh-gradient`, `aurora` blocks | WebGPU shaders from shaders.com, MIT per their description | manifest description |
| brag | MIT, copyright 2026 Shunit Haviv Hakimi; bundled music is CC BY 4.0, separate, needs credit | brag LICENSE; `promo-motion-toolkits.md` |
| Tone presets text from brag | MIT; used here as ideas only | brag `tones.md` |
| Public SaaS videos (Linear, Vercel, Raycast, Arc, Notion, Stripe) | All rights reserved; patterns described in my own words, no frames or copy reproduced | not applicable |
| Third-party blogs (advids.co, Moonb, ShipScenes) | Copyright of authors; summarised, not quoted | not applicable |
| GSAP (used by the blocks) | Free for commercial use under the 2025-04-30 licence, no competing visual animation tool | `promo-motion-toolkits.md` |

Not verified: the licence of each of the 90-odd registry items I did not open, and the `models/*.glb` assets inside `vfx-iphone-device` (not recommended, so not needed).

## 7. Sources

All checked 2026-11-30.

| Topic | URL | Read how |
|---|---|---|
| HyperFrames registry manifest | https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry/registry.json | curl, read: 8 examples, 210 blocks, 238 components |
| Item manifests (names, descriptions, tags, durations) | https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry/blocks/<name>/registry-item.json and `.../components/<name>/registry-item.json` | curl, read for about 90 items |
| HyperFrames repo | https://github.com/heygen-com/hyperframes | API for licence |
| Installed registry skill | `C:\Users\BeerdeVreeze\.claude\skills\hyperframes-registry\SKILL.md` and `references\discovery.md` | read |
| Launch rules | `C:\Users\BeerdeVreeze\.claude\skills\hyperframes\references\types\launch.md` | read |
| Vertical rules | `C:\Users\BeerdeVreeze\.claude\skills\hyperframes\references\types\vertical.md` | read |
| brag tones | https://github.com/latent-spaces/brag/blob/main/skills/brag/references/tones.md | curl, read first 5,500 characters (all of default to cinematic; `app-store` not read) |
| brag plan format | https://github.com/latent-spaces/brag/blob/main/skills/brag/references/step-2-plan.md | curl, read first 5,500 characters |
| brag licence | https://github.com/latent-spaces/brag/blob/main/LICENSE | curl, read |
| Earlier showhow notes | `C:\Users\BeerdeVreeze\repos\showhow\docs\research\promo-motion-toolkits.md`, `promo-craft.md` | read (craft: first 260 lines only) |
| Linear, format comment | https://www.moonb.io/blog/product-launch-video | search summary only |
| Launch video dataset | https://dev.to/shipscenes/we-analyzed-720-ai-startup-launch-videos-openai-linear-cursor-raycast-here-is-the-4-beat-43c | search summary only |
| Launch scene breakdowns | https://launchscene.app/ | search summary only, not opened; a good place to watch real examples scene by scene |
| Raycast, Arc, Vercel, Notion, Stripe composition patterns | https://advids.co/blog/startup-demo-video and https://advids.co/blog/motion-design-video | search summary only, generalised third-party analysis, low trust |
| Raycast design tokens | https://github.com/VoltAgent/awesome-design-md/blob/main/design-md/raycast/DESIGN.md | search summary only |

## 8. Not verified

- No registry block was installed, previewed or rendered; fit is from manifest descriptions.
- Whether `ui-focus-zoom`'s halo can be switched off, and whether `browser-device-stage` supports a 3D tilt natively (it has "one settle entrance"); the tilt may need a small wrapper transform around the slot.
- Whether `lt-clean-bar` works as a vertical rail (it is a lower third); `lt-side-rule` is the alternate.
- Whether `mk-placeholder-grid` (a block at 1920x1080) recomposes cleanly to 9:16; blocks are fixed at 1920x1080 in their manifests, so vertical may need a re-layout.
- All public-video patterns (section 1.3); no video was watched.
- The 4:5 safe margins and the 16:9 margin; the 56 s scene timings.
