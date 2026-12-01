# brag study: rules for a `--reel` option

Read on 2026-12-01 from `latent-spaces/brag` at commit `06379432a924` (2026-11-15), MIT.
Every file below was fetched with `gh api repos/latent-spaces/brag/contents/<path>` and read in full, not summarised.
Citations read `path:lines` and point into brag's repo unless they start with `showhow:`.
`skills/brag/slim.md` and `skills/brag-slim/SKILL.md` are byte-identical (checked with `cmp`, and enforced by `scripts/check-brag-slim.mjs:3-19`), so slim rules cite `skills/brag-slim/SKILL.md`.
Numbers that brag does not give, and that the spec sets anyway, are marked "showhow choice".

## What brag is

brag turns a project into a 15-25 second launch video with music, motion and share copy, voice off by default (`skills/brag/SKILL.md:19`, `skills/brag/SKILL.md:162`, `skills/brag/SKILL.md:14-17`).
The full workflow writes a plan and a composition brief and hands the build to Hyperframes (`skills/brag/SKILL.md:102-124`).
On Opus 5.5, Sonnet 5.5 and Fable 5.2 it hands off to brag-slim, one file that builds the whole video with local tools (`skills/brag/SKILL.md:12`, `skills/brag-slim/SKILL.md:1-10`).
The launch site sells it as a "twenty-second launch video" (`docs/index.html:7`, `docs/index.html:47`, `docs/index.html:128`).
showhow started as a fork of brag (`showhow:README.md:304`), and its bundled tracks, cue presets and `analyze_music_cues.py` are brag's (`showhow:skills/showhow/assets/music/cues/`, `showhow:skills/showhow/scripts/analyze_music_cues.py`).

## 1. Structure

The pattern is Hook (2-3s), Reveal (2-4s), 2-3 sharp highlights (5-12s), Punchline/outro (2-4s) (`skills/brag/SKILL.md:177-181`, `skills/brag-slim/SKILL.md:65`).
It is "a starting shape, not a template" (`skills/brag/SKILL.md:181`).
Total length is 15-25 seconds, "not one second more without a reason", and narration does not extend it (`skills/brag/SKILL.md:162`).
The sweet spot is 18-22 seconds (`skills/brag/references/step-2-plan.md:124`, `skills/brag-slim/SKILL.md:69`); slim defaults to about 20 seconds (`skills/brag-slim/SKILL.md:18`).
Under 15 seconds is "too thin", over 25 means cut a scene (`skills/brag/references/step-2-plan.md:122-123`).
An explicit `--duration` replaces the window, and the plan states the number (`skills/brag/references/step-2-plan.md:118`).
The plan gate is "scene durations sum to 15-25 seconds" (`skills/brag/SKILL.md:110`).

Scene counts and seconds per tone:

| Tone | Scenes | Seconds per scene | Source |
|---|---|---|---|
| `default` | 4-5 | 3-5 | `skills/brag/references/tones.md:15` |
| `polished` | 3-4 | 4-6 | `skills/brag/references/tones.md:48` |
| `yc-parody` | 4-5, one claim each | not given | `skills/brag/references/tones.md:74` |
| `chaotic` | 6-8 | some under 2, never over 4 | `skills/brag/references/tones.md:109` |
| `deadpan` | 3-4 | 4-7 | `skills/brag/references/tones.md:143` |
| `cinematic` | 4-5 | 3-5 | `skills/brag/references/tones.md:174` |
| `app-store` | 4-6 | not given | `skills/brag/references/tones.md:209` |

The same counts appear in `skills/brag/references/step-2-plan.md:104-114` and `skills/brag-slim/SKILL.md:84-92`.
If the user points at one part (a new version, a feature), the video is about that part (`skills/brag-slim/SKILL.md:63`).
Clear to a stranger: after one viewing they know what it does, who it is for and how to get it (`skills/brag-slim/SKILL.md:70`).

## 2. Hook craft

"The first 2 seconds determine whether someone keeps watching. Plan the hook before anything else." (`skills/brag/SKILL.md:172`, `skills/brag-slim/SKILL.md:71`).
The plan template puts the hook first and asks what "earns the next 20 seconds" (`skills/brag/references/step-2-plan.md:25-27`).
The site applies the same rule to itself: proof inside 5 seconds, land the joke in 2 (`PRODUCT.md:11`, `PRODUCT.md:45`); the horse-tinder benchmark wants the joke in under 3 seconds (`examples/horse-tinder/PRODUCT.md:9`).
The reading-time rule gives the hook line the longest hold (`skills/brag/references/step-2-plan.md:131`).

Hook styles and brag's own examples, by tone:

| Tone | Hook style | Example | Source |
|---|---|---|---|
| `default` | A question or observation that sets up the reveal | "Dating apps were built for humans. / Obvious mistake." | `skills/brag/references/tones.md:17-21` |
| `polished` | One strong image or the product name at full scale | none | `skills/brag/references/tones.md:50` |
| `yc-parody` | The problem stated completely seriously | "Every day, taxis carry us. / But who carries the taxis?" | `skills/brag/references/tones.md:76-80` |
| `chaotic` | Something that shouldn't exist, at full volume | "TRANSPORTATION WAS TOO CALM." | `skills/brag/references/tones.md:111-114` |
| `deadpan` | A quiet observation, no setup | "I used to fear the sky." | `skills/brag/references/tones.md:145-148` |
| `cinematic` | A sweeping statement about the world | "For too long, / fish were told to stay underwater." | `skills/brag/references/tones.md:176-180` |
| `app-store` | Product name plus tagline | "Psychologists for Chatbots. / Because even helpful assistants need help." | `skills/brag/references/tones.md:211-215` |

What the examples share: 4-7 words per line, at most two lines, a setup that the next scene pays off, and no feature name.
Humor comes from the project's own absurdity, not from trying (`skills/brag/SKILL.md:174`).
A hook may type out character by character with key sounds (`skills/brag/references/step-2-plan.md:180`).

## 3. Typography and copy

Words per card: one idea per scene (`skills/brag/references/tones.md:23`); one feature per scene, "No bullets. No lists." (`skills/brag/references/tones.md:52`); chaotic highlights are one word or one number per beat (`skills/brag/references/tones.md:116`).
A 4-second scene holds 2-3 short reads at the floor, not 6; cut copy or split the scene, never speed it up (`skills/brag/references/step-2-plan.md:137`).

Case and weight per tone:

| Tone | Case | Weight and treatment | Source |
|---|---|---|---|
| `default` | Mixed | Comfortable weight, words breathe | `skills/brag/references/tones.md:13` |
| `polished` | Mixed | Light to medium, generous letter-spacing | `skills/brag/references/tones.md:46` |
| `yc-parody` | Sentence | Heavy or medium, Courier-adjacent for data, no decoration | `skills/brag/references/tones.md:72` |
| `chaotic` | ALL CAPS | Heavy, slightly oversized, some words tilted | `skills/brag/references/tones.md:107` |
| `deadpan` | Mixed | Large, sparse, lots of empty space | `skills/brag/references/tones.md:141` |
| `cinematic` | ALL CAPS or heavy mixed | Full-bleed, large | `skills/brag/references/tones.md:172` |
| `app-store` | Title | Medium, clean | `skills/brag/references/tones.md:207` |

Readable time, the core numbers:

- Short label or 1-3 word line: about 0.8s settled (`skills/brag/references/step-2-plan.md:130`, `skills/brag/SKILL.md:164`).
- Headline or sentence: about 0.3s per word, minimum about 1.2s (`skills/brag/references/step-2-plan.md:131`).
- "Settled" means entered and not yet exiting (`skills/brag/references/step-2-plan.md:128`), counted from when the whole line is on screen (`skills/brag-slim/SKILL.md:74`).
- Entrances and transitions stay at 0.3-0.6s; "fast-in, then hold - never fast-in, then gone" (`skills/brag/references/step-2-plan.md:133`, `skills/brag/SKILL.md:164`).
- Text that is only texture does not need to be read (`skills/brag-slim/SKILL.md:74`).

Banned and required language:

- "Streamline your workflow" is banned; use the project's own copy and claims (`skills/brag/SKILL.md:170`, `skills/brag-slim/SKILL.md:73`).
- The site bans "elevate", "supercharge" and "unlock" (`PRODUCT.md:38-39`).
- Share copy has no "excited to share" (`skills/brag/references/step-4-deliver.md:84`, `skills/brag-slim/SKILL.md:107`).
- Grounding: names, numbers, capabilities and quotes must appear in the project; tone, jokes, hooks and connective lines are free to invent (`skills/brag/references/step-3-compose.md:215-237`).
- Small illustrative UI text (a filename, an "Exported" toast) is fine; invented claims, numbers or testimonials are not (`skills/brag-slim/SKILL.md:72`).

## 4. Motion and transitions

Transitions per tone:

| Tone | Transition | Source |
|---|---|---|
| `default` | Crossfade or clean slide | `skills/brag/references/tones.md:34` |
| `polished` | Slow crossfade, 0.6-0.8s | `skills/brag/references/tones.md:60` |
| `yc-parody` | Hard cut or 0.2s crossfade | `skills/brag/references/tones.md:95` |
| `chaotic` | Hard cut, flash cut (white or black frame), zoom cut 1.2 to 1.0 | `skills/brag/references/tones.md:129` |
| `deadpan` | Very slow crossfade 0.8-1.0s, or a long hold | `skills/brag/references/tones.md:160` |
| `cinematic` | Dramatic wipe, or crossfade with scale 0.95 to 1.0 | `skills/brag/references/tones.md:195` |
| `app-store` | Clean slide or wipe, 0.35-0.45s | `skills/brag/references/tones.md:229` |

The short table is in `skills/brag/references/step-2-plan.md:225-237`.
Pace comes from motion and cuts, never from pulling text early (`skills/brag/SKILL.md:164`).
"Make it alive": things appearing one by one, simulated clicks, swipes and typing beat static slides (`skills/brag-slim/SKILL.md:75`).

"Every frame postable" means any frozen frame is worth sharing (`skills/brag-slim/SKILL.md:77`, `PRODUCT.md:43`).
In practice brag enforces it three ways: stills from every scene and from mid-transition before the full render, fixing overflow, collisions and low contrast (`skills/brag-slim/SKILL.md:102`); WCAG contrast as a hard error in `hyperframes check`, with `--no-contrast` not accepted and "0/0 text checks" treated as unverified (`skills/brag/references/step-4-deliver.md:10-12`); and a poster taken from a settled frame (`skills/brag/references/step-4-deliver.md:50-59`).

Avoiding muddy crossfades: "A plain crossfade between two busy layouts makes a muddy double exposure; stagger it (old content out, then new content in) or dip through the background" (`skills/brag-slim/SKILL.md:102`).
Mid-transition still times come from the timeline, at each element's exit end and the next one's entry start, because an overlap of a frame or two falls between hand-picked stills (`skills/brag-slim/SKILL.md:102`).
Hidden scenes use `display: none`, not `visibility: hidden`, which a child's `visibility: visible` overrides (`skills/brag-slim/SKILL.md:100`).
Every frame is a pure function of time, and fonts and images load before each capture (`skills/brag-slim/SKILL.md:100`).
Audio-reactive motion stays subtle: glow, card presence, background warmth; no waveforms, equalizers, strobing or text scaling that hurts reading (`skills/brag/references/audio.md:9-28`, `skills/brag/references/step-3-compose.md:85`).

## 5. Music and sound

Defaults: music and SFX on unless `--no-music`, `--no-sfx`, missing assets, or silence is the planned joke (`skills/brag/references/audio.md:3-5`, `skills/brag/references/step-2-plan.md:189`).

Tempo choice:

- slim chooses the tempo at plan time and puts every cut on a beat (`skills/brag-slim/SKILL.md:61`).
- The full workflow picks one of five bundled tracks by tone (`skills/brag/references/audio.md:226-234`); cue presets give the tempos: vol-1 120.19 BPM (`skills/brag/assets/music/cues/happy-beats-business-moves-vol-1-by-ende-dot-app.music-cues.md:5`), vol-9 and vol-11 114.84 BPM, vol-10 and vol-12 109.96 BPM (the same `:5` line in each preset).
- At 110+ BPM beats land about 0.5s apart, too fast for a new text line per beat (`skills/brag/references/step-2-plan.md:138`).

Beat grid and cue sources:

- Three sources, richest first: a bundled preset, `analyze_music_cues.py` on any track, or `npx hyperframes beats` (`skills/brag/references/audio.md:248-288`).
- The analyser scores each beat as `0.45*onset + 0.25*local contrast + 0.20*rms + 0.10*bass` (`skills/brag/scripts/analyze_music_cues.py:86`), keeps cues at intensity 0.45 or more (`:215-219`), at least 0.18s apart (`:96-102`), at most 64 across the track (`:117-122`), plus the window's own top cues, default window 0-25s and 10 cues (`:292-294`).
- Its one test proves a late window keeps its cues past the 64 cap (`skills/brag/scripts/tests/test_analyze_music_cues.py:12-17`).
- vol-1's beat grid starts at 3.02s (`skills/brag/assets/music/cues/happy-beats-business-moves-vol-1-by-ende-dot-app.music-cues.md:10`): its first 3 seconds have no beat, so a reel that starts the track at 0 has no beat under its hook.

How cuts lock to beats:

- Major reveals move toward a strong cue within about ±0.15s; smaller entrances snap to a beat within about ±0.10s (`skills/brag/references/audio.md:290-297`, `skills/brag/references/step-3-compose.md:82`).
- Lock 1-3 strong cues per 15-25s video (`skills/brag/references/audio.md:295`).
- Sequential items use consecutive beats, marked `// beat-grid: ...`; locked reveals are marked `// beat-locked: 5.80s` (`skills/brag/references/step-3-compose.md:160-172`).
- Readable text with beats under about 0.6s apart: snap to every other beat, or reveal quickly and hold the set (`skills/brag/references/step-3-compose.md:174`).
- Readability beats the grid: "Do not force every tween onto a beat" (`skills/brag/references/step-3-compose.md:178`).
- slim is stricter: every part, drums, bass, melody and effects, plays on one grid counted from the first frame (`skills/brag-slim/SKILL.md:96`).

SFX mixing:

- Levels: music bed 0.3-0.4, deadpan or restrained 0.12-0.22, never above 0.5; SFX 0.55-0.85, softer for polished and deadpan (`skills/brag/references/audio.md:244`); app-store SFX at 0.65-0.75 (`skills/brag/references/audio.md:179`).
- Count per tone: default 3-5, polished 2-3, yc-parody 2-3, chaotic dense, deadpan 1-2, cinematic 2-3 big ones (`skills/brag/references/audio.md:169-179`).
- Timing: SFX at the start of the animation; entry pop 0.0-0.1s before the first visible frame; transition SFX at the transition start; a success hit when the stat is fully visible; in a stagger, accent the first, last or strongest item (`skills/brag/references/audio.md:200-216`).
- Sound and motion of a sequential event land on the same timestamp (`skills/brag/references/step-3-compose.md:180`).
- Key: slim writes music and effects as one piece, "effects in the same key and the same space as the music", effects soft under the music, nothing harsh or spiky, repeated small sounds in the background (`skills/brag-slim/SKILL.md:96`).
- Full brag has no key rule; it filters by high-frequency risk from `sfx-analysis.md` instead (`skills/brag/references/audio.md:84`, `skills/brag/references/step-3-compose.md:180`).
- Each overlapping SFX gets its own ascending track index above the music (`skills/brag/references/audio.md:307-315`).

Voice:

- Off by default; only `--voice` turns it on, for that run only (`skills/brag/SKILL.md:14-17`, `skills/brag/SKILL.md:50`).
- With voice off there is no script, no TTS, no ducking and no voice track; the export is "entirely voice-agnostic" (`skills/brag/references/step-3-compose.md:112-118`).
- With voice on, music ducks to 0.12-0.15 and the 15-25s window still holds (`skills/brag/references/step-3-compose.md:133-139`).
- Narration complements the visuals and does not read the visible text (`skills/brag/SKILL.md:62-68`).

Music start and end:

- The bed starts at `data-start="0"` and runs the whole video (`skills/brag/references/audio.md:241`).
- Endings per tone: "fade under final logo" (`skills/brag/references/step-3-compose.md:61`), "Product name. Tagline. Silence." (`skills/brag/references/tones.md:58`), "Cut to black" (`skills/brag/references/tones.md:123`), "Music swell implied" (`skills/brag/references/tones.md:189`), a final SFX may ring over the music (`skills/brag/references/step-3-compose.md:84`).
- brag gives no fade length and no music start offset.

## 6. Showing the product

- At least one scene shows actual UI, copy or a key visual; no abstract filler (`skills/brag/SKILL.md:168`).
- Preference order: a working-app moment, a recreated UI element, the core concept animated, then a text-forward sequence for copy-driven products (`skills/brag/references/step-2-plan.md:140-149`).
- slim reuses the real thing: render the project's components, compile its own stylesheet, mirror markup with copied class lists, rebuild by hand only last (`skills/brag-slim/SKILL.md:37`, `skills/brag-slim/SKILL.md:72`).
- The working app doing its job beats a landing page describing it (`skills/brag-slim/SKILL.md:72`); find the 2-3 beats entry, key action, result (`skills/brag/references/step-1-inspect.md:19-26`, `skills/brag/references/step-1-inspect.md:76-84`).
- Real UI versus cards: when a flow exists, the centerpiece scenes show it, and stat cards, headline blocks or the hero appear at most once, as a frame around the flow (`skills/brag/references/step-2-plan.md:151-166`).
- Simulated interaction is committed in the plan per scene: "Simulate a right-swipe on Thunder's profile card", a cursor clicking, text typed into a field (`skills/brag/references/step-2-plan.md:168-183`).
- Placeholder people only: real records never appear (`skills/brag/SKILL.md:168`, `skills/brag/references/step-1-inspect.md:130-132`).
- The benchmarks show the material brag expects: horse-tinder's swipe card, match banner and feature trio, and taxi-for-taxis' live dispatch map and three-step flow (`examples/horse-tinder/index.html`, `examples/taxi-for-taxis/index.html`); psychologists-for-chatbots names its intake form as the centerpiece (`examples/psychologists-for-chatbots/PRODUCT.md:27`).

## 7. Checks before and after render

- Plan gate: the 15-25s sum (`skills/brag/SKILL.md:110`).
- Pre-render gate: `npx hyperframes check` with zero errors, contrast included and actually audited (`skills/brag/SKILL.md:124`, `skills/brag/references/step-4-deliver.md:5-12`).
- Optional snapshot of key frames, then a preview URL for the user (`skills/brag/references/step-4-deliver.md:14-26`).
- Stills from every scene and from mid-transition at timeline-derived times (`skills/brag-slim/SKILL.md:102`).
- After render, check the file: frame count equals duration times fps, and a frame at a known time shows what the plan puts there (`skills/brag-slim/SKILL.md:102`).
- A clean exit can still drop frames when an overlay's PNG sequence switches between RGB and RGBA; convert to one pixel format first (`skills/brag-slim/SKILL.md:102`).
- Self-review checklist: at least one beat-locked tween within ±0.15s, sequential events on consecutive beats within ±0.10s, real UI shown, claims grounded, 15-25s (`skills/brag/references/step-3-compose.md:199-213`).
- Vertical safe zone: text between about 13% and 80% of the height (y 250-1536 at 1080x1920) and out of the right 140px of the lower half; check one still with the bands drawn before the full render (`skills/brag-slim/SKILL.md:78`).
- No script in brag times cuts or checks the output: the only scripts are the cue analyser, the slim-copy sync check and the docs link check (`scripts/check-brag-slim.mjs:1-21`, `scripts/check-docs.mjs:39-57`); every timing rule is a written instruction.

## 8. Deliverables

- `brag.mp4`, `brag.jpg`, `brag-plan.md`, `composition-brief.md`, `share-copy.txt` and `composition/` (`skills/brag/references/step-4-deliver.md:148-162`); slim keeps intermediates in `work/` (`skills/brag-slim/SKILL.md:20`).
- Poster: the strongest settled frame (hook line, hero reveal or final logo), never the raw first frame or an arbitrary time; nudge a few tenths if it lands mid-transition (`skills/brag/references/step-4-deliver.md:48-59`).
- Bake it as frame 0 by replacing, not adding, a frame, so duration and audio sync stay the same; the ffmpeg overlay with `enable='eq(n,0)'` (`skills/brag/references/step-4-deliver.md:61-75`, `docs/README.md:28-40`).
- Share copy: 1-3 sentences, postable as is, specific, tone-matched, one canonical caption; variants go in an optional `share-copy-variants.md` (`skills/brag/references/step-4-deliver.md:77-93`), with templates per tone (`skills/brag/references/step-4-deliver.md:95-146`).
- Tell the user where the video and copy are, one sentence on the angle, and offer a re-roll (`skills/brag/references/step-4-deliver.md:164-170`, `skills/brag-slim/SKILL.md:108`).
- The gallery stores `brag.mp4`, `brag.jpg` and a `site.jpg` thumbnail per example, and `check-docs.mjs` fails a video without its poster or `site.jpg` (`docs/README.md:24`, `scripts/check-docs.mjs:39-57`).

## Benchmarks

Each folder under `examples/` holds `PRODUCT.md`, `index.html`, `styles.css` and a rendered `brag.mp4`; none has a brief, plan or expected-output file (repo tree at `06379432a924`).
`PRODUCT.md` states register, users, purpose, personality, anti-references and design principles, and each names a success line the video should land, for example "emotionally unavailable sedans" (`examples/taxi-for-taxis/PRODUCT.md:13`) and "apology reduction plans" (`examples/psychologists-for-chatbots/PRODUCT.md:13`).
One benchmark lesson made it into the rules: the bicycles spec rows were rushed by snapping text to every beat (`skills/brag/references/step-2-plan.md:138`, `skills/brag/references/step-3-compose.md:174`).

## 9. Gaps and conflicts with showhow

What brag does that showhow does not:

1. Voice off as a default, with no ducking, captions or narration track (`skills/brag/references/step-3-compose.md:112-118`); every showhow type is voice-led (`showhow:skills/showhow/SKILL.md:169`).
2. A scene length set by beats and reading time, not by a narration clip (`skills/brag-slim/SKILL.md:61`); showhow sets each scene from its clip (`showhow:skills/showhow/SKILL.md:169`).
3. A hold floor per word for on-screen text (`skills/brag/references/step-2-plan.md:128-133`); showhow has 0.3s per word only for captions (`showhow:skills/showhow/scripts/video_gates.py:13-14`) and 1.5s for labels (`showhow:skills/showhow/SKILL.md:145`).
4. Mid-transition stills at timeline-derived times and the stagger or dip rule against double exposure (`skills/brag-slim/SKILL.md:102`); showhow snapshots mid-transition without exact times (`showhow:skills/showhow/SKILL.md:183`).
5. A frame-count check on the mp4 (`skills/brag-slim/SKILL.md:102`); showhow checks blank runs, captions and the ending (`showhow:skills/showhow/scripts/video_gates.py:6-14`).
6. The right-140px band in the lower half of a vertical video (`skills/brag-slim/SKILL.md:78`).
7. SFX in the same key as the music (`skills/brag-slim/SKILL.md:96`).
8. A single canonical share caption of 1-3 sentences (`skills/brag/references/step-4-deliver.md:87`).

Conflicts with showhow's teaching laws and gates:

| brag rule | showhow rule | Resolution for `--reel` |
|---|---|---|
| Flash cuts with a white or black frame in `chaotic` (`skills/brag/references/tones.md:129`) | No flashing, no flash frames, WCAG 2.3.1 (`showhow:skills/showhow/SKILL.md:149`), G-blank (`showhow:skills/showhow/scripts/video_gates.py:6-7`) | showhow wins: no flash cuts; zoom and hard cuts only |
| Voice off (`skills/brag/SKILL.md:14-17`) | P-described: on-screen numbers and bold labels are spoken (`showhow:skills/showhow/scripts/plan_gates.py` docstring, P-described) | P-described is skipped for a voiceless reel; the companion lists every on-screen line as the text alternative |
| 15-25s (`skills/brag/SKILL.md:162`) | Promo target 30-60s, limit 90s (`showhow:skills/showhow/scripts/plan_gates.py:122-123`); update 30-90s, 10s minimum per change (`showhow:skills/showhow/scripts/plan_gates.py:121-122`) | A reel P-time: 15-25s target, 30s limit; 3s minimum per change |
| Short label settled about 0.8s (`skills/brag/references/step-2-plan.md:130`) | On-screen labels hold 1.5s settled (`showhow:skills/showhow/SKILL.md:145`) | showhow wins, it is a teaching law: 1.5s floor, plus 0.3s per word beyond five words |
| Each scene 3-5s (`skills/brag/references/tones.md:15`) | Promo holds each real screen 5-7s (`showhow:skills/showhow/references/promo.md:61`) | Reel: 3-5s per benefit; the 5-7s promo hold does not apply |
| Poster is the strongest settled frame (`skills/brag/references/step-4-deliver.md:50-59`) | Promo poster is frame 0, the hook fully readable there (`showhow:skills/showhow/references/promo.md:85`, `showhow:skills/showhow/references/promo.md:126`) | Reel follows brag: the plan names a poster time, `render.py --poster-at` bakes it as frame 0 |
| Vertical text between 13% and 80% of height (`skills/brag-slim/SKILL.md:78`) | Promo keeps clear of the top 14%, bottom 35% and 6% each side (`showhow:skills/showhow/references/promo.md:130`) | Keep showhow's stricter bands and add brag's right 140px of the lower half |
| Every cut on a beat (`skills/brag-slim/SKILL.md:61`) | Narrated demo scenes follow the voice, never the beat (`showhow:skills/showhow/references/audio.md:433`) | No voice, so the beat leads every cut in a reel |
| Music bed 0.3-0.4 (`skills/brag/references/audio.md:244`) | Bed ducked 20 dB under the voice (`showhow:skills/showhow/references/audio.md:25`) | No narration to duck under: the bed is the lead, and loudnorm to -16 LUFS sets the level (`showhow:skills/showhow/references/audio.md:12`) |
| Captions are optional (`PRODUCT.md:55`) | Captions match the voice (`showhow:skills/showhow/SKILL.md:146`) | No voice, so no `captions.srt`; G-captions and G-end are skipped |
| "Always oriented" has no brag equivalent | "2 of 3" on every update change (`showhow:skills/showhow/SKILL.md:144`) | Keep a small "1 of 3" tag on update reel changes; it costs nothing |

## Spec: showhow --reel

A reel is a 15-25 second voiceless cut on the music's beat grid, built from the same plan as a promo or update.
It is a flag on an existing type, not a new type, so the shape gates, sources, proof and grounding rules stay as they are.

### Applies to

- `--mode promo` and `--mode update`, with either `--source`.
- `--mode howto` and `--mode explainer` refuse `--reel` in P-parse ("reels are for promo and update"): a how-to needs its voice to teach, and an explainer is one picture per voiced sentence.
- A reel has no teaser: `## Teaser` must be `none` or absent; P-teaser does not run.

### Length

- Target 15-25 seconds, sweet spot 18-22 (`skills/brag/SKILL.md:162`, `skills/brag/references/step-2-plan.md:124`).
- Hard limit 30 seconds (showhow choice: room for an update with three changes).
- In beats: at the track's tempo, 30-50 beats; at about 120 BPM that is 15-25 seconds.
- `--duration` sets the target and must still fit the 30-second limit.

### Voice and captions

- Voice off by default; `--voice` here means the existing Kokoro voice id and does not turn narration on.
- `--reel --narrate` (showhow choice) turns narration on; then the normal voice-led rules apply, the bed ducks as usual, and the 30-second limit still holds (`skills/brag/references/step-3-compose.md:139`).
- Without narration: no `narrate.py`, no `captions.srt`, no ducking; scenes have no `Narration:` line.
- Music is on: the beat grid sets every cut, so a reel with neither voice nor music has nothing to time against; `--no-music` with `--reel` and no `--narrate` errors and names `--narrate`.

### Scene shape and timing in beats

Promo reel (P-shape unchanged: hook, promise, 2-3 benefits, optional proof, CTA, optional outro):

| Scene | Beats | At 120 BPM | brag source |
|---|---|---|---|
| `Hook` | 4-6 | 2-3s | `skills/brag/SKILL.md:179` |
| `Promise` (brag's Reveal) | 4-8 | 2-4s | `skills/brag/SKILL.md:179` |
| `Benefit 1..3` | 6-10 each | 3-5s | `skills/brag/references/tones.md:15` |
| `Proof` | 4-6 | 2-3s | showhow choice |
| `CTA` (brag's Punchline) | 4-8 | 2-4s | `skills/brag/SKILL.md:179` |
| `Outro` | 0-4 | 0-2s | showhow choice |

Update reel (counters kept as "Change N of M"):

| Scene | Beats | At 120 BPM |
|---|---|---|
| Hook, "What's new in [version]" on screen | 4-6 | 2-3s |
| Change 1..3 | 6-10 each | 3-5s |
| How to get it | 4-8 | 2-4s |

- An update reel keeps 2-3 changes, not 5; more do not fit 25 seconds.
- Every scene length is a whole number of beats, an even number by default (showhow choice: cuts then fall on the half bar).
- Style sets the count: `release` 4-6 scenes, `clean` 3-4 scenes with longer holds, `hype` up to 8 scenes with a 4-beat floor (from `skills/brag/references/tones.md:15`, `:48`, `:109`).
- Benefits and changes show the real product in use (entry, action, result), with a simulated click, swipe or typing in at least one of them (`skills/brag/references/step-2-plan.md:151-183`); at most one scene is a stat or headline card (`skills/brag/references/step-2-plan.md:164`).

### Copy limits

- Hook: at most 7 words on screen, at most 2 lines (`showhow:skills/showhow/references/promo.md:64`, matching `skills/brag/references/tones.md:17-21`).
- Every other card: at most 7 words, one idea (`showhow:skills/showhow/references/promo.md:65`, `skills/brag/references/tones.md:23`).
- Whole reel: at most 40 on-screen words (showhow choice: 20 seconds at about 0.3s per word plus entrances).
- Sentence case for `clean` and `release`; ALL CAPS allowed only in `hype` (`skills/brag/references/tones.md:107`).
- P-words runs on every reel; add `streamline`, `elevate` and `excited to share` to `BANNED_WORDS` for every run (`skills/brag/SKILL.md:170`, `PRODUCT.md:39`, `skills/brag/references/step-4-deliver.md:84`).
- Grounding is unchanged: names, numbers and claims come from the project or the sourced Proof section (`skills/brag/references/step-3-compose.md:215-237`).

### Motion and transitions

- Entrances 0.3-0.6s, then hold; never fast-in, then gone (`skills/brag/references/step-2-plan.md:133`).
- Cuts and transitions start on a beat; slides and whips 0.35-0.45s (`skills/brag/references/tones.md:229`, `showhow:skills/showhow/references/promo.md:86`); `clean` may use a 0.6-0.8s crossfade (`skills/brag/references/tones.md:60`).
- No plain crossfade between two busy layouts: stagger (old out, then new in) or dip through the background (`skills/brag-slim/SKILL.md:102`).
- No flash frames, no strobe, at most three flashes per second (`showhow:skills/showhow/SKILL.md:149`); this replaces brag's chaotic flash cut.
- Zoom cut 1.2 to 1.0 allowed in `hype` (`skills/brag/references/tones.md:129`).
- Push-ins instead of rings, one tilted device hero at most, as in promo (`showhow:skills/showhow/references/promo.md:80-84`).
- Promo scenes hold their final state to the end, so stills and the poster show settled frames (`showhow:skills/showhow/references/promo.md:145`).

### Music and beat lock

- Pick the track at plan time and write its tempo in the plan (`skills/brag-slim/SKILL.md:61`).
- Choose `offset` (the second of the track that plays at frame 0) so a beat lands on frame 0; for vol-1 that means an offset of at least 3.02s (`skills/brag/assets/music/cues/happy-beats-business-moves-vol-1-by-ende-dot-app.music-cues.md:10`); `suno_music.py` already writes `start_offset` to `work/music/music.json` (`showhow:skills/showhow/scripts/suno_music.py:15`), so reuse it.
- Every scene cut lands within ±0.10s of a beat; 1-3 major reveals (hook landing, the strongest benefit result, the CTA or logo) lock to strong cues within ±0.15s (`skills/brag/references/audio.md:293-295`).
- Readable text never enters on consecutive beats under 0.6s apart; use every other beat (`skills/brag/references/step-3-compose.md:174`).
- SFX fire on the beat with the motion they score, 0.0-0.1s before an entrance (`skills/brag/references/audio.md:204-208`); 3-5 per reel in `release`, 2-3 in `clean`, more in `hype` (`skills/brag/references/audio.md:173-176`).
- SFX sit under the music and prefer unpitched or same-key sounds (`skills/brag-slim/SKILL.md:96`).
- The music ends on a strong cue under the CTA or logo and fades over the last 1.0s, never cut off (showhow choice for the fade length; "never cut off abruptly" is `showhow:skills/showhow/SKILL.md:170`).
- Loudness stays -16 LUFS, -1 dBTP through `render.py` (`showhow:skills/showhow/references/audio.md:12`).

### Plan file

`showhow-plan.md` keeps the promo or update template (`showhow:skills/showhow/references/step-2-plan.md:30-135`) with these changes:

- `## Reel` section, required when `--reel` is set, as `- key: value` lines:
  - `narrate: no` (or `yes` with `--narrate`)
  - `track: <file>`
  - `tempo: <BPM from the cue preset or analysis>`
  - `offset: <seconds into the track at frame 0>`
  - `strong-cues: <1-3 video times, seconds>`
  - `poster: <seconds, a settled frame>`
- Each scene gets a `Beats: N` field (add `Beats` to `FIELDS`); the heading keeps `- Ns` with two decimals, for example `### Scene 1 - Hook - 2.00s`.
- Each scene's `On screen:` line holds all text a viewer must read in that scene.
- No `Narration:`, `Spoken:` or `Caption:` lines when `narrate: no`.
- `## Teaser` is `none`.
- `## On-screen script`: every `On screen:` line in order; it becomes the text alternative in `showhow.md`.

### Existing plan gates

| Gate | In a reel |
|---|---|
| P-parse | Runs; also refuses `--reel` on howto and explainer, a `## Reel` section missing a key, and a `Beats:` field outside a reel |
| P-need | Runs unchanged |
| P-shape | Runs unchanged for promo; update counters as now |
| P-hook | Runs; the hook's `On screen:` text exists from 0s; the product (promo) or version (update) is named by 5s, unchanged (`PROMO_NAME_BY`) |
| P-time | Replaced by the reel limits: total 15-25s target (warning outside), 30s hard limit; update changes at least 3s instead of 10s |
| P-steps | Runs for update: 2-3 changes in a reel, not 2-5 |
| P-proof, P-partner | Run unchanged |
| P-words | Runs on every reel, with the three added words |
| P-described | Skipped when `narrate: no`; runs as now with `narrate: yes` |
| P-teaser | Skipped; a teaser section other than `none` fails P-parse |
| P-audio | Runs; with `narrate: no` the tts keys are ignored and no ElevenLabs sent-to line is required unless music or sfx use it |
| P-render | Runs on chapters as now |

### New gates

All three go in `plan_gates.py` and read only the plan, so they run before anything is built.

- **P-beat.** Let `b = 60 / tempo`.
  For each scene, `abs(secs - Beats * b) <= 0.034` (one frame at 30fps).
  For each cut at video time `t` (the running sum of `secs`), `abs(t - round(t / b) * b) <= 0.10`.
  Each `strong-cues` time is within 0.15s of a beat on the same grid.
  The failure names the scene and the nearest legal length in seconds.
- **P-hold.** For each scene with `On screen:` text of `w` words: `secs >= 0.6 + max(1.5, 0.3 * w)`.
  0.6 is the slowest entrance (`skills/brag/references/step-2-plan.md:133`), 1.5 is showhow's label floor (`showhow:skills/showhow/SKILL.md:145`), 0.3 per word is brag's sentence rate (`skills/brag/references/step-2-plan.md:131`).
  Also each card at most 7 words, the hook at most 7, the whole reel at most 40.
- **P-poster.** `poster` lies inside a scene, at least 0.6s after that scene starts and at least 0.3s before it ends (0.3 is `CLEAR` in `showhow:skills/showhow/scripts/render.py:306`).

One video gate, in `video_gates.py`:

- **G-frames.** The mp4's frame count equals `round(duration * 30)` within 1 frame (`skills/brag-slim/SKILL.md:102`).
  G-blank runs as now; G-captions and G-end report SKIPPED with no `--srt`, which is correct for a voiceless reel.

### Checks before and after render

- `npx hyperframes check` with zero errors, contrast audited, as now.
- Stills from every scene at its settled point and at every transition's exit end and entry start, times taken from the timeline (`skills/brag-slim/SKILL.md:102`).
- Vertical and feed: one still with the safe bands drawn (top 14%, bottom 35%, 6% each side, plus the right 140px of the lower half) before the full render (`skills/brag-slim/SKILL.md:78`, `showhow:skills/showhow/references/promo.md:130`).
- After render: G-frames, G-blank, and `frame_sheet.py` at each strong-cue time to see the locked reveals landed.
- The promo approval stops stay: the on-screen script with the render count (Stop 1), then the preview stills (Stop 2) (`showhow:skills/showhow/references/promo.md:147-155`).

### Poster

- The poster is the strongest settled frame named by `poster:` in `## Reel`, never the raw first frame (`skills/brag/references/step-4-deliver.md:50-59`).
- `render.py --poster-at <poster>` takes it and bakes it as frame 0, replacing the frame (`showhow:skills/showhow/scripts/render.py:351-370`); this needs no new code.

### Deliverables

- `<video-name>-reel.mp4` per format (default `vertical`, then `feed` and `landscape` on request; showhow choice, since reels live in vertical feeds) and `<video-name>-reel.jpg`.
- `share-copy.md` leads with one 1-3 sentence caption, specific, no "excited to share" (`skills/brag/references/step-4-deliver.md:77-93`).
- `showhow.md` holds the on-screen script as the text alternative, plus the product and CTA links.
- `credits.txt` as now; the CC BY music credit sits on the CTA or outro scene, which must then pass P-hold with that line counted.
- `showhow-plan.md` and `composition/` as now.
- No `captions.srt` and no `chapters.txt` for a voiceless reel.

### Out of scope for the hour

- An audio-side G-beat that measures cut times in the rendered mp4 against the cue JSON; P-beat plus `frame_sheet.py` at the strong cues covers it for now.
- Key detection for SFX; the rule stays a written instruction, as in brag.
- A reel for howto or explainer.
