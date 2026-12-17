# Step 3: Narration, brief, and Hyperframes

## Generate the narration first (unless `--no-voice`)

The voice sets the timing, so generate it before building scenes.
`narrate.py` turns the plan's voiced scenes into **one clip per scene** for the plan's `tts` engine, so each scene's length comes from its own audio:

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/narrate.py <output-dir>/showhow-plan.md \
    --out <output-dir>/composition/assets/voice --work <output-dir>/work
```

It writes `assets/voice/scene-NN.wav`, the word times of each clip in `work/tx/words-NN.json`, and `work/narration.json` (each scene's clip length, scene length, caption text and spoken text).
The voice reads a scene's `Spoken:` line when it has one, else its `Narration:`; captions and on-screen text keep the narration ("6.7" shown, "six point seven" spoken).
Markdown emphasis (`**Save**`) is stripped from both: the voice never hears it and `narration.json`'s caption text has none.
A scene whose narration is `none`, `-` or `n/a` (an outro or credit scene) is unvoiced: no clip, no take text, no lengthening.
Write a `Spoken:` line for any figure, symbol or abbreviation a voice could misread: Kokoro read "6.7" as "six, seven".

- **kokoro**: one `hyperframes tts` call per scene with the plan's voice (the `## Audio` `- voice:`, else the `## Style` `- Voice:`, else `af_heart`; `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py tts --list` shows them all), then `hyperframes transcribe` per clip.
- **elevenlabs**: one take for the whole narration with a pause marker between scenes (a 1.5s `<break>`, or `[long pause]` for the v3 and v4 models, which ignore breaks), so the voice keeps one tone; the take is transcribed once and split at the pauses (the longest silences, confirmed by the word times: no word may run through a whole pause; words whisper smears into a pause move to just after it, because the silence is measured).
  With `ELEVENLABS_API_KEY` set, the SDK generates the take: add `--group elevenlabs` after `uv run`.
  Without a key, generate the take with the session's ElevenLabs connector from the text `narrate.py <plan> --script` prints (the plan's voice and model id), save it in the work folder and pass it as `--take <file>`; `--script` refuses a Kokoro plan.
  Pass `--elevenlabs-plan <tier>` so the take's `work/sources.md` line (model, voice id, tier, date) names the plan.
  A re-run with the same text, voice and model reuses `work/take.mp3` (or the `--take` file's extension) and makes no call; change a line and it makes a new take.
  With neither, `narrate.py` stops naming `ELEVENLABS_API_KEY`; never fall back to Kokoro, and never ask for the key in chat.
  ElevenLabs reads about 10% slower than Kokoro (43.0s against 38.9s in the Copilot Insights run), so expect scenes to grow.

Each scene's length must be at least its clip plus 0.8s (0.3s before the voice starts, 0.5s after it ends); `narrate.py` lengthens a shorter scene in `showhow-plan.md` and prints which, and never shortens one.
After lengthening it re-runs the plan gates and exits non-zero naming any gate the longer scenes broke (P-time over the hard limit, say); trim words, never steps, and narrate again.
Lengthen by hand where the plan asks for more: up to `clip length + 1.0s` after a step's result, and `clip length + about 2s` for a scene that ends a subtask (marked in the plan).
Write every length change into the scene's plan heading too: the composition's scene times are the plan's, and `video_gates.py --plan` times the `Hold: yes` scenes from it.
Start each clip about 0.3s after its scene starts, so the voice doesn't collide with the transition.
Each clip is an `<audio id="voice-NN" data-start data-duration data-track-index data-volume src>` in the composition; an `<audio>` without an `id` renders silent, and `check` fails it as `media_missing_id`.

**Listen for mispronunciations** of product names and labels, for both engines: compare each `work/tx/words-NN.json` with the scene's narration.
Fix by respelling in the scene's `Spoken:` line (e.g. "Azure" -> "Azhure") and run `narrate.py` again; captions keep the correct spelling.
Kokoro inline IPA markup (`[word](/ipa/)`) does not work here: `hyperframes tts` feeds the text to kokoro-onnx, which reads the markup aloud as symbols (checked 2026-11-27 on the kokoro-onnx phonemizer, not through the CLI itself), so respelling is the only fix; revisit if Hyperframes moves to misaki.

**Teaser (`--teaser`).** A promo's teaser, or an update's with a `## Teaser`, has its own short lines (`- <scene> - Ns: <line>`) and its own take, never cuts of the master's clips.
Run `narrate.py <plan> --teaser --out <output-dir>/composition-teaser/assets/voice --work <output-dir>/work`; with the connector, `narrate.py <plan> --script --teaser` prints the teaser take's text, and `--take <file>` passes it back.
It writes `assets/voice/teaser-NN.wav` (one per teaser line, in order), `work/tx/teaser-words-NN.json` and `work/narration-teaser.json`, splitting the take with the same cut logic as the master, and keeps the take as `work/teaser-take.*`, apart from the master's.
It never edits the plan: a clip plus 0.8s longer than its line's seconds is printed, so shorten that line and narrate the teaser again.

showhow narrates Kokoro in English only: the pinned CLI (`tools.py tts --list`) also has Spanish, French, Japanese and Mandarin voices, and none for Dutch or German, but `narrate.py` voices and transcribes Kokoro clips as English; any other language needs `--tts elevenlabs` (P-audio fails it otherwise).

**Per language (`--lang`).** Run `narrate.py` once per language plan, with that plan and its own folders: `narrate.py <output-dir>/showhow-plan.nl.md --out <output-dir>/composition-nl/assets/voice --work <output-dir>/work/nl`.
For a language other than `en` it passes `-e whisper -m small -l <code>` to `hyperframes transcribe` (a multilingual model; the CLI's default `small.en` is English only), taking the code from the plan's `- languages:` line.
Build one composition per language: `composition/` is the source language, `composition-<lang>/` copies it with the translated text and that language's clips, and a teaser's is `composition-<lang>-teaser`.
Caption timing, the brief and the checks run per composition.
Check that the longer text fits its scene and the caption plate before rendering; re-time the plan, not the audio.

## Caption timing

Captions show the script text, not the transcription.
Get word timings from `work/tx/words-NN.json` (written by `narrate.py` from the generated audio) and align the script's phrases to them.
If transcription is unavailable, spread each scene's phrases evenly across its clip duration.
Split phrases so every cue keeps the "Captions match the voice" law in SKILL.md (line length, line count, reading time); Step 4's G-captions gate checks it.
Kokoro speaks about 3 words a second, faster than that reading time, so one-line cues that follow the voice phrase by phrase come out too short: put two phrases in one two-line cue, and let a scene's last cue run on into the hold.
Break a two-line cue where its lines come out closest in length, not by filling line 1 to the limit: a greedy fill leaves one orphan word ("side.") on line 2, and G-captions does not catch it.
Keep the phrase list with timings; Step 4 writes it to `captions.srt`.

With `--no-voice`, time the captions by reading speed (about 0.35s per word, min 1.5s per phrase) and let that set scene durations.

## Caption style

Promo and update captions are grey-to-ink karaoke, built with the kit's `kit.karaoke(0, "#captions", cues)` on an empty `<div id="captions">` in `index.html` (the cues are the phrase list above as `{ start, end, text }`, with `\n` at a two-line break; `scripts/fixtures/captions-karaoke` shows it).
Every word of a cue is visible from its start in grey, the lightest mix of ink into the plate that still has 4.5:1 on it, and turns ink in reading order across the first 70% of the cue.
The kit places the plate in the caption band of each format, marks it `data-keep-clear`, and throws when the theme's ink or grey falls under 4.5:1 on the plate.
How-to and explainer captions keep their own style: one phrase at a time on a high contrast plate, built per the composition brief below.
render.py refuses a how-to or explainer composition that calls `kit.karaoke`.

## Create the composition brief

Effects, layouts, transitions and caption styles come from ready-made blocks first: `references/motion-blocks.md` lists them by job, says how to search and install more, and has the layout recipes (a tested scene per layout) and how to fill one.

Write `<output-dir>/composition-brief.md` before creating the composition.

```markdown
# Hyperframes Composition Brief: [Title]

## Objective
[howto: Teach [audience] how to [task] in [product]. / update: Show [audience] what's new in [product] [version]. (with `--source general` the task or process may be outside the project) / explainer: Explain [topic] to [audience].]

## Output
- Composition directory: `<output-dir>/composition/`
- Rendered video: `<output-dir>/<video-name>.mp4`
- Format: [landscape / vertical / square] - [width]x[height], 30fps
- Several formats: one timeline; the root carries `data-format`, rewritten per format by the wrapper (see "Several formats")
- Duration: [sum of measured scene durations]

## Source Material
- Project root: [path, or none for `--source general`]
- Files the screens come from: [components, routes, style files; `--source general`: the screenshots of the real pages]
- Product name and version: [...]
- Exact UI labels used in the steps: [list]
- Fictional data to show: [list from the plan]
- Sources (`--source general`, explainer): `work/sources.md`, with each picture's license

## Teaching Direction
- Mode: [howto / update / explainer]; Source: [codebase / general]
- Style preset and direction: [...]
- Goal line: [...]
- Step or change list: [numbered, one line each; explainer: the sections, each with its sentence scenes and their `Visual:`]
- Avoid:
  - Marketing language and invented claims
  - Abstract filler visuals where a real screen exists
  - Any real personal data, hostnames, IDs or secrets

## Visual Identity
- Colors: [exact values]
- Fonts: [display / body]
- Theme: [theme id] - background [value], accent [value]
- LOOK: [ground value] ground, [ink value] text, [accent value] accent; [display face + weight] / [body face + weight]; [where the ground comes from: product surface, preset, subject's world]
- BANNED: [the design-floor.md Refuse items this video must avoid, minus any the theme preset uses on purpose, plus anything the product's look rules out, plus the house style's `## Never` rules]
- Design floor: `references/design-floor.md` applies to the chrome only; rebuilt screens keep the product's look

## Storyboard
Use the storyboard in `<output-dir>/showhow-plan.md` as the contract.

Scene summary:
1. [Scene] - [duration]s - [screen, highlight, action, result]
2. [...]

## Teaching elements
- Step counter: [position, format "Step 2 of 4" / "Change 2 of 3"], same place in every step scene; none in a quick-tip or an explainer
- Highlight: [ring / spotlight / zoom], accent color [value], one target at a time; explainer: none, the scene's `Visual:` carries it
- Cursor: [system-like arrow], smooth 0.5-0.8s moves, rests 0.2-0.3s on the target before it clicks, a quick press (the kit's `ripple`: a 2-frame squash, a 3-frame spring back), and the target answers (pressed state, menu opening) a frame after the press; explainer: none
- Captions: [band position], within the "Captions match the voice" law in SKILL.md, high contrast plate, never over the highlight; promo and update: `kit.karaoke` ("Caption style")
- Title and outro cards: [text]
- Credit line: [the short credits from `credits.txt`, or none]

## Audio
- Narration: `assets/voice/scene-NN.wav`, track per scene, volume 1.0, start ~0.3s into each scene
- Music: [filename or none], level per `audio.md` (ducked under the voice)
- SFX: soft click on each simulated click, soft key ticks on typing, one gentle accent on the final result; Hyperframes picks exact files
- Audio files: copy everything used into `<output-dir>/composition/assets/`

## Hyperframes Instructions
Load `hyperframes` (the contract, `references/motion.md`, `references/format.md`, `references/captions.md`), `hyperframes-cli`, and `media-use` for voice and captions.
/showhow is its own workflow: skip the `hyperframes` storylines, `SPEC.md` and type files; this brief replaces them.
Prefer native Hyperframes conventions over anything in `/showhow`.

Requirements:
- Every step is shown on the real product UI (rendered components, screenshots of the running app, or a faithful rebuild from the project's styles and copy); a `--source general` video uses the rebuilt screens and pictures from `work/sources.md`.
- For every step: orient -> point (highlight + narration names the label) -> act (cursor/typing) -> result held until the narration ends.
- Explainer: each sentence scene plays its one `Visual:` from the plan (`references/explainer.md`, Visual menu), its picture entering on the scene's first frame.
- Within one screen, move between steps with camera moves (zoom/pan), not fades.
- Captions match the script verbatim and are timed to the voice.
- Keep all text readable in the final render; UI text that the narration names must be legible at the chosen zoom.
- Music never competes with the voice.
- No flashing (the law in SKILL.md): no white or black flash frames, no strobing; G-flash measures the render.
- The first 3 seconds and every title or change card read with the sound off.
- Update videos: hook, change cards, tags and outro get high-energy motion, SFX accents and beat locks; the UI demos inside each change stay calm and follow the teaching sequence.
- Run `hyperframes check` before render.
- Keep creation and rendering local. Remote or publishing workflows require a separate explicit user request.
```

The brief is the boundary: teaching content, steps, labels and audio levels belong to `/showhow`; composition implementation belongs to Hyperframes.

---

## Several formats

One composition and one timeline serve every format; captions and chapters are shared.
The formats are the plan's `## Formats` (or its `## Format:` line); the wrapper reads them from `--plan`.
Author the root at landscape: `data-width="1920" data-height="1080"` (the wrapper needs both) and `data-format="landscape"`.
For each format the render wrapper copies the composition to `work/formats/<format>/` and sets the copy's root `data-format`; every composition element sized like the root (the root, sub-composition hosts, and the roots in `compositions/*.html`) gets the format's `data-width` and `data-height`, and one at another size (an inset) keeps its own.
Your composition is never edited.
Lay each format out for its frame with per-format CSS, not by cropping.
Put it in `index.html`, written against the root element's id (`#root[data-format="vertical"] .stage { ... }` for the usual `<div id="root" data-composition-id="main">`): HyperFrames scopes a sub-composition's CSS under its own `[data-composition-id]`, and `data-format` sits on the root outside that scope, so the same rule inside a scene file never applies.
The root id in the selector also out-ranks the scoped scene rules.
Use JS only if CSS can't do it.
A script in `index.html` can read the root's `data-format`; a scene script in `compositions/*.html` can't see the main root, so it reads its own root's `data-width` and `data-height` (sized per format by the wrapper) and picks the layout from the aspect ratio.
To snapshot one format yourself, snapshot its copy in `work/formats/<format>/` (`render.py ... --stills` writes the copies and the preview stills).
A 3D canvas is sized in pixels, so size it with `fitToRoot` (the root's `data-width` and `data-height`) or `getComputedStyle(el).width`, never `clientWidth` (it is 0 for a scene that starts later, which is hidden at build time, and gives a blank screen), and pass the result to `createStage`; widen `viewHeight` on narrow frames so the object fits (`references/3d-scenes.md`).
Vertical: keep captions clear of the right-hand app rail (`check` warns `outside_safe_zone`): a caption box from 120px to 780px across, with type small enough that a full G-captions line fits on one line in it (the kit's karaoke plate uses 31px).
In vertical and feed the kit throws when a `data-keep-clear` element rests outside the safe zone (`design-floor.md`, "Safe zone"), naming it, and that format's `check` fails: move it in that format's CSS.

### First frame and first second

In every format the first scene shows the subject and its line from its first frame, never text alone on a plain ground: the poster is taken from this scene (`step-4-deliver.md`, "Pick the poster frame").
An explainer's opening is the split frame of `explainer.md`, "Opening and recap picture"; lay it out again for vertical and square (the panel on top, the picture below), never leave those two on the landscape layout or on a text page.
In vertical, square and feed a viewer decides in the first second whether to stay.
The outcome's on-screen text is settled from the first frame (the poster frame), not rising in, and the first narration starts within one second.
G-first checks the voice from `captions.srt`; the picture follows the rule that each scene's picture enters on its first frame.

## Building the screens

If you render the project's own components or screenshot the running app:

- Use fictional data everywhere (see the secrets rule in step 1). Seed it through the app's own fixtures, mocks, or a local-only test account on a dev server; never sign into production with real data to capture screens.
- Capture at the video's resolution or 2x, so zooms stay sharp.
- Hide dev-only chrome (devtools, debug banners, browser UI) unless showing the browser is the point.
- Keep one screenshot per step state, named `step-NN-<state>.png` in `composition/assets/screens/`.

Stage the composition once `composition/index.html` exists with a `<head>` (stage.py writes its block there and stops without the file), before building the scenes, and again after any theme change or after replacing `index.html`:

`uv run --project <skill-dir>/scripts python <skill-dir>/scripts/stage.py composition (--theme <name or folder> | --brand <name>)`

With `--cast`, then place the characters: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/cast.py inject composition` (`characters.md`).
Mark every caption plate, highlight, step counter and piece of key on-screen text `data-keep-clear`: the cast moves refuse to rest a character over them, and in vertical and feed the kit checks them against the safe zone.

It copies every asset the composition may use (the kit, `scene3d` with its data, GSAP and its plugins, three.js and the hero-number typeface, the theme's fonts), writes `assets/theme.css` with `@font-face` and one `:root` token set (`--paper`, `--ink`, `--accent`, `--muted`, `--font-display`, `--font-body`) from the theme's `FRAME.md`, and puts the three.js import map and the theme link in `index.html`'s head.
Everything is local at render time and every version pin lives in `stage.py`; never copy these by hand or load them from a CDN.
For the product's own theme (howto, update), write a `FRAME.md` with those colours and a `title` and `label` font family into `work/theme/`, and pass `--theme work/theme`.
Add the font files as `work/theme/fonts/<Family>-<weight>.woff2` only when you have them (an open font the product ships); `fonts/` is optional.
Without it (system fonts such as Segoe UI, or a commercial or CDN font), staging writes the family names with a system font stack and no `@font-face`; never invent font files.
Use only `var(--...)` for the chrome colors and fonts (backgrounds, title and card fills, tags, counters, rings, ripples, fades), so a retheme is one re-run.
`bake_highlights.py` takes the ring colour from the same file: pass `--theme composition/assets/theme.css`.
When the accent has low contrast against the screenshot under a ring (a blue ring on a blue toolbar), give that ring a `"color"` in hex that stands out there.

For a desktop app whose frontend is a web SPA, render the frontend in a browser with its API calls mocked.
If the app needs a backend you cannot run, rebuild the screens from its components and styles instead.

## Place highlights and the cursor by element, not by pixels

Hand-computed ring and cursor coordinates drift once fonts load and layouts settle, and put rings in the wrong place.
Use the showhow kit for rings, the cursor, click ripples and the step counter: it measures each target by element and writes every tween as a `fromTo`.

1. `stage.py` (above) has put the kit in `composition/assets/kit/`.
2. In each scene that uses it, inside `<template>`: `<link rel="stylesheet" href="assets/kit/showhow-kit.css" />` and `<script src="assets/kit/showhow-kit.js"></script>` before the scene's own script.
3. Rings and ripples take `--accent` from the staged theme (optional overrides: `--sh-ring-width`, `--sh-ring-radius`, `--sh-ripple-size`, `--sh-ripple-fill`).
4. Write every kit element in the HTML with a stable id, as direct children of the scene root (or of a `#world` camera layer at 0,0): one `.sh-ring` per ring, one `.sh-ripple` per click, one `.sh-cursor`, and a `.sh-counter` with one span per step.
   Give rings, ripples and the cursor `data-layout-ignore`.
   Ids must be unique across the whole video, so with more than one scene prefix them per scene (`#s2-cursor`, `#s2-count-1`) and pass `cursor: "#s2-cursor"` and `countPrefix: "#s2-count-"` to `showhowKit`.
   Keep the counter inside the 80% title-safe box.
5. Call the kit after fonts load, then register the timeline.
   In a scene file (`compositions/*.html`), pass the scene root by its composition id, `root: '[data-composition-id="<scene-id>"]'`: HyperFrames drops the scene root's `id` when it inlines the scene, so `#root` finds only the main root, or nothing, and the kit throws "not inside a positioned".
   A scene the runtime has hidden by then is measured as if shown; the kit and the cast do that themselves.

Build every scene (the kit, the cast, any measuring) inside `document.fonts.ready`, never synchronously at script load.
At load the scene root is not laid out yet: HyperFrames rewrites the scene's `#root` rule to `[data-composition-id="<scene-id>"] [data-hf-authored-id="root"]`, which misses the root itself, so the root is static.
`check` and `snapshot` hide the later scenes then, so the error is a few pixels; the render lays every scene out at once in normal flow, so a later scene's root sits thousands of pixels below its absolutely placed set, and the cast measures everything there wrong.
By `document.fonts.ready` the runtime has placed the root (absolute, at the frame's top left, hidden until its scene shows), and the kit and the cast measure a hidden scene as if shown.
`document.fonts.ready` waits for the fonts, not for the runtime: in the render it can resolve at once, and `index.html`'s root and a scene's host can then still be in page flow (the root as tall as every scene stacked, a host 8px or a whole frame from its content).
The kit's safe-zone check therefore measures a root in page flow placed as the runtime places it, at the frame's size from `data-width` and `data-height`; never size or pin the root or the hosts in CSS to make it pass.
A synchronous build fails loudly: the cast throws naming the scene root ("not positioned while its script runs"), and `render.py` fails naming any scene whose script threw in the render, in or after `fonts.ready`.

```html
<div class="sh-counter"><span id="sh-count-1">Step 1 of 2</span><span id="sh-count-2">Step 2 of 2</span></div>
<div id="ring-01" class="sh-ring" data-layout-ignore></div>
<div id="ripple-01" class="sh-ripple" data-layout-ignore></div>
<svg id="sh-cursor" class="sh-cursor" data-layout-ignore>…</svg>
<script>
  const tl = gsap.timeline({ paused: true });
  document.fonts.ready.then(() => {
    // defaults: cursor "#sh-cursor", countPrefix "#sh-count-", cursorStart [0, 0], tip [8, 5] (arrow tip offset)
    const kit = showhowKit(tl, { root: '[data-composition-id="<scene-id>"]', cursorStart: [960, 900] });
    kit.move(0.8, "#btn-new");                    // arrives at 1.4s; call moves in time order
    kit.ring(1.4, "#btn-new", "#ring-01", 1.4);   // { pad, dy, fadeIn, fadeOut }
    kit.ripple(1.65, "#btn-new", "#ripple-01");   // rests 0.25s first; { dy, duration, press: true }: press = 2-frame squash, 3-frame spring back
    kit.counter(3.0, 2);                          // span 1 out, span 2 in
    window.__timelines["<scene-id>"] = tl;
  });
</script>
```

`kit.R(sel, pad)` returns a target's `[x, y, w, h]` in root pixels for anything else you place by element; `move` takes `{ tip: [x, y] }` for the arrow tip's offset.
`scripts/fixtures/kit-demo/` is a working example; render it after changing the kit or upgrading HyperFrames.
Before calling a kit or cast change done, also run `node <skill-dir>/scripts/test_kit.mjs`, `test_cast.mjs` and `test_scene3d.mjs` (all three must print `ok`); CI runs them with every Python self-check.

- Measure eagerly, once, inside `document.fonts.ready` before building the timeline - never with function values (`x: () => ...`). `check` flags those as `gsap_function_value_hazard`: each render worker initializes tweens on its own and gets a different answer once layout animates.
  The kit measures when you call it, so call it there.
- Measurement sees the layout at build time. When something above a target grows later (a file chip row opening above the text box), pass the known growth as `dy` for targets below it.
- Put every element's starting state (hidden, offset, unselected) in CSS. A `tl.set` at time 0 does not show on frame 0.
- `offsetLeft`/`offsetTop` ignore GSAP transforms, so an element's entrance slide doesn't shift its ring. If the element's container is still moving at ring time, ring after it settles.
- Give targets explicit sizes where their box would otherwise stretch (a full-width row when you mean the button in it).

## Screenshot videos: bake rings into the stills

When the screens are screenshots, don't animate DOM ring divs over them.
Hyperframes has dropped such overlays from the rendered mp4 deterministically (any worker count, software GPU, static dedup off) while `snapshot` and plain Chrome showed them correctly.
Image swaps always rendered, so draw the ring into a copy of the still and fade that copy in over the clean one:

1. Record each ring as `{ t, d, screen, x, y, w, h, pad, zoom }` instead of emitting tweens, and each screen change as `{ t, name, fade }`; `zoom` is the camera's on-screen scale at `t`, so the stroke looks the same at any zoom.
2. Write them as a timeline spec (`rings` + `shows`, format in the script's docstring) and run `uv run --project <skill-dir>/scripts <skill-dir>/scripts/bake_highlights.py work/rings.json --theme composition/assets/theme.css`.
   The script cuts each screen's time at every ring start and end, bakes one still per span (overlapping rings share a still), clamps a ring that outlives its screen to that cut, compares times in whole centiseconds, and fails on a ring that lands in no span, a ring on the wrong screen, or an id that isn't a CSS-safe selector.
   Don't re-implement the span cutting in the build script.
3. Read `work/rings.overlays.json` and put one `<img id="img-<id>">` per entry above the clean screens in `#world`.
   Fade it in at `in` over `in_dur` and out at `out` over `out_dur`.
4. Copy the ringed stills (`src` in each entry, relative to the spec) into the composition's assets.

Cursor and click ripples can stay DOM elements from the kit; give each ripple its own element.

## Every tween is a `fromTo`

Write every tween as `tl.fromTo(sel, from, { ..., immediateRender: false }, t)` and give every highlight or ripple its own element.
A pooled element re-tweened with `tl.to` picks up whatever state the last seek left, and render workers seek out of order.
Make every frame a pure function of time, and wait for fonts and images to load before any frame is captured.
Write big files (the composition, long scripts) with a file tool, not a shell heredoc; long heredocs fail on Windows (`ENAMETOOLONG`).

## Overlays keep the viewer oriented

Dialogs, sheets and menus open **below the app header**, so the step counter stays visible in every frame.
Dim only the content area under a sheet, not the header.

## Credit line

When `credits.txt` has lines (bundled or Incompetech music, CC BY images or sounds, the trademark line for a rebuilt third-party app from general.md), show them in the video too, so the credit travels with the file wherever it is shared.
- Short form, one line per source: `Music: Sascha Ende (ende.app), CC BY 4.0`, `Photo: <author>, <license>`. Two lines at most; join more with ` · `.
- On the outro, from the moment it settles to the last frame, at least 2.5s.
- Bottom edge inside the safe area, centered or aligned with the outro text, in the theme's secondary text color at 28px on a 1080px short side (`check`'s type floor; smaller text warns `text_below_floor`), no plate.
- No caption on screen at the same time; end the last caption before the credit line appears.
- It fades in with the outro and gets no motion or sound of its own.

---

## Audio asset preparation

Read [audio.md](audio.md).
Copy the chosen music (if any) into `<output-dir>/composition/assets/music/`:

```bash
mkdir -p <output-dir>/composition/assets/music
cp <skill-dir>/assets/music/<track>.mp3 <output-dir>/composition/assets/music/
```

Hyperframes copies any SFX it selects into the same `assets/` tree after choosing exact files.

---

## Beat sync

For how-tos, don't sync to the music: the voice sets the timing.

For update videos (`release` style), promo and `hype`, sync the non-demo moments to the music.
Get a cue source (see `audio.md` -> "Beat and cue sources": bundled preset, `analyze_music_cues.py`, or `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats`), then:

- **Strong cues** (`strongCues`, or the highest-`strength` beats): lock the hook reveal, each change-card entrance and the outro within the strong-cue tolerance in `audio.md`; in promo, `release` and `hype` that is 1-3 strong cues, with text reveals on every other beat when beats are under 0.6s apart; the teaser reuses the master's beat grid. Mark them `// beat-locked: 12.40s`.
- **Beat grid**: snap sequential tags, counters and the preview list on the title card within ±0.10s. For readable text, every other beat or reveal-then-hold. Mark them `// beat-grid: ...`.
- **Narrated demos** follow the voice, not the beat. Shift a demo's start by up to 0.15s to land its card on a cue, but never stretch or cut narration to fit.

If no cue source is available, continue without sync and note it in the brief.

---

## Self-review checklist

Before moving to delivery, verify:

- [ ] `<output-dir>/composition-brief.md` exists.
- [ ] Narration clips exist per scene (or `--no-voice` was set), and scene durations match the measured clips.
- [ ] Every step shows the real UI with the named control highlighted before it is used.
- [ ] Every label spoken or captioned matches the UI text exactly.
- [ ] Every claim about what the product does, its names and numbers, appears in the project; fictional demo data is listed in the plan.
- [ ] The step or change counter is present and consistent (none in a quick-tip or an explainer).
- [ ] Captions are timed and never cover the highlighted target.
- [ ] Design floor, judged on `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot` frames of the title, one step and the outro: no BANNED item in the chrome, contrast passes on every card and caption plate, at most two type families with tracking no tighter than -0.04em, nested radii are concentric, and every card enters and leaves with the same motion.
- [ ] When `credits.txt` has lines, the outro shows the credit line for at least 2.5s with no caption over it.
- [ ] No real personal data, hostnames, IDs or secrets appear anywhere.
- [ ] The narration names every result that matters; nothing important is only visible.
- [ ] Mute test: with the sound off, the first 3 seconds and every title or change card still say what the video is about.
- [ ] No flash frames or strobing (the "No flashing" law; G-flash checks the render).
- [ ] Every format: the first scene shows the subject beside its line from the first frame, laid out for that format; a still of it would work as the thumbnail.
- [ ] Vertical, square and feed: the outcome's text is on screen from the first frame and the voice starts in the first second.
- [ ] Total duration is within the mode limits.
- [ ] `hyperframes check` passes with zero errors.
