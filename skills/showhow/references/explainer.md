# Explainer mode

An explainer is a narrated video about an idea, a mechanism, a place or a piece of history.
Every voiced sentence gets one visual, so the picture always follows the words.
A topic without steps is an `explainer --source general`.
It reuses the source rule in `references/general.md` by reference, not by copy.

Reused from `general.md` (the `--source general` rules) as they are:
- Sources, in order of trust, and "Never invent a label" (Step 1: Gather the facts).
- Topic image order and licensing, credits, and the "Shown as of" note for rebuilt third-party screens.
- Schematics for mechanisms, the 3D rule (never for UI, screens or charts), and honest charts in motion.
- The design system: the theme comes from the lookup order in `SKILL.md`, which defaults to the bundled `showhow` preset; `stage.py` (`step-3-compose.md`) copies its `FRAME.md` and fonts and writes the token set, for a preset or a brand kit alike.

What this file replaces: the step shape, the counters and the "Now try it" ending.

## Script input

There are two inputs.

- **A pasted script** is narrated word for word.
  The only change allowed is respelling a word in the TTS input; captions, plan and companion keep the user's text.
  There is no approval stop for it: write `## Script source` as `pasted` and go on to the plan.
- **A topic** gets a drafted script under the script rules in `references/step-2-plan.md` and "Script rules" below, every fact tied to a source in `work/sources.md`.
  Write `## Script source` as `drafted`, show the script, and **stop 1**: wait for the user's approval before building anything.

For the Step 1 gate, answer the explainer rubric in `step-1-inspect.md` in `work/inspect.md`.

A fact you can't source is written `[NEED: <what is missing>]` in the script, never guessed.
`plan_gates.py` fails P-need while any `[NEED` is left, so the video can't render with a hole in it; ask the user to fill each one.

## Script rules

A drafted script follows these rules without being asked.
A pasted script is narrated as written: the wording rules and their gates skip it, and only P-actor and P-text apply.
Check each rule yourself before running the gate; `scripts/plan_gates.py` owns every limit, and its failures name the scene, the sentence and what to do instead.

- **Opening.** The outcome scene's first voiced sentence is a concrete claim or question about the viewer's world that names the topic, short enough for P-opening.
  The next sentence promises the answer.
  The outcome scene's `On screen:` repeats the claim in a few words, so the first seconds work muted.
  The claim stands beside a picture of the subject, never on a blank page: the outcome scene is the poster ("Opening and recap picture").
  Never open on a topic label ("This is how to ..."); P-opening fails the openers in `OPENERS`.
  This is still "outcome first": the outcome is the question the video answers plus the promise of the answer.
- **Reasons.** A point is the rule, then one sentence of why that names who or what is affected ("a bigger axolotl bites the smaller one's gills", not "this can cause injury").
  In a scenario topic the why is the `wrong` beat.
  Never stack instructions: P-imperatives fails a run of them, and P-reason warns when an instruction has no reason in its scene or the next.
- **Strongest fact first.** The most surprising sourced fact goes in the opening or the first point, and a later rule or the recap depends on it.
  Delete each interesting fact in your head: if nothing later needs it, cut it or move it to the written companion.
  No gate checks this; at the script approval stop, say which fact leads and what depends on it.
- **Three or four points**, each with one concrete anchor: a number with a unit, a named object or a worked example.
- **Recap.** One or two sentences that answer the opening in the opening's own nouns, with no "In summary"; P-callback warns when the recap shares no noun with the opening.
- **No hype words.** P-words runs on every drafted explainer, with the short list of words that have no literal use (`EXPLAINER_BANNED_WORDS`); "an unlocked screen" is a fact, not hype.
- A fact in the opening is sourced like any other, or written `[NEED: ...]`.

Two structure rules hold for every explainer, pasted too:

- **Somebody acts.** A behaviour topic has `scenario` scenes; P-actor counts how many body sentences are instructions to decide it is one, and passes when the plan's `## Cast` is `no-cast`.
- **Not mostly text.** P-text fails when too many voiced body scenes (all but the outcome and the recap) are `card` or `kinetic-type`.

Promo's hook rule (`references/promo.md`) is a different rule: a promo hooks on the buyer's pain, an explainer on the topic's surprise.

**Worked example.** Before, a topic label and a list of rules:

> This is how to keep an axolotl healthy at home.

After, the opening, the first point and the recap, as storyboard scenes (the facts are not yet sourced, so P-need holds the render; the scenario scenes' `Params:` are left out here).
`scripts/test_plan_gates.py` runs this block through the gate with its markers removed, so it stays an example that passes:

```
### Scene 1 - Outcome - 9s
Narration: Two axolotls in one tank can bite each other's legs. [NEED: source] Three habits keep yours healthy, and each has a reason.
Screen: a close-up of the tank with a big and a small axolotl in it, the keeper beside it; the line on a panel
Visual: flat-scene
Seen: Beside the line, a close-up of the tank: a big axolotl and a small one, and the keeper leaning in to look.
On screen: Axolotls bite each other.

### Scene 2 - Same size, wrong - 6s
Narration: A bigger axolotl can bite the legs or gills of a smaller one. [NEED: source]
Visual: scenario
Seen: The keeper puts a big axolotl in with a small one, and the big one snaps at its gills.

### Scene 3 - Same size, right - 9s
Narration: Only keep axolotls of the same size in one tank. [NEED: source] If one grows faster, move it out so the smaller one keeps its gills.
Visual: scenario
Seen: The keeper lifts the big axolotl into a tank of its own.

### Scene 4 - Recap - 6s
Narration: Same size, cool water, regular food: that is how two axolotls stay whole. [NEED: sources for water and food]
Screen: the same close-up, two axolotls of one size in the tank; the answer on the panel
Visual: flat-scene
Seen: The same close-up: two axolotls of one size in the tank, and the keeper smiling beside it.
```

The bite is the strongest fact: it opens the video and is the reason for the first point.
The reason comes first as the wrong beat and names who is hurt; the rule follows with its anchor ("same size") and says why again ("so").
The recap answers the opening in its nouns ("axolotls").
The opening and the recap are the same split frame, the line beside the tank and the keeper: first with the problem in it, then with the answer.

## Shape

Outcome -> Name the parts -> one scene per voiced sentence, grouped into sections -> Recap.

| Scene | Purpose | Typical duration |
|---|---|---|
| Outcome | The opening claim or question about the viewer's world, then the promise of the answer ("Script rules"); `On screen:` repeats the claim beside a picture of the subject ("Opening and recap picture"). Reads with the sound off, and is the poster. | 3-5s |
| Name the parts | One short scene: the 2-4 parts the explanation uses, each labelled on one picture with what it does in a few words (pre-training: Mayer, Mathias & Wetzell 2002). | 5-8s |
| Sentence scenes | One voiced sentence, one visual, as long as the narration plus 0.5-1.0s of hold. No step minimum. | 3-10s each |
| Recap | The answer to the opening, in its own nouns, in one picture and one or two sentences; the opening's picture with the answer in it ("Opening and recap picture"). | 4-8s |

- No step counter anywhere ("2 of 5" turns an explainer into a checklist).
- Each scene's picture starts entering on the scene's first frame; later parts wait for their words.
  A visual that waits for its first word leaves the plain ground on screen for 6-12 frames between scenes, and G-blank fails it (seen on the first full render).
- Group the sentence scenes into 2-4 sections; each section is a chapter in `chapters.txt`, named for what it explains.
  The first section also holds the outcome and the parts scenes (chapters start at 00:00), and the last one the recap; the credits outro belongs to no section.
- Length: SKILL.md's explainer shape sets the target and the limit, and P-time checks them; over the target is a warning, over the limit fails: cut sentences or split the video.
- Style `friendly` unless the user names another.
  Music is on by default, bundled and ducked under the voice (`references/audio.md`); `--no-music` wins.
- Readability, one-picture-per-point and "works muted" from the teaching laws still apply.

## Opening and recap picture

The first frame of every video shows the subject and the claim, never text alone: the render takes the poster from the outcome scene, so a line of type on a plain ground becomes a blank thumbnail.

- **With a cast** (the plan has `scenario` scenes), the outcome is the split frame: the claim on a paper panel, and beside it a close-up of the set with every problem of the video in view and one person acting on it (a stranger reading the unlocked screen).
  The recap mirrors it: the same close-up with every prop in its safe state, the doer where the stranger stood, and the answer on the panel.
  How to build and lay it out in each format is in `references/scenario.md`, "Opening and recap"; `scripts/fixtures/scenario-opening/` is the worked example.
- **Without a cast** (`no-cast`, or a topic with no scenario scenes), the same split holds with the subject's own picture: a licensed photo, a map, the first state of the diagram or the 3D stage, with the claim beside or over it.
- Both are settled from the scene's first frame: nothing fades or rises in, and a part that moves (an underline under the key word as it is said, the person's lean) starts from a complete picture.
- In the plan both scenes are `Visual: flat-scene` (or the type of the picture: `photo`, `map`, `scene3d`), with a `Screen:` line naming the close-up and a `Seen:` line saying what the person does, or without a cast what the picture shows; `transcript.md` reuses `Seen:`.
  `card` and `kinetic-type` are text only: P-picture warns on either in the outcome or the recap.

## Visual menu

Each voiced scene carries `Visual: <type>`, exactly one value from this table, and optionally `Params: {json}` for types that need numbers or names.
Parallax or other decorative motion is for the intro only; it never competes with an explanation.

| Type | Use it for | How it plays |
|---|---|---|
| `flow` | A process or sequence | Boxes and arrows that build line by line, in the order the voice says them |
| `chart` | Numbers and comparisons | Bars or lines from zero; axes first, then values (honest charts, `general.md`) |
| `map` | Where something is | Static map with a labelled locator for each place named |
| `photo` | The real thing | A licensed photo (`general.md`), cropped or slowly zoomed to the part being discussed |
| `card` | One number, name or quote | Big text, one idea, held until the sentence ends |
| `stroke-reveal` | A diagram or route built line by line | DrawSVG on paths, constant speed, connector before label (`motion-2d.md`) |
| `kinetic-type` | A definition, rule or phrase to remember | SplitText whole words out of a mask, 5 frames apart (`motion-2d.md`) |
| `data-anim` | A quantity changing | Counter tween with `onUpdate`/`textContent`, bars grown from their baseline (`motion-2d.md`) |
| `morph` | "A becomes B", or a match cut between scenes | MorphSVG between two paths, same position and size either side (`motion-2d.md`) |
| `flat-scene` | An abstract process as a concrete picture | Flat or isometric SVG from primitives, timeline stagger, MotionPath for travellers (`motion-2d.md`) |
| `parallax` | The intro scene only | Layers pushed at depth-scaled speeds (`motion-2d.md`); the gate rejects it anywhere but scene 1 |
| `scene3d` | Something whose shape is the point: a working machine, a globe, a hero number | One 3D stage per video, reused across scenes; `Params:` names the `kind` and its numbers, or a `model` (`references/3d-scenes.md`) |
| `scenario` | A behaviour or a policy: what a person does, and what happens | A cast person at a filled set shows the wrong way and its consequence, then the right way; `Params:` as in "Scenario" below |

The 2D motion rows have a recipe each in `references/motion-2d.md`.
Later releases add rows here; `VISUALS` in `scripts/plan_gates.py` is the list the gate checks against, so a new type is one row here and one entry there.
`scripts/test_plan_gates.py` fails when this table's types and `VISUALS` differ.
A scene with no voice (a title, a hold) needs no `Visual:`.
Every fact shown in a visual is also spoken in that scene (P-described).

## Scenario

Use `scenario` for the point scenes of an explainer whose topic is a behaviour or a policy (what people should or should not do).
The outcome and the recap are not `scenario` scenes (they have no beat); they show the same set as the split frame of "Opening and recap picture".
A mechanism (how something works) still gets a schematic, and the 3D rule is unchanged.
`--no-cast` turns the default off: write `no-cast` under `## Cast` in the plan, and the video uses the other visual types.
Scenario is explainer-only.

One set per video, reused by every scenario scene; the camera moves to the prop in question, the set does not change.
The people come from the cast lookup in `SKILL.md`.
A `wrong` beat shows the behaviour and its consequence; a `right` beat starts from the reset set and shows the correct behaviour.
How to compose the beats (labels, the reset, where people stand, the per-format layout) is in `references/scenario.md`, with `scripts/fixtures/scenario-demo/` as the worked example.

`Params:` is a JSON object:

| Key | Value |
|---|---|
| `set` | The set name; `office` is the only shipped set (`assets/sets/`) |
| `beat` | `wrong` or `right` |
| `who` | One or two cast names, the doer first |
| `props` | Each prop in the scene and its state in this scene: `{"desk": "default", "monitor": "locked"}` |
| `focus` | The prop this scene is about; one of `props` |

```
Visual: scenario
Params: {"set": "office", "beat": "wrong", "who": ["person", "librarian"], "props": {"desk": "default", "monitor": "unlocked", "sticky-note": "default"}, "focus": "sticky-note"}
Seen: The passer-by stops and reads the note on the monitor.
```

Every scenario scene has a `Seen:` line: one sentence of what the people do that carries the meaning.
The narration says the label's words and names the focus prop (P-described); `transcript.md` reuses `Seen:` as what is seen.

A prop the library lacks is written for this video, in `composition/props/<name>/` (`prop.svg` and `prop.json`, the contract in `references/characters.md`, "Props and the office set").
The gate accepts it only when `prop.py check` passes on it, and a prop of that name in the set's library is used instead.
Show its still at the script approval stop (`references/step-2-plan.md`, "Per-video prop still").

## Stop 2: preview stills

Explainer only.
After `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py check` passes and before the render, write one still per scene in each chosen format to `work/preview/<format>/scene-NN.png`, show them, and wait for the user's approval.
Other modes keep "render without waiting".

- **Command:** write `captions.srt` first (`references/step-4-deliver.md`), then
  `uv run --project <skill-dir>/scripts <skill-dir>/scripts/render.py composition <video-name>.mp4 --work work --plan showhow-plan.md --stills`.
  For every format in the plan's `## Formats` it writes the per-format copy in `work/formats/<format>/` (the copy the render will use) and snapshots it once per scene to `work/preview/<format>/scene-NN.png`; nothing renders.
- **Moment:** each scene's settled moment, 0.1 s after the scene's last caption cue ends in `captions.srt` (at most 0.1 s before the scene ends; 0.3 s before the end for a scene without a cue).
  So the visual must have finished building by then.
- **Captions and the still:** end each scene's last cue after the voice and its G-captions reading time, and give the scene enough hold after it; a cue held to the scene's end leaves no caption-free moment, and its still shows the caption.
- **Approval:** list the stills by scene and format, say what each shows in one sentence, and stop.
  A rejected still means fix the composition, re-run `check`, redo only the stills that changed and ask again.
  Render only after the user approves.

## Plan template additions

On top of `references/step-2-plan.md`:

- `## Mode` is `explainer`.
- `## Script source` is `pasted` or `drafted`; anything but `pasted` gets the script rules.
- `## Cast` is `no-cast` when the user gave `--no-cast`; omit it otherwise. P-actor reads it.
- `## Narration script` has one `### <section>` heading per section; P-render counts them against `chapters.txt`.
- `## Formats` lists the formats to render; the default is all three (`landscape, vertical, square`); one name renders only that format.
- Each storyboard scene has `Visual:` and, when the type takes numbers or names, `Params:`; `Counter:` is `none`.
- `## Sources` and `## Unverified` stay, as for any `--source general` video.

## Gates

`uv run --project <skill-dir>/scripts <skill-dir>/scripts/plan_gates.py showhow-plan.md` runs after the plan and again with `--chapters` and `--video` after the render:

- **P-need:** no `[NEED` marker in the narration.
- **P-visual:** every voiced scene has exactly one known `Visual:`; an unknown type is named in the failure.
- **P-time:** the total stays under the explainer limit; a total outside the target passes with a warning.
- **P-end:** the last scene before the outro is a recap.
- **P-params:** a `scene3d` scene has a known `Params.kind` or a `Params.model`, and every number in its `Params:` (strings like `"40%"` included) is spoken in the narration.
  A globe needs a country code from the bundled map or a route of `{"name", "lat", "lon"}` places (`references/3d-scenes.md`).
- **P-params, scenario:** a `scenario` scene has a known `set`, props that exist (in the set's library, or in `composition/props/` and passing the prop check) in a state they define, a `focus` among its `props`, a `beat` of `wrong` or `right`, and one or two names in `who`.
  A `wrong` beat is followed by a `right` beat with the same `focus` before the next focus or the recap.
  Every failure names the scene and what is allowed instead.
- **P-described:** as in every mode, and on top of that a `scenario` scene needs a filled `Seen:` line (no placeholder or `[NEED`), every label line of its `On screen:` spoken word for word, and its focus prop named.
  Every label word outside `LABEL_STOP` counts; `word_forms` in `plan_gates.py` matches case, accents, contractions, plurals, -ed and -ing, and number words against digits, but not irregular forms ("left" for "leave") or spelling variants.
  A leading "Wrong" or "Right", alone or before a colon, hyphen, dash or comma, is exempt.
  The focus is named by its full name, any one word of it, or a `spoken` name from its `prop.json` (the monitor's is "screen").
  The failure names the scene, the line and the missing words.
- **P-opening** (drafted): the outcome scene's first sentence is within the limit and opens on no topic label, and the scene has `On screen:` text within its limit.
- **P-imperatives** (drafted): no run of instruction sentences in the narration, in scene order; the detector's verb list is `VERBS`, and a sentence it can't classify is no instruction.
- **P-reason** (drafted, warning): a scene of instructions with no reason marker in it or the next scene, unless the next scene is a `wrong` beat.
- **P-callback** (drafted, warning): the recap shares no noun with the opening.
- **P-words:** every drafted explainer, whatever its style: `EXPLAINER_BANNED_WORDS` as whole words, or the full list in the hype style.
- The outcome is the first scene before any outro, the recap the last; the body is the voiced scenes between them.
- A `## Script source` that is absent or still the placeholder counts as drafted, and the failure says so.
- **P-actor:** a behaviour topic has a `scenario` scene, or `## Cast` is `no-cast`.
- **P-text:** the voiced body scenes are not mostly `card` or `kinetic-type`.
- **P-picture** (warning, pasted too): the outcome or the recap is `card` or `kinetic-type`; the warning names the split frame when the plan has a cast.
- A warning prints and passes, as P-time's does.
- **P-render** (with `--chapters` and `--video`): one chapter per `### ` section heading in `## Narration script`, or 2-4 chapters when the script has no headings.
- There is no P-steps or P-action: explainers have no counters.

## Deliverables

As in other modes, with one change: `showhow.md` is the script as a short article, one heading per section with the section's narration as paragraphs, then a numbered **Sources** list (the URLs and user files from `work/sources.md`).
`chapters.txt` has one line per section.
