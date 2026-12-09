# Promo mode

A promo is a short commercial video for a product: the buyer's problem, the product, what it does on a real screen, and one next step.
It must work with the sound off, and with the sound on for a warm lead in a meeting.
It is the closest cousin of `explainer`: it reuses `references/general.md` (sources, licensing, honest charts) and the explainer's two approval stops.
Research behind the rules: `docs/research/commercial-video.md`, `docs/research/promo-motion-toolkits.md` and `docs/research/promo-craft.md` (script craft; its sources are search summaries, so treat its numbers as rules of thumb).

## Inspect rubric

Answer these in `work/inspect.md` before the plan:

1. **Product** - its exact name as said on screen, and the one-line promise (what the buyer gets).
2. **Buyer and pain** - who they are and the problem in their words, from the user's material, never invented.
3. **Benefits** - 2-3, each with the real screen that shows it and one concrete result (a number, a file, a state), each traced to a source.
4. **Proof** - any number, customer name, logo or quote the user supplied, with its source and whether permission is confirmed.
5. **CTA** - the one action and its URL, from the user's input or the brand kit.
6. **Screens** - which source each screen comes from (see "Screen sources").

A fact you can't source is written `[NEED: <what is missing>]`, never guessed.
P-need fails while any `[NEED` is left, in the script, the on-screen text, the CTA or the Proof section.

## Shape

Scenes are named by their role, so the gates can read the structure.
No step counter anywhere; chapters follow the roles.

| Scene | Purpose |
|---|---|
| `Hook` | The buyer's pain as on-screen text from 0s, so it reads muted. It has an `On screen:` line. |
| `Promise` | The product named, with its one-line promise. |
| `Benefit 1..3` | Two or three; each is one benefit shown working on a real screen and ending on one concrete result. |
| `Proof` | At most one, only when sourced and permitted; otherwise leave the beat out. |
| `CTA` | Exactly one action and its URL. |
| `Outro` | Optional credits or end card. |

P-shape checks the order and counts, P-hook the on-screen hook and the product named in time, and P-time the length: its limit and its target are in `plan_gates.py`, not here.
A small product or company mark and the CTA's URL stay visible from the first frame.

## Copy

- Benefit first, second person, present tense: "You find the answer in your own files", not "Our engine indexes files".
- Short sentences written for the ear, one breath each: 8-12 words in the body, 6-10 in the hook and CTA.
- Plan about 100-120 words per minute, slower than a how-to: a 45-second promo holds 75-90 words.
- Every number and bold label on screen is also spoken (P-described).
- Banned in narration and on-screen text, for every promo: the P-words list (`BANNED_WORDS` in `plan_gates.py`).
  The same gate runs for any `hype` run.
- Never a comparative claim against a competitor.
- Replace a vague adjective ("fast", "easy") with the measured thing when it is sourced, otherwise with the visible end state.
- Spell URLs and numbers the way the voice should say them in the narration ("acme dot com slash demo"); the on-screen text keeps the written form.

## Craft

How each part persuades (`docs/research/promo-craft.md`):

- **Hook:** the buyer's specific moment or pain in their own words, at most 7 words on screen ("Still copying data by hand?").
  Never a logo, a feature name or a generic claim; the persistent corner mark carries the brand.
  The problem-agitate-solve pattern fits here as one clause, not a scene of its own.
- **Promise:** product name plus what the buyer gets, one sentence.
- **Benefit:** before, one action, after, on one real screen: the starting state, the one thing you do, and the result.
  It ends on one result (a number, a file, a state) that is both on screen and spoken.
  Hold each real screen 5-7 seconds and push in on the one control or result that matters ("Motion and layout"; not on partner screens, see "Partner products").
  One job per benefit; two strong benefits beat three thin ones.
- **Proof:** one sourced metric or a short quote that names a result, spoken, in 3-5 seconds; a logo never stands alone.
- **CTA:** one action, said plainly, with the URL on screen.
- **Text cards:** one per scene, at most 7 words.
- **Voice:** warm and direct, slightly slower than conversation, a short pause before the result of each benefit and before the CTA.
  Write the pauses as line breaks between narration chunks; the build turns them into silence (Kokoro reads no SSML or emotion tags).
- **Music:** a bed with room to build, ducked under the voice (`audio.md`), thinned or cut just before the CTA line so it lands in near-silence.
- **Hype** changes pace, cuts and music energy, never the claims.

Before Stop 1, check the script against these failure modes and fix any hit: a feature list instead of results, a logo-first intro, jargon the buyer would not say, a benefit with no visible result, more than one ask, a number without a source.

## Motion and layout

A promo shows off; it doesn't point.
Before building any of this by hand, look it up in `references/motion-blocks.md` (block names, the search command and the layout menu).

- **Layouts:** one layout per scene from the menu in `motion-blocks.md`, never the same one twice in a row, 5-7 different ones in a minute; each scene's `Layout:` line in the plan names it, and P-layout checks it.
  Plan it per scene: a hook in kinetic type (no screen), the promise as the device hero, a benefit with one number as a big-number scene, a change as a before-and-after, the CTA as a glimpse grid, the end card as a logo sting.
- **Focus:** no highlight rings or boxes; those are how-to language.
  Push in 1.5-2x on the region the voice names, eased and landing on a beat, with the rest of the screen dimmed or softly blurred.
  The push-in lands on a real, readable region, never on an empty dimmed area.
- **Numbers:** a figure the voice says counts up to its value with a small scale pop, ending when the word is spoken, drawn over the real screen's figure in its font.
- **Tilt:** any page-camera move (`kit.cam`) may tilt the page up to about 24 degrees, if it eases to under 4 degrees before the camera lands on what the voice reads (a recipe's `READ` time); `scripts/test_recipes.py` checks the recipes' keys.
  A page-camera tilt is not the video's 3D moment.
- **One 3D moment:** a 3D block, such as a WebGL device hero, at most once per video, settled flat before anything on it is read; a `scene3d` stage follows `references/3d-scenes.md`.
- **Dark hero number:** one scene per video may go dark, the biggest figure slammed full-frame (the `slam` recipe) with the brand accent on its unit; the next cut returns to the brand ground.
- **Hook:** builds word by word on the beat and is fully readable by 3 seconds; frame 0 (the poster) shows the whole line.
- **Transitions:** whip-pans or slides on the beat between benefit scenes (0.35-0.45 seconds, motion blur allowed); a wipe inside a before-and-after; never a flash or strobe (the "No flashing" law); a whip slides the content past once, which G-flash does not count, while a flash frame or a strobe in the same place is what it fails.
- **Captions:** grey-to-ink karaoke (step-3-compose.md, "Caption style"); within the caption gate (G-captions), inside the safe zones and never over the focused region.
- **Sound design:** a short whoosh under each push-in or whip, a riser into the CTA, a final hit for the logo sting; none masks a spoken word.
- **End:** the logo builds on the final hit (under a second), then holds with the end-card lines.
- **Partner screens** keep their own rule (see "Partner products"); the motion happens around them.

## Proof and permission

- A number needs a source.
- A customer name, logo or quote needs a source and `permission: yes`, confirmed by the user, recorded in the plan's `## Proof` section.
- No permission on record means the beat is skipped, not softened.
- P-proof fails an entry without a source or permission.

## CTA

Exactly one, taken from the user's input or the brand kit, never invented.
When it is missing, write `[NEED: CTA]` in the plan's `## CTA` section and stop for it.

## Screen sources

With `--source codebase` (the product's code is in this project) the screens follow the "Show the real product" law in `SKILL.md`, in that order; with `--source general` they follow `references/general.md`.
The codebase order:

1. Render the project's own components with fictional data.
2. Screenshot the running app with fictional data (dev server, never production), only when the components can't render on their own.
3. Rebuild the screen from the project's styles and exact copy.

Fictional data replaces every client, customer, colleague and tenant name, and every real number, on screen and in the files the build reads; list each substitution in the plan.
Never frames from existing product videos: they are low resolution and carry real names.

## Source

A promo takes `--source codebase|general` like every type.
For a product whose code is not here (a partner product, a product in another repo, or one with no code at all), the screens follow `references/general.md` for sourcing.
Shape, copy, craft, teaser, approval stops and gates are the same whatever the source.
A partner product's screens also follow "Partner products" below, with either source.

## Style, formats and sound

- Beat-lock: see `audio.md`, "Beat and cue sources"; the teaser shares the master's grid.
- Poster: frame 0 (`render.py` bakes it for a promo plan), so feeds and the website show the product; other modes keep the settled-scene rule in `step-4-deliver.md`.
- Style `release`, music on, unless the user names another; `hype` is opt-in.
- Formats: landscape, feed and vertical by default, from the plan's `## Formats`; square on request.
- The plan states how many videos will render (`## Render count`).
- Vertical and feed safe zone: keep text and logos inside it (`design-floor.md`, "Safe zone"); the kit checks every `data-keep-clear` element.
- First second in feed and vertical: as in `step-3-compose.md`, "First second in the narrow formats".
- Brand: the chrome (title, cards, CTA, mark) uses the brand kit; a separate product kit only when the product has its own logo and colours.

## Teaser

Every promo also renders a short teaser: the master's hook, its strongest benefit and the CTA, with short narration lines of its own.
The plan's `## Teaser` section names those three master scenes, each with its teaser length and line: `- Hook - 3s: <line>`.
Write `none` there only when the user opts out of the teaser.
P-teaser checks the roles (one hook, one benefit, the CTA, in that order) and the length; its limit is `TEASER_MAX` in `plan_gates.py`.
The teaser has no Promise scene, so its hook or benefit line names the product; P-teaser checks that too.
The teaser is a second composition folder, `<output-dir>/composition-teaser`, built from the master's scene files.
The render wrapper renders it in every format the master renders, as `<video-name>-teaser-<format>.mp4` (`<video-name>-teaser.mp4` for one format), with its poster at frame 0; `--no-teaser` skips it.
`--stills` previews it too, one still per teaser scene in `work/preview/teaser/<format>/`.
The teaser has no outro, so its trademark line and any music credit sit on its CTA scene.
Give that scene enough time to read them, by the same reading-time rule as the captions (G-captions).
Stills are taken just before each scene ends, so a scene with an exit animation shows mid-fade in its still: promo scenes hold their final state to the end, with no exit animation.

## Approval stops

Like the explainer:

1. **Stop 1: the drafted script.**
   Show the script and the plan's render count, and with paid audio the cost estimate and the ElevenLabs voice pick (`audio.md`, "Cost estimate"), and wait for approval before building anything.
2. **Stop 2: preview stills.**
   After `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py check` and before the render, write the stills with the render wrapper's `--stills` and wait for approval.
   Show the teaser's stills from `work/preview/teaser/<format>/` with the master's.

## Partner products

A promo for a partner's product (for example a Microsoft service the user resells) declares it in the plan's `## Partner` section: `partner:`, `products:`, and `status:` only when the user states it.
Research: `docs/research/commercial-video.md`, section 4.
P-partner checks the plan text; it runs only when the section exists.

- Mark each partner screen `Source: partner`.
  It is shown full-frame and unaltered: no crop, zoom, ring, cursor or overlay.
  The page camera may frame it at 1x only: `z` 1, no tilt and no dim.
  So its scene never takes a layout that zooms the page (motion-blocks.md, "Layout menu"; P-layout checks it).
  Its scene has no `Highlight:` and no zoom in `Transition:`; the narration and the captions outside the screen do the pointing.
- Show no tenant data, real people, third-party content, or beta and unreleased screens.
- The last scene's `On screen:` carries the end card, with the partner's trademark line and the permission line.
  For Microsoft: "Microsoft and [products] are trademarks of the Microsoft group of companies." and "Used with permission from Microsoft."
- Use the partner's name less prominently than your own brand, as an adjective before a noun, with the full product name.
- Partner logos and badges come only from the brand kit, unmodified, with the full designation name ("Microsoft Solutions Partner for Security", never "Microsoft Solutions Partner" or "MSP").
- A claim like "Microsoft partner" needs `status:` in the Partner section; without it the claim is cut.
- Never the `--source general` line "Not affiliated." for a partner product; the trademark and permission lines replace it.
- A reseller agreement may override the screenshot terms: check it, and record it in the Partner section.
