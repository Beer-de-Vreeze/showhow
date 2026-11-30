# Promo mode

A promo is a short commercial video for a product: the buyer's problem, the product, what it does on a real screen, and one next step.
It must work with the sound off, and with the sound on for a warm lead in a meeting.
It is the closest cousin of `explainer`: it reuses `references/general.md` (sources, licensing, honest charts) and the explainer's two approval stops.
Research behind the rules: `docs/research/commercial-video.md` and `docs/research/promo-motion-toolkits.md`.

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
- Short sentences, 8-16 words, written for the ear.
- Every number and bold label on screen is also spoken (P-described).
- Banned in narration and on-screen text, for every promo: the P-words list (`BANNED_WORDS` in `plan_gates.py`).
  The same gate runs for any `hype` run.
- Never a comparative claim against a competitor.

## Proof and permission

- A number needs a source.
- A customer name, logo or quote needs a source and `permission: yes`, confirmed by the user, recorded in the plan's `## Proof` section.
- No permission on record means the beat is skipped, not softened.
- P-proof fails an entry without a source or permission.

## CTA

Exactly one, taken from the user's input or the brand kit, never invented.
When it is missing, write `[NEED: CTA]` in the plan's `## CTA` section and stop for it.

## Screen sources

In this order:

1. Screenshots of the running test build with fictional data.
2. Screenshots the user supplies.
3. Screens rebuilt from the product's own how-to documents and exact copy.

Never frames from existing product videos: they are low resolution and carry real names.
The "Show the real product" law in `SKILL.md` applies otherwise.

## Style, formats and sound

- Beat-lock: see `audio.md`, "Beat and cue sources"; the teaser shares the master's grid.
- Poster: frame 0 (`render.py` bakes it for a promo plan), so feeds and the website show the product; other modes keep the settled-scene rule in `step-4-deliver.md`.
- Style `release`, music on, unless the user names another; `hype` is opt-in.
- Formats: landscape, feed and vertical by default, from the plan's `## Formats`; square on request.
- The plan states how many videos will render (`## Render count`).
- Vertical safe zone: keep text and logos clear of the top 14%, the bottom 35% and 6% on each side.
- Brand: the chrome (title, cards, CTA, mark) uses the brand kit; a separate product kit only when the product has its own logo and colours.

## Teaser

Every promo also renders a short teaser: the master's hook, its strongest benefit and the CTA, with short narration lines of its own.
The plan's `## Teaser` section names those three master scenes, each with its teaser length and line: `- Hook - 3s: <line>`.
Write `none` there only when the user opts out of the teaser.
P-teaser checks the roles (one hook, one benefit, the CTA, in that order) and the length; its limit is `TEASER_MAX` in `plan_gates.py`.
The teaser is a second composition folder, `<output-dir>/composition-teaser`, built from the master's scene files.
The render wrapper renders it in every format the master renders, as `<video-name>-teaser-<format>.mp4`; `--no-teaser` skips it.

## Approval stops

Like the explainer:

1. **Stop 1: the drafted script.**
   Show the script and the plan's render count, and wait for approval before building anything.
2. **Stop 2: preview stills.**
   After `npx hyperframes check` and before the render, write the stills with the render wrapper's `--stills` and wait for approval.

## Partner products

A promo for a partner's product (for example a Microsoft service Beer resells) declares it in the plan's `## Partner` section: `partner:`, `products:`, and `status:` only when the user states it.
Research: `docs/research/commercial-video.md`, section 4.
P-partner checks the plan text; it runs only when the section exists.

- Mark each partner screen `Source: partner`.
  It is shown full-frame and unaltered: no crop, zoom, ring, cursor or overlay.
  Its scene has no `Highlight:` and no zoom in `Transition:`; the narration and the captions outside the screen do the pointing.
- Show no tenant data, real people, third-party content, or beta and unreleased screens.
- The last scene's `On screen:` carries the end card, with the partner's trademark line and the permission line.
  For Microsoft: "Microsoft and [products] are trademarks of the Microsoft group of companies." and "Used with permission from Microsoft."
- Use the partner's name less prominently than your own brand, as an adjective before a noun, with the full product name.
- Partner logos and badges come only from the brand kit, unmodified, with the full designation name ("Microsoft Solutions Partner for Security", never "Microsoft Solutions Partner" or "MSP").
- A claim like "Microsoft partner" needs `status:` in the Partner section; without it the claim is cut.
- Never the general-mode line "Not affiliated." for a partner product; the trademark and permission lines replace it.
- A reseller agreement may override the screenshot terms: check it, and record it in the Partner section.
