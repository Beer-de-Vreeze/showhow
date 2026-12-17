# Step 2: Script and storyboard

Write `<output-dir>/showhow-plan.md`.
This is the teaching contract for the whole video: the script, the steps, and what the viewer sees at every moment.

The plan specifies what the video must teach and show.
It does not prescribe Hyperframes implementation details; Hyperframes decides those from the brief in Step 3.

`<output-dir>` already exists: SKILL.md names it before Step 1.
Keep the headings and storyboard fields below exactly as given: `scripts/plan_gates.py` parses them.
Each scene heading is `### Scene N - name - Ns`, with the duration in seconds.
Each field starts a line as `Field:`, with no bold or list marker, once per scene; a field may continue on the following lines up to the next field.
A heading or field the script can't read fails P-parse with its line number.

## Write the script first

The narration sets the pace of an instructional video, so write it before the storyboard.

- **Second person, present tense.** "Open **Projects** and click **Add knowledge**."
- **Name controls by their exact label**, in bold in the plan so they are easy to check against the UI.
- **One sentence per action**, plus at most one sentence of why or what happens.
- **Say the result.** Every result that matters gets spoken, not only shown: "The file now appears under **Knowledge**." A viewer who can't see the screen must still follow the video (WCAG 1.2.5 Audio Description (Prerecorded), Level AA).
- **Say what is seen in a scenario.** A `scenario` scene's `Seen:` line says what the people do; its narration says the words of its label and names its focus prop (P-described), so the scene works without the picture.
- **Short sentences.** 8-16 words. No nested clauses. TTS reads lists and parentheses badly.
- **Write for the ear.** Spell out symbols and abbreviations the way they should be said ("two point four", not "2.4.0" if the TTS stumbles on it).
- **No filler.** No "In this video we're going to...", no "just", no "easily", none of the P-words (`BANNED_WORDS` in `scripts/plan_gates.py`).
- Speaking rate: plan about 2.5 words per second (150 wpm). Every scene's duration is at least its narration length plus 0.5-1.0s of hold.
- **A drafted explainer** also follows "Script rules" in `references/explainer.md`: an opening claim instead of a topic label, a reason with every rule, the strongest fact first, and a recap that answers the opening; P-opening, P-imperatives, P-reason and P-callback check them.

With `--no-voice`, the same script becomes the caption text; plan about 0.35s per word of reading time instead.

## Structure of showhow-plan.md

```markdown
# Showhow Plan: [Title]

## Mode
[howto / update / explainer / promo] - [task, topic, release and range, or product]

## Source
[codebase / general]

## Goal
[howto: "After this video you can ..." / update: "What's new in [version]: ..."]

## Audience
[who, what they already know]

## Before you start
[prerequisites, or "none"]

## Style
- Preset: [`clean`, `friendly`, `release`, `quick-tip` or `hype`; promo: `release` unless named]
- Theme: [frame preset name, or "product theme"]
- Voice: [Kokoro voice id, default `af_heart`]
- Direction: [freeform phrase, inferred or user-provided]
- Interpretation: [one sentence on pacing, voice and visual energy]

## House style
[the `~/.showhow/verdicts.md` rules that apply to this video, and any skipped because a teaching law wins; "none" when the file doesn't exist (house-style.md)]

## Audio
- tts: [kokoro / elevenlabs]
- voice: [ElevenLabs voice id, then " - " and why it fits the style ("Audio planning"); omit for Kokoro]
- model: [ElevenLabs model id, required with elevenlabs]
- music: [bundled / elevenlabs / suno]
- music-model: [ElevenLabs music model id such as music_v2_5, required with music: elevenlabs]
- track: [written by suno_music.py once the Suno track is in work/music: work/music/<file>]
- sfx: [bundled / elevenlabs]
- languages: [this plan's language code, en by default; the source plan may list the whole set for --lang, its own language first (en,nl); a showhow-plan.<lang>.md carries only its own code; any language but en needs elevenlabs]
- sent-to: [required when ElevenLabs is used: "the script is sent to ElevenLabs"]

## Script source (explainer only)
[pasted / drafted]

## Cast (explainer only)
[`no-cast` when the user gave --no-cast (P-actor reads it); omit the section otherwise]

## Formats (explainer, promo and update only)
[explainer: landscape, vertical, square (the default); promo: landscape, feed, vertical (the default); one name renders only that format; an update may list formats (default landscape); howto ignores this section]

## Format: [landscape / vertical / square / feed] - [width]x[height]
[howto and update: replace the placeholder with one format, e.g. "## Format: landscape - 1920x1080"; an explainer or promo uses "## Formats" above instead]
## Target duration: [seconds, from the script word count]

## Visual identity (from the project; `--source general`: from the preset)
- Background / surface / text / muted / accent / border: [exact values]
- Display font / body font: [names]
- Theme: [theme id, e.g. `light`] - background [value], accent [value] (brand/default theme, not a fixture's)

## Product (promo only)
[the product's name exactly as it is said on screen, one line]

## Proof (promo only)
[one line per proof item: "- quote / logo / customer / number: <text> - source: <URL or file>, permission: yes"; a number needs only the source; "none" skips the proof beat]

## CTA (promo only)
[the one action and URL, from the user's input or the brand kit; never invented: write `[NEED: CTA]` when missing]

## Partner (promo only, partner products)
[omit unless the product is a partner's: `- partner: <name>`, `- products: <exact product names>`, `- status: <designation with its solution area>` only when the user states it (references/promo.md, "Partner products")]

## Teaser (promo; update with --teaser)
[one line per master scene: "- Hook - 3s: <short narration line>"; scene names as in the storyboard; promo: hook, one benefit, CTA, `none` only when the user opts out; update: the hook scene, one change scene, the last scene (omit the section without --teaser)]

## Render count (promo only)
[videos to render: languages x formats x (1 master + 1 teaser); shown at stop 1]

## Fictional data substitutions
- [real kind of data] -> [stand-in used on screen]

## Sources (outside steps and `--source general` only)
- [step or section] - [URL, user file or screenshot], read [date]
- Images: [file] - [author, license, URL]; attribution needed: [yes/no]

## Unverified
- [labels or facts you could not confirm, or "none"]

## Narration script
[Full script, one paragraph per scene, labels in **bold**.]

## Storyboard

### Scene 1 - [name] - 4s
Source: [code / outside]
Screen: [which real screen / component is shown, and its state]
Counter: ["Step 1 of 4" (howto), "Change 1 of 3" (update), or none; none in a quick-tip]
Highlight: [the exact element that gets the ring / spotlight / zoom, and when]
Action: [cursor click / typing "value" / select option / drag, or none]
Result: [what visibly changes after the action]
Narration: [the lines for this scene]
Spoken: [optional: the narration as the voice should say it, figures and symbols in words ("six point seven" for "6.7"); captions and on-screen text keep the Narration; omit when the narration reads aloud as written]
Visual: [explainer only: exactly one type from the visual menu in `references/explainer.md` (`VISUALS` in plan_gates.py)]
Layout: [promo and update only, on every voiced body scene: one entry from the layout menu in `references/motion-blocks.md` (L1-L12 or its name); never the same one twice in a row, at most one L3 (P-layout)]
Params: [explainer only, optional: JSON for the visual, e.g. {"kind": "machine", "driver": 12}; every number in it is spoken (P-params)]
Seen: [required in `scenario` scenes, and written for an explainer's outcome and recap: one sentence of what the people do that carries the meaning ("The passer-by stops and reads the note on the monitor"); the transcript reuses it]
Caption: [same as narration, one phrase at a time, within the "Captions match the voice" law in SKILL.md (G-captions)]
On screen: [title cards and labels, if any; every number and **bold label** written here must also be spoken in this scene's Narration (P-described); in a `scenario` scene one label line per line or `;`, each spoken in its own words]
Audio: [click / typing / none; music level; with sfx: elevenlabs the sound prompt, optionally "<prompt>, 2s"]
Transition: [cut / soft fade / slide / zoom-out] -> Scene 2
Hold: [optional: `yes` only for a deliberate still (a result held to be read); G-still skips the scene; omit otherwise]

### Scene 2 - [name] - 8s
[the same fields as Scene 1]

## Chapters
00:00 [Intro]
00:05 Step 1: [...]
...

## Written companion (draft)
[Numbered steps in text form; becomes showhow.md in Step 4.]
```

## Languages (`--lang`)

`--lang en,nl` renders one set of videos per language, in every type and both sources.
Each language has its own plan, gated as today (`plan_gates.py`):

- The source language keeps `showhow-plan.md`; every other language gets `showhow-plan.<lang>.md` next to it (`showhow-plan.nl.md`), with its own `## Audio` and `- languages: <lang>` (its one code).
  The source plan's `- languages:` may list the whole set, its own language first (`en,nl`): the scripts read the first code as the plan's language.
  With one language only (`--lang nl`), that language is the source: `showhow-plan.md` with `- languages: nl`.
- Counters, chapter titles and the "Now try it" scene name are written in the plan's language ("Stap 1 van 4", "Stap 1: Instellingen openen", "Probeer het nu"); the gates read them in en, nl, de, fr, es, it and pt (`STEP_WORD`, `CHANGE_WORD` and `TRY` in `plan_gates.py`).
- Write the source plan first and get it through its gates, then translate it scene by scene: narration, `Spoken:`, captions, on-screen text, chapters, CTA, the written companion and the share copy.
  Keep the structure, counters and timing; only the words change.
- **UI labels** in a codebase source come from the product's localized strings (the project's i18n files or resource bundles); in a general source from the vendor's localized docs, cited in `## Sources`.
  A label found in neither is `[NEED: <label> in <language>]` and fails P-need (every mode, for a plan whose languages are not just `en`) until the user supplies it; never translate a label yourself and present it as the product's.
- Any language but `en` needs `--tts elevenlabs` with a multilingual model id: P-audio fails Kokoro for it.
- **Longer narration.** Dutch (and German, French) run longer than English: plan its scenes with slack, and let `narrate.py` lengthen scenes from the real clips (it never shortens).
  A howto or update whose translated plan breaks a time limit trims words, not steps.
- **One script approval per language.** A promo and an explainer already stop for the script; a howto or update gain a script stop only when a language other than the source language is rendered: show each non-source language's script and wait for approval before narrating it.
  The source-language run is unchanged.
- The render count is languages x formats x (1 master + 1 teaser where there is one): `--lang en,nl` with 2 formats and a promo teaser is 8 renders.

## Scene structure per mode

### howto

| Scene | Purpose | Typical duration |
|---|---|---|
| Outcome | Title + one line: what you'll be able to do, over or beside the product's screen with the finished result, from the first frame: it is the poster, and text alone on a plain ground is a blank thumbnail. | 3-5s |
| Before you start | Prerequisites, only if any. | 3-5s |
| Step 1..N | One action each: point, act, show the result. | 6-15s each |
| Result | The end state, clearly visible, with where to find it later. | 3-6s |
| Now try it | One line inviting the viewer to do the task now, with a concrete example or practice data. | 3-5s |

Mark each subtask boundary in the storyboard (the end of a group of steps that finishes one part of the task) and give it about 2s of silent hold on the result.

### explainer

Scenes, visuals and the script input rules are in `references/explainer.md`.
One voiced sentence per scene, each with a `Visual:`, no counters, a recap before the outro.
The outcome and the recap show the subject beside their line, as a split frame with a person when the video has a cast (`references/explainer.md`, "Opening and recap picture"); P-picture warns when either is text only.

### promo

Scenes are named by their role (`Hook`, `Promise`, `Benefit 1`, `Proof`, `CTA`, optional `Outro`), with no counter.
The shape, copy and proof rules are in `references/promo.md`; P-shape, P-hook, P-time, P-teaser, P-proof, P-need, P-words and P-described check them, and P-partner with a `## Partner` section.

### update

| Scene | Purpose | Typical duration |
|---|---|---|
| Hook + title | The most visual change already moving with "What's new in [product] [version]" as on-screen text within 3s, then the change list as a preview. Must read with the sound off. | 3-5s |
| Change 1..N | What is new (one line) -> where it lives (navigate there) -> show it in 1-2 actions -> why it matters. | 10-20s each |
| How to get it | Update prompt, restart, or "it's already there". Plus where to learn more. | 3-5s |

**Teaser (`--teaser`, opt-in):** an update video gets a short teaser only when asked.
Write a `## Teaser` section with three lines, named by master scene name: the hook scene, exactly one change scene (the one with a Change counter) and the last non-credit scene ("how to get it"), in that order: `- Hook - 3s: <line>`.
A hook or change line names the product or the version.
P-teaser checks the order and the length (`TEASER_MAX` in `plan_gates.py`, the same limit as a promo's); an update without the section gets no P-teaser verdict.
The render wrapper renders, previews (`--stills`) and posters it as it does a promo's teaser (`references/promo.md`, "Teaser"); `--no-teaser` skips it.
Its poster is frame 0, so the hook has "What's new in [version]" on screen from frame 0 (a reveal on the strong cue can settle it, not bring it in); a title that rises in leaves an empty poster.
A `## Teaser` in a howto or explainer plan fails P-parse: teasers are for promo and update.

## Showing the product

Every step must be shown on the real UI.
Options, in preferred order:

1. **Render the real components** from the project's source with fictional data, in the state each step needs. Most faithful, and scenes stay editable.
2. **Screenshot the running app** (dev server in a browser, with fictional data) per step and animate on top: highlight, cursor, zoom. Good when the components are hard to render in isolation.
3. **Rebuild the screen in HTML/CSS** from the project's own styles and exact copy. Use when neither of the above works.

Never use abstract diagrams, stock icons or generic mock-ups for a step that has a real screen.
A simple diagram is allowed only for a concept with no screen (e.g. "knowledge is shared with everyone in the project").

## Pointing and highlighting

For every step, plan the teaching sequence explicitly:

1. **Orient** - the screen is shown wide enough that the viewer knows where they are (sidebar, header visible).
2. **Point** - the target control gets a highlight (ring, spotlight dim, or a slow zoom toward it). The narration names the label at the same moment.
3. **Act** - the cursor moves to it and clicks, or the text types in. Cursor moves are smooth and take 0.5-0.8s, then the cursor rests 0.2-0.3s on the target before it clicks.
4. **Result** - the change is visible; zoom back out if you zoomed in, so the viewer sees the context of the result.

Small controls (icons, menu items) need a zoom of 1.5-2.5x in landscape and more in vertical.
Never highlight more than one control at a time.

## Captions

Captions are on by default.
Place them in a fixed band (bottom in landscape, lower third in vertical) and move them to the top for a scene if the highlighted target sits in that band.
Each cue keeps the "Captions match the voice" law in SKILL.md; G-captions checks it after the render and warns on a cue faster than a captioning guideline's reading rate: slow that narration, the captions stay verbatim.

## Duration check

Sum the scene durations.
Check against the mode limits in `SKILL.md`.
If over the hard limit: cut the least important step or change, or split the video.
If a step's narration needs more than ~15s, the step is too big; split it.

## Custom 3D still

A `scene3d` scene with `"kind": "custom"` (`3d-scenes.md`, "Custom") is the one picture the user can't judge from the plan's words, so Stop 1 shows a still of it.

1. Before Stop 1, write the module and a one-scene composition for it in `work/scene3d-preview/`, starting from a copy of `<skill-dir>/scripts/fixtures/custom-helix/`.
2. Stage it with `stage.py` and the video's theme or brand, as in `step-3-compose.md`.
3. Snapshot the moment the narration names its key part: `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot work/scene3d-preview --at <seconds>`.
4. Look at the still yourself and fix what reads as programmer art (grey fills, missing outlines, the object clipped or under a label), then show it with the script and wait.

A rejected still means a changed module or a different `Visual:`, never a build that goes on past it.

## Per-video prop still

A `scenario` scene may name a prop the library lacks (`explainer.md`, "Scenario"); a prop is a picture the user can't judge from the plan's words, so Stop 1 shows a still of it.

1. Before Stop 1, draw the prop in `composition/props/<name>/` under the contract in `characters.md` ("Props and the office set") and run `prop.py check` on it until it prints `PASS`.
2. Write a one-scene preview composition, `work/prop-preview/index.html`, with the set's layers, the desk and a placeholder for the new prop in its starting state, in the slot it will use (`characters.md` lists the slots):

   ```html
   <!doctype html>
   <html>
     <head>
       <meta charset="utf-8" />
       <style>
         html, body { margin: 0; background: var(--paper); }
         #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: var(--paper); }
         #pv-set { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
       </style>
     </head>
     <body>
       <div id="root" data-composition-id="main" data-start="0" data-duration="2" data-width="1920" data-height="1080">
         <div id="pv-set">
           <svg id="pv-back" data-set="office" data-set-layer="back"></svg>
           <svg id="pv-desk" data-prop="desk" data-slot="desk"></svg>
           <svg id="pv-new" data-prop="<name>" data-state="<state>" data-slot="<slot>"></svg>
           <svg id="pv-front" data-set="office" data-set-layer="front"></svg>
         </div>
       </div>
       <script src="assets/gsap/gsap.min.js"></script>
       <script>
         window.__timelines = window.__timelines || {};
         window.__timelines["main"] = gsap.timeline({ paused: true });
       </script>
     </body>
   </html>
   ```

3. Copy the prop folder into the preview's own props folder, `work/prop-preview/props/<name>/`, where `prop.py inject` looks for a per-video prop.
4. Stage it in the video's theme or brand: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/stage.py work/prop-preview --theme <theme>` (or `--brand <name>`).
5. Fill the set and the props: `uv run --project <skill-dir>/scripts python <skill-dir>/scripts/prop.py inject work/prop-preview`.
6. Snapshot it: `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py snapshot work/prop-preview --at 1 --no-end -o work/prop-preview/stills`; the still is `stills/frame-00-at-1s.png`.
   For a prop with more than one state, change `data-state`, run step 5 and this step again, and show a still per state.
7. Look at the still yourself and fix what reads as programmer art (the prop too small or too big beside the desk, floating off its slot, no ink outline where the library props have one, a state that does not read), then show it with the script and wait.

A rejected still means a changed prop or a different `Visual:`, never a build that goes on past it.

## Audio planning

- **Voice** leads. Everything else sits under it.
- **Kokoro voice**: the `## Style` `- Voice:` id (`af_heart` by default; `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py tts --list` shows them); `narrate.py` uses it unless `## Audio` names a voice.
- **ElevenLabs voice** (`tts: elevenlabs`): pick one that fits the style and the language before Stop 1.
  List the account's voices with the session's ElevenLabs connector (its list-voices tool), or with the SDK when `ELEVENLABS_API_KEY` is set:
  `uv run --project <skill-dir>/scripts --group elevenlabs python -c "import os; from elevenlabs.client import ElevenLabs; [print(v.voice_id, v.name, v.labels) for v in ElevenLabs(api_key=os.environ['ELEVENLABS_API_KEY']).voices.search().voices]"`.
  Prefer premade or the user's own voices (Voice Library voices carry their own terms, `docs/research/suno-elevenlabs.md`).
  Write it as `- voice: <id> - <why it fits>`, the id first (calm and warm for `friendly`, crisp and even for `clean`, brighter for `release` and `hype`), and name the pick at Stop 1.
- **Music**: on by default in every mode and style, howto included (SKILL.md); `clean`, `friendly` and `quick-tip` get a quiet bed ducked under the voice (see `audio.md` for levels); `--no-music` turns it off. `release` plans music louder on the hook, bridges and outro, ducked under the voice, with strong cues picked for the hook, change cards and outro.
- **SFX (howto)**: mainly for visible actions - a soft click on each click, soft key ticks on typing, one gentle accent on the final result.
- **SFX (update)**: plan them around the demos - a soft hit on the hook reveal, card sounds as each change card arrives, a tick for each "New"/"Fixed" tag, a payoff on the outro (a bell is fine). Inside the UI demo, clicks and typing only.
- The full library is available (see `audio.md`); note the moment and intent in the plan, not the filename.

Do not pick exact SFX filenames in the plan; Hyperframes picks them after the animation exists.

## Transition vocabulary

| Style | Preferred transitions |
|---|---|
| `clean` | Cut, or soft fade (0.3s); zoom in/out within a screen |
| `friendly` | Soft fade, gentle slide |
| `release` | Slide or wipe between changes, cut within a change |
| `quick-tip` | Cut |

Transitions within one screen (same app view, different step) should be camera moves (zoom/pan), not fades: the viewer must see it is the same screen.
