# HyperFrames: what it does, and how much showhow uses

Researched 2026-12-08, branch `feat/scenario-scenes`.
Builds on `promo-motion-toolkits.md`, `threejs-explainer-scenes.md`, `2d-motion-graphics.md` and `voice-and-audio.md`; their facts are not repeated.
"Read" means I read the file, ran the command, or fetched the page on 2026-12-08.
"Not verified" means I did not check it, or the docs and CLI do not say.
Nothing was rendered, installed or added; the only commands run were `--help`, `catalog --json` and `npm view`.

## Summary

- showhow uses HyperFrames as a renderer, a checker and a block library, and builds its own captions, cursor, camera, characters, ducking and judging gates on top.
- The vendor ships a much bigger judging toolkit than showhow calls: `check --json` with a craft pass, `snapshot --review`, motion sidecars, `keyframes --shot`, `measure`, `diff`, `compare`; showhow uses `check` as pass/fail and `snapshot` as stills.
- showhow pins `hyperframes@0.9.85` (2026-11-23) for render, snapshot, tts and transcribe, while the installed vendor skills describe 0.10.x; latest is 0.10.25 (2026-12-08), 44 stable releases later.
- The agent's own `npx hyperframes check` and `preview` calls are not pinned (`tools.py` says so), and the vendor's launcher refuses any CLI older than 0.10.17.
- showhow's "Kokoro is English only" is out of date for 0.10.25 (docs list es, fr, hi, it, ja, pt-br, zh voices), and its dropped-overlay workaround rests on an unreported, unreproduced-upstream bug.

## Recommendations (ranked by effect for effort)

1. Adopt the vendor's judging loop in step 4.
   Run `check --json` and read its `craft` section, run `snapshot --review` and read the three sheets, and write a `*.motion.json` sidecar for every composition, not only scenario ones.
   This is the direct answer to "no automated judgement of how a video looks" (A5, A6, B2).
   Effort: edit `step-4-deliver.md`; no new code.
2. Guard the pin: one version everywhere, plus an upgrade canary.
   Put the pin in one place the agent's `check`, `snapshot` and `preview` also read, and run `check_fixture.py` and `test_recipes.py` against a candidate version before moving the pin.
   Today the pin is 15 days behind and the vendor launcher floor (0.10.17) already excludes it (C3, B3).
   Effort: small (a package.json or a `HYPERFRAMES` env read by the prose), then one canary run per bump.
3. Stop parsing CLI file names.
   `write_stills` globs `frame-*-at-*.png` and deletes `contact-sheet*.jpg`; use `snapshot --keep` (names `at-<seconds>s.png`) or `snapshot --json` (paths and times) instead (B3).
   Effort: about 15 lines in `render.py`, plus its tests.
4. Fix the voice claim and test multilingual Kokoro and Parakeet.
   Re-test `hyperframes tts --voice ef_dora|ff_siwis|jf_alpha|zf_xiaobei` and `transcribe --engine parakeet` on the pinned version; if they work, `--lang es,fr,it,pt,ja,zh,hi` no longer needs ElevenLabs.
   Dutch and German are still not in the voice list (A8, B2).
   Effort: one test run, then edit `SKILL.md` and `narrate.py`.
5. Registry-first audit of the kit.
   `showhow-kit.js` hand-builds a cursor, camera zoom, karaoke captions, grain and whips; the registry has 15 cursor, 17 camera, 17 caption items and `grain-overlay` (A4).
   Compare each against the kit on the same fixture before writing more kit code; keep the kit where it carries showhow rules (`data-keep-clear`, ring-by-element).
   Effort: medium; effect unknown until compared (not done here).
6. Take the vendor's acting rules for characters before more rig code.
   `types/character.md` gives specific rules (keyed mood states, offset parts, boiled outlines at 12 fps seeded) and the Lottie path; the registry has only one character item, so there is no ready-made stiff-character fix (A4, B2).
   Effort: add rules to `characters.md` and check `cast.py` moves against them.
7. Re-test the dropped-overlay bug on 0.10.x.
   `step-3-compose.md` says DOM ring overlays vanished from the mp4 while snapshots showed them; if 0.10.25 fixes it, the whole bake-rings path (`bake_highlights.py`) can be dropped; if not, report it (B3).
   Effort: one render of a small fixture; reporting via `feedback --file-issue` publishes the repro, so it needs the user's consent.
8. Defer variables and batch renders.
   `--variables`, `--batch` and `--resolution` exist, but `--resolution` needs the same aspect ratio and variables cannot change `data-duration`, so the per-format and per-language composition copies in `render.py` still have a job (A1, A3).
   Effort: high; effect low now.

## How to read the citations

| Key | Source (read 2026-12-08) |
|---|---|
| `hf` | `~/.claude/skills/hyperframes\SKILL.md` and its `references\` (`format.md`, `runtimes.md`, `motion.md`, `review.md`, `types\*.md`) |
| `cli` | `...\skills\hyperframes-cli\SKILL.md` and `references\` (`lint-validate-inspect.md`, `preview-render.md`, `conventions.md`, `cloud.md`) |
| `reg` | `...\skills\hyperframes-registry\SKILL.md` |
| `mu` | `...\skills\media-use\SKILL.md` and `references\`, `audio\references\tts.md` |
| `help:<cmd>` | `npx hyperframes <cmd> --help`, CLI 0.10.25 (saved help output, all commands listed in `--help`) |
| `catalog` | `npx hyperframes catalog --json`, 0.10.25 |
| `npm` | `npm view hyperframes` (homepage `https://hyperframes.heygen.com`, repo `github.com/heygen-com/hyperframes`, Apache-2.0) |
| `web:<page>` | `https://hyperframes.heygen.com/<page>`, plus the GitHub README and releases page |
| `sh:<file>` | files under `skills/showhow/` |

## A. Capability map of HyperFrames

### A1. Render contract

- Time: each frame is computed from its frame number as `floor(frame) / fps`, every animation is seeked to that time, and Chrome captures one frame at a time; worker count, chunk boundaries and seek order do not change output (`web:concepts/determinism`).
- Authoring rules that keep this true: every timed element has `class="clip"`, `data-start`, `data-duration`; one paused timeline per composition registered as `window.__timelines["<id>"]`; no `Date.now()`, unseeded `Math.random()`, network fetches, timers or `repeat: -1` (`hf` SKILL.md, Contract 1-4).
- Root `data-duration` sets the length; overrun is cut, an early end holds the last frame (`hf` SKILL.md, Contract 2).
- A clip shows over `[start, start + duration)`; an end state landing exactly on the end is never rendered (`hf` format.md).
- Relative starts: `data-start="intro + 0.5"`; a typo or cycle silently resolves to 0 (`hf` format.md).
- Frame rate: any 1-240 or a rational such as 30000/1001; default is the root `data-fps`, else 30 (`help:render`).
- Output size is locked before frame 0 and every composition needs a known end (`web:concepts/determinism`).
- Preview and render share the same runtime, so frames match; only speed differs (`web:concepts/determinism`).

### A2. Animation runtimes

| Runtime | How it is driven | Source |
|---|---|---|
| GSAP | paused timeline, absolute-second tweens, `fromTo` in scenes | `hf` runtimes.md |
| CSS `@keyframes` | found automatically; finite iterations, `animation-fill-mode: both` | `hf` runtimes.md |
| WAAPI | `animate(...)` then `pause()`; use `delay`, not `currentTime` before discovery | `hf` runtimes.md |
| Lottie and dotLottie | `autoplay: false`, push to `window.__hfLottie`; dotLottie needs a local ESM build and WASM | `hf` runtimes.md |
| anime.js v4 | `autoplay: false`, push to `window.__hfAnime` | `hf` runtimes.md |
| Three.js, WebGPU, p5, canvas | draw from `e.detail.time` in an `hf-seek` listener; async work via `e.detail.waitUntil`; heavy setup via `window.__hf.buildReady` | `hf` runtimes.md |
| Custom | `FrameAdapter` (`getDurationFrames`, `seekFrame`), stated as experimental v0 API | `web:concepts/frame-adapters` |

- Charts and map overlays are driven from a GSAP `onUpdate`, not the library's own transitions (`hf` runtimes.md).
- Text fitting helpers: `window.__hyperframes.fitTextFontSize` and `pretext` (`hf` runtimes.md).
- Path-traced light with a raster preview has its own guide (`hf` references/path-tracing.md; not read in full).

### A3. Composition model, formats and output

- `index.html` is the root; each scene is a sub-composition file in `compositions/` mounted by `data-composition-src`, written inside `<template>`; host id, scene root id and timeline key must match or each render waits 45 s per scene (`hf` format.md).
- Variables: `data-composition-variables` declares `{id,type,label,default}` (string, number, color, boolean, enum); bind with `data-var-text`, `data-var-src`, `var(--id)`; override with `render --variables`, `--variables-file`, `--batch rows.json` (`hf` format.md, `help:render`).
- Variables cannot change the root `data-duration` (`hf` format.md).
- Formats: mp4, webm and mov with alpha, gif (capped 30 fps, no audio), png-sequence (RGBA), hls (`help:render`).
- Resolution presets up to 4K by Chrome device scale; aspect ratio must match the composition; not with `--hdr` (`help:render`).
- Quality presets draft, looks (CRF 16, default), delivery, plus `--crf`, `--video-bitrate`, `--max-bitrate`, `--chroma-subsampling 444` (`help:render`).
- HDR output with `--hdr` or auto-detected (`help:render`; `web:guides/hdr` not read).
- Partial renders: `--start` and `--end` seconds; one sub-composition with `-c` (`help:render`).
- Layout opt-outs per element: `data-layout-allow-overflow|overlap|occlusion|caption-zone`, `data-layout-bleed`, `data-layout-ignore`, `data-hold`, `data-layout-allow-blank` (`cli` lint-validate-inspect.md).
- Fonts: 18 bundled families by name; any other needs `@font-face` to a file in `assets/fonts/`; the compiler also fetches Google Fonts for other weights and scripts and caches them (`hf` format.md).

### A4. Registry

- Counts from `catalog --json`: 448 items, 210 blocks and 238 components (`catalog`).
- Tag counts (an item can carry several): transition 52 (33 blocks, 19 components), typography 45, overlay 43, webgpu 40, 3d 21, camera 17 (3 blocks, 14 components), captions 17 (1 block, 16 components), cursor 15, mock-ui 14, product-demo 20 (all components), lower-third 13, data 16, map 8 (all blocks), html-in-canvas 12, diagram 4, sfx 4 (`catalog`).
- Maps: `world-map`, `us-map`, `us-map-flow`, `spain-map` and others, choropleth and flow (`catalog`).
- Charts: `data-chart`, `bar-chart-race`, `chart-story`, `animated-bar-chart`, `mk-line-graph` (`catalog`).
- Characters: one block, `lottie-character-walk` (tags character, puppet, lottie, explainer); `vector-editor-rig` is a component for a UI rig, not a person (`catalog`).
- Illustration: no illustration kind; `hw-*` handwritten blocks (frame, path-text, pipeline, text-cloud) are the nearest (`catalog`).
- Install: `catalog --query ... --json`, `add <name>`; blocks land in `compositions/<name>.html`, components in `compositions/components/`; search is local, `--on-device` adds a one-time ~33 MB meaning model (`reg` SKILL.md).
- `add` needs the network even for an item installed before (`reg` SKILL.md).
- Frame presets (design systems): 13 folders under `hyperframes\assets\frame-presets\`, each with `FRAME.md`, `caption-skin.html`, showcase (listing read).

### A5. Checker (`check`)

- One browser session runs lint, runtime errors, layout, motion, contrast and craft (`help:check`, `cli` lint-validate-inspect.md).
- Layout: text outside its box or the canvas, clipped text, held overlaps and occlusion, `canvas_covered`, `escaped_container`, `connector_detached`, `canvas_content_at_edge`; findings seen at one sample only drop to info (`cli` lint-validate-inspect.md).
- Contrast: WCAG AA at 5 grid points, errors carry measured ratio and a `suggestedColor` (`cli` lint-validate-inspect.md).
- Craft (warnings only): `line_unread`, `dead_stretch` (over 3 s unchanged), `text_below_floor` (under 2.6% of the short side), `first_frame_empty`, `film_silent`, `blank_span` (`cli` lint-validate-inspect.md).
- Audio: `audio_source_unreadable`, `audio_source_rejected`, `audio_clip_silent`, `audio_starts_past_source_end` (`cli` lint-validate-inspect.md).
- Motion sidecar `*.motion.json`: `appearsBy`, `before`, `staysInFrame`, `keepsMoving`, with codes `motion_appears_late`, `motion_out_of_order`, `motion_off_frame`, `motion_frozen`; a selector that matches nothing fails loudly (`cli` lint-validate-inspect.md).
- Opt-in gates: `--caption-zone`, `--safe-zone tiktok|reels|shorts|standard`, `--frame-check` (`help:check`).
- Other flags: `--json`, `--snapshots`, `--samples`, `--at`, `--at-transitions`, `--range`, `--budget`, `--cache`, `--strict`, `--no-craft`, `--no-contrast` (`help:check`).
- `validate`, `inspect` and `layout` are deprecated aliases (`help` top level, `cli` SKILL.md).

### A6. Snapshot, preview and other looking tools

- `snapshot`: `--at`, `--range`, `--composition`, `--frames`, `--zoom` (selector or box, real device-scale crop), `--angle` for 3D, `--keep`, `--json`, `--against` a reference video (`help:snapshot`).
- `snapshot --review` writes `review-beats.jpg`, five-frame strips around every cut and a 360 px phone sheet (`cli` lint-validate-inspect.md, `help:snapshot`).
- `snapshot --describe` sends frames to Gemini; off by default, needs `GEMINI_API_KEY` or `GOOGLE_API_KEY` (`help:snapshot`).
- `keyframes --shot` draws an onion-skin of one element's motion over time, with a 3D angle option (`help:keyframes`).
- `compare` renders variants into one labelled sheet; `diff` scores a render against a reference with SSIM; `measure` reads cuts, events, eases, faces, hands and lip sync from any video (`help:compare`, `help:diff`, `help:measure`).
- `audio` measures onsets, hits, loudness, silence and beats of a file or of the film at a time (`help:audio`).
- `preview` serves Studio with hot reload, a selection and context bridge for agents (`--context`, `--selection`), sealed preview by default since 0.10.17 (`cli` preview-render.md, `web:changelog`).
- `play` serves a plain embeddable player; `present` runs slideshow decks (`help` top level).
- `timeline` lists clips and edits them (`move`, `trim`, `split`, `set`, `apply`, `undo`); `history` records and undoes changes (`cli` SKILL.md).

### A7. Media-use, TTS, captions, mixing

- `media-use resolve` finds or makes music, sfx, images, icons, logos, voice and cutouts; `generate` makes images, video shots, lipsync, avatars, voices and music on HeyGen (`help:media-use`, `mu` SKILL.md).
- Free local paths: Kokoro `tts`, `transcribe` (Parakeet or whisper), `remove-background`, `media-treatment`, bundled sound effects, Openverse (`mu` SKILL.md).
- `remove-background` runs a local model to a transparent webm, mov or png, with CPU, CoreML or CUDA (`help:remove-background`).
- `media-treatment` applies deterministic grades, grain, blur and vignette to media elements; the contract forbids CSS filters on footage (`help:media-treatment`, `hf` SKILL.md rule 11).
- `tts`: Kokoro-82M, 12 listed voices, `--lang en-us|en-gb|es|fr-fr|hi|it|pt-br|ja|zh`; non-English needs `espeak-ng` system-wide (`help:tts`, `mu` audio/references/tts.md).
- Other voice routes: HeyGen Starfish with word timestamps, ElevenLabs, Gemini via a bundled audio engine (`mu` tts.md).
- `transcribe`: engines auto, parakeet, whisper, heygen; imports SRT, VTT and Whisper JSON; exports `--to srt|vtt` (`help:transcribe`).
- Captions are not a command: transcribe, then caption components such as `caption-pill-karaoke` (`cli` SKILL.md, `catalog`).
- Mixing: `data-volume` up to +12 dB, `data-fade-in|out`, `data-automation` envelopes, `normalize-audio --lufs` per clip (`hf` format.md, `help:normalize-audio`, `mu` mixing.md).
- `beats` writes a beat grid for the music track (`help:beats`).
- `auto` places effects and captions across a talking-head clip using HeyGen model calls (`help:auto`).
- `capture <url>` turns a website into editable components; writes `BLOCKED.md` when it fails (`help:capture`, `cli` SKILL.md).

### A8. Deployment and performance

- Local render needs FFmpeg and Node 22.19+; `doctor` checks them (`npm`, `cli` SKILL.md).
- `--docker` pins Chromium, fonts and the encoder; Docker is off for browser GPU by default (`web:concepts/determinism`, `help:render`).
- Cloud: `cloud render` (HeyGen hosted), `lambda render` (AWS), `cloudrun render` (GCP); direct upload limit 200 MB; lambda and cloudrun accept only 24, 25, 30, 60 fps (`cli` cloud.md, `cli` preview-render.md).
- GPU: `--gpu` for NVENC, VideoToolbox, VAAPI, QSV encoding; `--browser-gpu` for Chrome capture, auto locally; `--experimental-fast-capture` uses `drawElementImage`, about 2x faster, default on only for macOS with a hardware GPU (`help:render`).
- Windows BeginFrame capture is opt-in through an env flag behind a probe since 0.10.12 (`web:changelog`).
- Workers: each is a Chrome process of about 256 MB; low-memory mode auto-engages at 8 GB RAM or less (`help:render`).
- `benchmark` times preset fps, quality and worker configs (`help:benchmark`).
- One docs example: 300 frames at 1080p took 9.8 s, or 25 s with one expensive CSS declaration (large `backdrop-filter` or blur, many shadows) (`web:guides/performance`).

## B. How much showhow uses

| Capability | showhow | Evidence |
|---|---|---|
| Render | wraps (`render.py`, pinned, retry, log, loudnorm, poster, per-format copies) | `sh:scripts/render.py`, `tools.py` |
| Docker render | optional, "prefer when `docker info` succeeds" | `sh:references/step-4-deliver.md` line 91 |
| Quality, fps, resolution flags | passes `-- --quality` through; no `--resolution`, `--crf`, `--hdr` | `sh:step-4-deliver.md` line 99 |
| Formats gif, webm, mov, png-sequence, hls | ignores | no hits in `sh:references` |
| Multiple aspect ratios | replaces: regex copies the composition and rewrites `data-width`/`data-height` | `render.py` `size_copy` |
| Variables, `--batch` | ignores; per-language composition copies instead | `render.py` `--lang` |
| `check` | wraps as pass/fail (`check composition`), `--no-browser-gpu` in fixtures | `step-4-deliver.md`, `check_fixture.py` |
| `check --json`, craft pass, `--snapshots`, `--caption-zone`, `--safe-zone` | ignores | no hits |
| Motion sidecars | uses in scenario scenes only (`staysInFrame`) | `sh:references/scenario.md` line 63 |
| `snapshot` | wraps stills (`--at`, `--no-end`, `--describe false`) | `render.py` `write_stills` |
| `snapshot --review`, `--zoom`, `--angle`, `--against` | ignores; hand-crops with ffmpeg | `step-4-deliver.md` line 44 |
| `keyframes`, `compare`, `diff`, `measure`, `audio` | ignores | no hits |
| `preview` | wraps in prose (give the URL, do not wait) | `step-4-deliver.md` lines 59-66 |
| Desktop app, `timeline`, `history`, `share`, `cloud`, `lambda` | ignores; "keep creation and rendering local" | `sh:SKILL.md` line 202 |
| Sub-compositions, `<template>` scenes | uses | `step-3-compose.md`, recipes |
| GSAP runtime | uses; stages GSAP 3.14.2 with four plugins locally | `stage.py` |
| Three.js runtime | uses; stages three 0.184.0 and own `scene3d` helper over `hf-seek` | `stage.py`, `3d-scenes.md` |
| Lottie, anime.js, WAAPI | ignores; own GSAP rig for characters | `characters.md` |
| Registry | wraps: `catalog --query`, `add`, a curated block table | `motion-blocks.md` |
| Cursor, camera, whip, grain, karaoke captions | replaces with own `showhow-kit.js` for most; names `cursor-zoom-follow`, `push-in` as blocks | `motion-blocks.md`, `step-3-compose.md` |
| Frame presets and `FRAME.md` | wraps: `stage.py` maps 13 stock presets into `theme.css` | `stage.py` `STOCK` |
| `tts` (Kokoro) | wraps per scene; says "English only" | `narrate.py`, `sh:SKILL.md` line 18 |
| `transcribe` | wraps; whisper small for non-English | `narrate.py` lines 103-108 |
| HeyGen voice, avatars, `generate` | ignores; ElevenLabs direct instead | `sh:SKILL.md` line 18 |
| `media-use resolve` | wraps for sfx and topic images | `sh:references/audio.md` line 119 |
| `remove-background`, `media-treatment`, grades | ignores | no hits |
| `beats` | wraps as the last-resort cue source | `audio.md` lines 411-418 |
| Volume ducking | uses `data-volume` automation, measured by own script | `audio.md` lines 385-386 |
| Loudness | replaces: own two-pass `loudnorm` after render, not `normalize-audio` | `render.py` `normalize_loudness` |
| Poster, chapters, SRT, gates | replaces with own scripts (`video_gates.py`, `plan_gates.py`) | `sh:SKILL.md` lines 204-210 |
| `capture`, `auto`, `reverse`, `templates` | ignores | no hits |

### B1. Things showhow hand-builds that HyperFrames already ships

- Loudness: showhow runs its own two-pass `loudnorm` on the finished mp4; HyperFrames has `normalize-audio --lufs -16` that writes the gain into the composition, so the render itself is already at level (`help:normalize-audio`).
  The mp4 pass also matches AES TD1004 true-peak limiting, which `normalize-audio` does not claim, so this is a partial overlap.
- Karaoke and pill captions: `kit.karaoke` versus 16 caption components, including `caption-pill-karaoke` and `caption-highlight` (`catalog`).
- Cursor and click ripples: `kit` cursor versus `agent-cursor`, `cursor-zoom-follow`, `press-ripple`, `touch-indicator`, `cursor-glyph-trail` (`catalog`).
- Camera moves and punch-ins: `kit.cam` versus `camera-dolly-zoom`, `camera-rig-depth-stack`, `camera-shake`, `cursor-zoom-follow` (`catalog`).
- Grain and texture: `kit.grain` versus `grain-overlay` (`reg` SKILL.md); media grades go through `media-treatment`, not CSS (`hf` rule 11).
- Caption-zone clearance: `video_gates.py` `KEEP_ABOVE_CAPTIONS` and the `data-keep-clear` rule versus `check --caption-zone` and `--safe-zone` (`help:check`).
- Blank and static detection: `G-blank` and `G-still` on the mp4 versus `blank_span`, `dead_stretch` and `sweep_static` on the source (`cli` lint-validate-inspect.md); these run at different stages, so showhow's are not redundant, only partly duplicated.
- Beat sync: showhow's `analyze_music_cues.py` versus `beats` and `audio --only beats,downbeats,bpm,sections` (`help:audio`).
- Ready-made number, chart and before-after scenes: showhow's `kit.count`, `kit.bar`, `before-after` handling versus `count-up`, `chart-story`, `before-after-wipe` (`catalog`).
- Crop and zoom of a frame: manual `ffmpeg crop` versus `snapshot --zoom` (`step-4-deliver.md` line 44, `help:snapshot`).

### B2. HyperFrames features that serve showhow's known weak spots

| Weak spot | Feature | Source |
|---|---|---|
| Dull explainers | the explainer type guide: ground in a person and a question, one diagram that grows, continuous transformation, a worked example, tells to avoid | `hf` types/explainer.md |
| Dull explainers | story step: three storylines in words, then a `SPEC.md` of numbers and shots by frame | `hf` SKILL.md work loop, `hf` references/story.md and spec.md (names only; not read in full) |
| Dull explainers | `chart-story`, `constellation-hub`, `exploded-stack`, `flowchart`, `hw-pipeline` for diagrams that build | `catalog` |
| Stiff characters | keyed mood states, offset parts, hand-drawn boil at 12 fps, contact | `hf` types/character.md |
| Stiff characters | Lottie runtime and `lottie-character-walk`; only one character block exists, so this is a path, not a library | `hf` runtimes.md, `catalog` |
| One fixed framing per beat | 17 camera items, `cursor-zoom-follow`, `camera-rig-depth-stack`, `push-in` | `catalog` |
| One fixed framing per beat | `snapshot --angle` and `keyframes --shot` to verify camera paths | `help:snapshot`, `help:keyframes` |
| English-only local voice | Kokoro voices and phonemizers for es, fr, hi, it, ja, pt-br, zh in the current docs | `mu` tts.md, `help:tts` |
| English-only local voice | Parakeet engine ("more accurate and faster than whisper") and `--language` | `help:transcribe` |
| English-only local voice | HeyGen Starfish voices with word timestamps, paid or free tier of 3 min a month | `mu` SKILL.md, tts.md |
| No automated judgement of looks | craft pass (`dead_stretch`, `line_unread`, `text_below_floor`, `first_frame_empty`, `blank_span`) | `cli` lint-validate-inspect.md |
| No automated judgement of looks | `snapshot --review` sheets, phone-size sheet, `review.md` P0/P1/P2 notes and `REVIEW.md` | `hf` references/review.md |
| No automated judgement of looks | motion sidecars (`appearsBy`, `before`, `staysInFrame`, `keepsMoving`) | `cli` lint-validate-inspect.md |
| No automated judgement of looks | `snapshot --describe` (Gemini, needs a key, off by default) | `help:snapshot` |

### B3. Where showhow depends on undocumented or version-specific behaviour

- Pin: `HYPERFRAMES = "hyperframes@0.9.85"` in `tools.py`; `install.ps1` and `README.md` read it from there; the pin is 2026-11-23 and the latest is 0.10.25 (`npm`).
- Unpinned calls: the agent's `npx hyperframes check`, `snapshot` and `preview` in `SKILL.md` and `step-4-deliver.md` take npm's cached or latest version; `tools.py` records this as a known shortcut.
- Launcher floor: the vendor skills say to run the CLI through `plugin-cli.mjs`, and 0.10.18 made that launcher refuse any CLI older than 0.10.17 (`web:releases`, `cli` SKILL.md); showhow's direct `npx hyperframes@0.9.85` avoids the launcher, but an agent following the vendor skill literally would hit the refusal.
- Skills versus CLI: the vendor says skills are versioned with the CLI (`hf` skill-lifecycle.md), and showhow tells the agent to follow "the current hyperframes-cli check guidance" (`step-4-deliver.md` line 12), so prose from 0.10.x guides a 0.9.85 render; flags and rule names may not exist there (not tested).
- Output file names: `write_stills` sorts `frame-<n>-at-<t>.png` and deletes `contact-sheet*.jpg` (`render.py` lines 321-331); neither is documented as a stable interface in the files I read.
- Internal state folder: `rendered_after` ignores `.hyperframes/` because "the CLI's own state" is written after the mp4 (`render.py` line 309); `check_fixture` relies on `--no-browser-gpu` being accepted by `snapshot` and `check`.
- Flag spellings: `--experimental-fast-capture=false` and `--describe false` are used in 0.9.85; 0.10.25 help shows both (`help:render`, `help:snapshot`), but `--describe` was documented as off by default only in 0.10.25, so showhow's explicit `false` may be a leftover from an older default (not verified for 0.9.85).
- Scene inlining: showhow's kit relies on "HyperFrames drops the scene root's `id` when it inlines the scene" and on CSS scoping under `[data-composition-id]` (`step-3-compose.md` lines 170, 219); `format.md` only says to style a scene root as `#root`, so the id-dropping is observed behaviour, not documented.
- Dropped overlays: `step-3-compose.md` line 254 reports DOM ring overlays missing from the mp4 while snapshots showed them, reproduced on any worker count; I found no upstream issue or changelog line about it.
- `render.py` refuses `--quiet` because it "can exit non-zero with no error message"; no changelog line says this was fixed or confirmed (not verified).
- `hyperframes tts` needs `HYPERFRAMES_PYTHON` pointing at a showhow-built venv (`install.ps1` lines 84-96); whether 0.10.25 still reads that variable, and whether it needs `espeak-ng` on Windows for non-English voices, is not stated in the files I read.
- Kokoro IPA markup claim: `step-3-compose.md` line 37 says markup is read aloud because the CLI feeds kokoro-onnx; it is marked as checked on the phonemizer, "not through the CLI itself", and it says to revisit if HyperFrames moves to misaki.

## C. Limits and risks of HyperFrames itself

### C1. What it cannot do or guarantee

- Fonts and Chrome differ between machines; a local render "can shift by a pixel" from one machine to the next, and Docker is the stated fix (`web:concepts/determinism`).
- Motion blur is the stated exception to frame independence (`web:concepts/determinism`).
- The determinism page says nothing about media decoding, GPU or WebGL; the authors' own guidance is to compare preview and decoded render at matching times and to record the browser, GPU and capture path when machines differ (`cli` lint-validate-inspect.md).
- The rules fail quietly when broken: unpaused timelines, unregistered timelines and wall clocks (`web:guides/hyperframes-vs-remotion`).
- Typos in `data-start` references and an unmatched host id silently resolve to 0 or wait 45 s per scene (`hf` format.md).
- A `<video>` wrapper cannot be timed, only the video; nested layers hide by `autoAlpha`, not `visibility`; no CSS `transform` on a GSAP-transformed element (`hf` SKILL.md rules 5-8).
- Text drawn into a `<canvas>` has no DOM box, so overflow checks cannot see it (`cli` lint-validate-inspect.md).
- `check` cannot prove a dynamically computed asset path survives a cloud upload filter (`cli` conventions.md, cloud.md).
- Real places are shown on baked imagery, not drawn; chart and map libraries must be driven from a GSAP tween (`hf` runtimes.md).
- `FrameAdapter` is an experimental v0 API (`web:concepts/frame-adapters`).
- The vendor lists no unsupported animation library and no formal limitations page (`web:concepts/frame-adapters`, `web:faq`).

### C2. Performance and platform

- Expensive work named by the docs: large `backdrop-filter` and `blur()`, many shadows, static blur stacks, oversized images, layout reads mixed with style writes (`web:guides/performance`).
- WebM with alpha is slower than MP4 because VP9 is CPU-heavy (`web:guides/performance`).
- Each worker is about 256 MB; at 8 GB RAM or less the renderer pins one worker and uses screenshot capture (`help:render`).
- A render with frames that do not fit on disk streams them on one worker; `--frames-cache-dir` moves the cache off `C:` (`web:changelog` 0.10.10, `help:render`).
- Linux with software GL is the "slow path"; the render summary's second line says which capture path ran (`cli` preview-render.md).
- Windows: the CLI and skills run, including rendering from PowerShell (`web:faq`); 0.10.11 to 0.10.19 fixed several Windows file-lock and path cases (`web:changelog`).
- The docs give no Windows-versus-Docker comparison, no Docker-on-Windows notes and no GPU requirements page (`web:faq`, `web:guides/performance`; "Docker, GPU, limitations: no dedicated pages" in the docs index).
- Docker output differs from local by design (pinned Chromium, fonts, encoder), so a Docker render is not byte-equal to the local render that was checked (`web:concepts/determinism`); `step-4-deliver.md` says a Docker re-render "matches the one that was checked", which holds only if the check also ran in Docker.
- BeginFrame capture on Windows is opt-in, so the Windows default is the slower screenshot path (`web:changelog` 0.10.12).

### C3. Pace, deprecations, licence and cost

- Release pace: 715 published versions; 44 stable releases after 0.9.85; 0.10.8 to 0.10.25 landed between 2026-12-02 and 2026-12-08 (`npm`, `web:changelog`).
- 0.10.16 was never published (`web:releases`).
- Node: 0.9.85 requires `>=22`; 0.10.25 requires `>=22.19.0` (`npm view`).
- Deprecated: `validate`, `inspect`, `layout` (use `check`), `publish` (use `share`, 60-day window, start date unscheduled), `--template` (renamed `--example`), `-V` (renamed `-v`) (`help`, `cli` preview-render.md, `help:init`).
- No deprecations are labelled in the 0.10.15 to 0.10.25 release notes (`web:releases`).
- Licence: framework, CLI, skills and browser editor are Apache 2.0; media you add keeps its own licence (`web:faq`, `web:README`).
- Local rendering is free, unlimited and needs no account; HeyGen voices, avatars, music, cloud rendering and the hosted connector need a HeyGen account (`web:faq`).
- Studio Free includes 3 AI video clips a month; Pro is $25 a month with 25,000 credits (`web:home`).
- `media-use generate` prices from the docs: Avatar 6 about $6.00 a minute at 1080p, Avatar IV $2.31 a photo, image models $0.0375 to $0.105 per image on an API key; plan credits use their own rates (`mu` references/heygen.md).
- A credit limit is set in `.hyperframes/credit-limit.json`; the skill says calls that would pass it are refused (`mu` SKILL.md).
- Telemetry: the skills tell the agent to send a usage note and a post-render feedback line unless the user declines (`hf` SKILL.md, `cli` SKILL.md); `feedback --file-issue` publishes a repro project publicly (`cli` preview-render.md).
- Several features send data out: `snapshot --describe` (Gemini), `auto read` and `transcribe --engine heygen` (HeyGen), `audio --quality best` (HeyGen) (`help:snapshot`, `help:auto`, `help:transcribe`, `help:audio`).
- Not stated anywhere I read: a roadmap; the GitHub README has no roadmap section and no limitations section (`web:README`).

## D. Alternatives at the same layer

| Tool | Model | Does that HyperFrames does not (per its own docs) | Source |
|---|---|---|---|
| Remotion | React components as a function of frame number; width, height, fps, `durationInFrames` | Mature Lambda renderer with stated limits (15 min timeout, 1000 default concurrency); reuses React libraries directly; its own licence, so check terms | `remotion.dev/docs/the-fundamentals`, `.../lambda` |
| Motion Canvas | TypeScript generator functions drive a canvas, with a real-time editor | Editor adjusts timing events; built for vector animation synced to voice-over, "not a replacement" for video editors | `motioncanvas.io/docs` |
| Revideo | scene flow with signals, tweening and threads in code; `renderVideo()` and `renderPartialVideo()` | Parameterised videos, FFmpeg helpers (`concatenateMedia`, `mergeAudioWithVideo`), Rive and Three.js embeds, a render endpoint guide | `midrender.com/revideo/docs` |
| Manim Community | Python scenes of Mobjects and Animations | Maths-first: `MathTex`, `Tex` and Typst classes for formulas, MIT licence | `docs.manim.community/en/stable/` |

- Remotion's own licence page returned only an index, so who pays is not verified from Remotion; HyperFrames' comparison page says Remotion is free for individuals and small companies and paid above a team-size threshold, which is a competitor's statement (`web:guides/hyperframes-vs-remotion`).
- Remotion's Lambda page says companies using it for cloud rendering need a Remotion for Automators licence (`remotion.dev/docs/lambda`).
- HyperFrames' one-run comparison against Remotion (11 min 50 s versus 12 min 30 s, nothing installed versus about 950 MB) is a single run and "does not settle which output is better" (`web:guides/hyperframes-vs-remotion`).
- None of these four were checked for audio mixing, captions or checking tools beyond what is above.

## Not checked

- No render or `check` was run, so every claim about 0.10.25 behaviour is from help text, docs and skills, not tested against showhow's composition; nothing was run on 0.9.85, so I do not know which 0.10.x flags it lacks.
- I did not read the full changelog (the page is about 1.6 million characters; I read to 0.10.8) or the 0.9.86 to 0.10.7 entries, so changes between the pin and 0.10.8 are unlisted.
- I did not read `references/story.md`, `spec.md`, `motion.md`, `film.md`, `captions.md`, `sound.md`, `path-tracing.md`, `lambda.md`, `cloudrun.md`, or the `media-use` grading, treatment and operations files in full.
- I did not read the web pages for HDR, 4K, rendering, deploy, captions, voice-and-audio, help or harness context.
- I did not compare the quality of any registry item against `showhow-kit.js`, so B1 lists overlap by name and tags only.
- I did not read `plan_gates.py`, `video_gates.py`, `cast.py`, `bake_highlights.py`, `prop.py` or the kit JS beyond greps; `explainer.md`, `promo.md`, `general.md` and `design-floor.md` were not read.
- I did not verify GPU, Docker or WebGL determinism on Windows; the docs are silent.
- I did not check whether the installed vendor skills match 0.10.25 exactly (no `skills check`, which may contact the network).
- Alternatives: no pricing, audio or caption feature check, and Remotion's licence terms are unread; Editly, Shotstack, Creatomate and other renderers were not covered.
- The user said not to start subagents or change anything else; I created only scratch files in the session scratchpad besides this file.
