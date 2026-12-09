# Audio reference

All SFX are CC0 (Kenney.nl, public domain).

In an instructional video the **voice leads**.
Music and SFX support it and must never compete with it.
Action-matched SFX are on by default unless the user passes `--no-sfx` or the assets are missing.
**Music depends on the style:** off by default for `clean`, `friendly` and `quick-tip` (a bed has to sit `DUCK_DB` below the voice to keep the voice clear), on for `release`, `explainer` and `promo`.
`--music` turns the bed on for any style; `--no-music` turns it off for any style and wins over `--music`.
Clicks and typing stay in every style: they mark actions, and sound tied to an action doesn't hurt learning the way a bed does.

The render wrapper normalises every mp4 to -16 LUFS integrated and -1 dBTP true peak (`scripts/render.py`, step-4-deliver.md), so set levels relative to each other below; don't chase an absolute loudness.

Levels with narration:

| Layer | Volume | Notes |
|---|---|---|
| Narration | 1.0 | One clip per scene, own track |
| Music under voice | about 0.035 (`DUCK_DB` below the voice, measured as below) | Duck to this whenever a narration clip plays |
| Music with no voice (title, outro, `--no-voice`) | 0.25-0.35 | `release` goes to 0.35-0.4 on the hook, change-to-change bridges and outro |
| SFX (clicks, typing) | 0.35-0.55 | Soft; they confirm an action, they don't announce it |
| SFX accents in `release` (reveals, change cards, payoffs) | 0.55-0.8 | Between narration lines, or at most 0.5 under the voice |
| Final result accent | 0.5-0.65 | One per video |

`DUCK_DB` is 20 dB and has one home, `scripts/audio_common.py`; `suno_music.py` applies it to a generated bed.
It is good practice in the spirit of WCAG 1.4.7 Low or No Background Audio (Level AAA), not a requirement for video: that criterion covers prerecorded audio-only content, with background sounds at least 20 dB below the speech.
Check it with numbers, not the table: measure a voice clip and the track (`ffmpeg -i <file> -af ebur128 -f null -`, the last `I:`), then pick the bed volume `10 ^ ((voice - music - DUCK_DB) / 20)`.
Measured 2026-11-27: Kokoro `af_heart` clips sit near -22 LUFS and the bundled tracks near -14 LUFS, so a bed under the voice needs about 0.035 (0.08-0.14, the old table value, leaves only 12-16 dB).

---

## Audio-reactive visuals

Off by default for how-tos: nothing should move except what the viewer needs to look at.
`release` style uses it as a subtle audio-reactive treatment on the hook, the change cards and the outro, never on the UI while a step is being shown.
Hyperframes no longer ships an audio-data extractor, so drive it from the music's beat times: a soft swell on each strong beat, eased back before the next.

Good uses:
- Hero glow or sky warmth breathes slightly on the beat
- Product card, phone, or metric panel gains subtle presence on strong beats
- Title, quote, or logo gets a soft glow on the strongest musical moments
- Background depth, vignette, or light layer gently swells with the bed

Avoid:
- Waveform displays, equalizer bars, musical notes, or generic visualizer graphics
- Strobing, heavy pulsing, or text scaling that hurts readability
- Treating audio-reactivity as a substitute for good scene timing
- Claiming exact beat/BPM sync unless a real beat detector is available

Suggested plan notation:
```
Audio-reactive treatment: subtle; the hero glow and product card presence breathe on strong beats. No waveform/equalizer visuals.
```

Hyperframes implementation note: run `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats --json` in the composition (`hyperframes-cli` `references/beats.md`) and key each swell into the timeline at a beat time minus the scene's `data-start`.
On calm music with low `bpmConfidence`, use only the hook, card and outro swells.

---

## Asset paths

All paths below are relative to `<skill-dir>`, this skill's own directory (see "Skill directory" in `SKILL.md`).
It differs by install method, so resolve it rather than assuming `~/.claude/skills/showhow/`.

SFX live under `<skill-dir>/assets/sfx/{casino,impact,interface,ui}/`, and the individual keypress set under `<skill-dir>/assets/sfx/keyboard/`.

Music lives at `<skill-dir>/assets/music/`.

Bundled music cue presets live beside the music:

```text
<skill-dir>/assets/music/cues/<track-stem>.music-cues.md
<skill-dir>/assets/music/cues/<track-stem>.music-cues.json
```

SFX analysis lives beside the SFX library:

```text
<skill-dir>/assets/sfx/sfx-analysis.md
<skill-dir>/assets/sfx/sfx-analysis.json
```

**Critical: copy audio files into the composition project before rendering.** Hyperframes validates and serves assets from the composition directory.
Always copy the files you need into `<output-dir>/composition/assets/` first:

```bash
# Create local asset dirs
mkdir -p <output-dir>/composition/assets/sfx/interface <output-dir>/composition/assets/sfx/impact <output-dir>/composition/assets/sfx/casino <output-dir>/composition/assets/sfx/ui
mkdir -p <output-dir>/composition/assets/music

# Copy only the files you plan to use (not the entire library)
cp <skill-dir>/assets/sfx/interface/drop_001.ogg <output-dir>/composition/assets/sfx/interface/
cp <skill-dir>/assets/sfx/impact/impactSoft_medium_000.ogg <output-dir>/composition/assets/sfx/impact/
cp <skill-dir>/assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3 <output-dir>/composition/assets/music/
```

Then in the composition HTML, paths are **relative to the `composition/` directory**:
```
assets/sfx/interface/drop_001.ogg
assets/sfx/impact/impactSoft_medium_000.ogg
assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3
```

Never use absolute paths (starting with `/Users/...`) - they will silently fail in the renderer.

---

## SFX library - approved files

The family SFX (casino, impact, interface, ui) live directly under `sfx/`; the individual keypress set lives in `sfx/keyboard/`.

Read `sfx-analysis.md` before choosing files - it lists safer picks by use case and flags files with high-frequency risk.
Prefer low/medium HF risk for polished and repeated moments; reserve high-risk files for tiny isolated accents or chaotic tones.

### When nothing here fits

For a sound the library lacks (a camera shutter, a door, a train horn in a `--source general` video), fetch one with media-use: CC0 or CC BY from Openverse, else its bundled offline set.

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py media-use resolve --type sfx --intent "<concrete sound, e.g. camera shutter>" --project <output-dir>/composition --json
```

Copy the printed `path` into `assets/sfx/fetched/` and reference it from there.
Name the sound concretely (`glass shatter`, not `dramatic sound`), and listen before using it: these files have no HF-risk rating, so keep them to single accents at volume 0.35 or lower, never repeated UI sounds.
Write its `provenance.source_url` and `provenance.license` into `work/sources.md`; when the license is `by`, add `provenance.credit` to `credits.txt` as well.
If resolve finds nothing, skip the sound; never block the video on it.

### `keyboard/` - Individual keypress sounds

32 CC0 single keypress WAV files (`keypress-001.wav` through `keypress-032.wav`).
Each is a distinct key sound at a slightly different velocity and character.
Use these for per-character typing animations - randomize across the set so repeated characters don't sound robotic.

**Source:** [Keyboard Soundpack #1](https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes) by unicae_games - CC0

### `interface/` - UI sounds

| Files | Character | Use for |
|---|---|---|
| `click_001–005.ogg` | Sharp, precise | Button tap, CTA, any tap action |
| `glitch_002.ogg`, `glitch_004.ogg` | Digital distortion | Tech/AI moment, chaotic accent |
| `error_005–006.ogg` | Negative buzz | Comedic fail, wrong answer |
| `switch_001–002.ogg`, `switch_004–007.ogg` | Toggle switch | Feature switching on, binary state |
| `drop_001–003.ogg` | Soft drop | Element landing, gentle placement |
| `bong_001.ogg` | Deep bell | Success, logo payoff, a hero moment |
| `select_008.ogg` | Selection click | Navigation, item focus |

### `impact/` - Impact sounds

More physical and cinematic.
Excellent for big moments and transitions.

| Files | Character | Use for |
|---|---|---|
| `impactSoft_medium_000–004.ogg` | Medium soft thud | Major reveal, hard transition - safest family |
| `impactSoft_heavy_000–004.ogg` | Heavy soft thud | Comedic bonk, weight, silly moment |
| `impactBell_heavy_000.ogg`, `_003.ogg`, `_004.ogg` | Deep resonant bell | Cinematic reveal, logo slam, dramatic moment, success |
| `impactPunch_heavy_000–004.ogg` | Heavy punch | Aggressive beat, chaotic tone |
| `impactPunch_medium_000–004.ogg` | Medium punch | Impact emphasis |
| `impactWood_light_000–004.ogg` | Light wood knock | Warm, organic tap |
| `impactWood_medium_000–004.ogg` | Wood knock | Warmer accent |
| `impactWood_heavy_000–004.ogg` | Heavy wood hit | Cinematic weight |
| `impactPlank_medium_000–004.ogg` | Plank slap | Comic physical moment |
| `impactPlate_heavy_000–004.ogg` | Metal plate slam | Big hit, aggressive |
| `impactPlate_light_000–004.ogg` | Light metal plate | Notification, crisp accent |
| `impactPlate_medium_000–004.ogg` | Medium plate | Mid-weight accent |
| `impactTin_medium_000–004.ogg` | Tin can hit | Quirky, lo-fi moment |
| `impactGeneric_light_000–004.ogg` | Generic light hit | Versatile small accent |
| `impactMetal_medium_000–004.ogg` | Metal tap | Medium accent |
| `impactMetal_heavy_000.ogg`, `_002.ogg`, `_004.ogg` | Heavy metal clang | Aggressive hit |
| `impactMetal_light_002–003.ogg` | Light metal ping | Small notification |
| `impactGlass_light_001–003.ogg` | Light glass clink | Sparkle, delicate achievement |
| `impactGlass_medium_000.ogg`, `_002.ogg`, `_004.ogg` | Glass tap | Mid-weight accent |
| `impactGlass_heavy_002.ogg` | Glass shatter | Chaotic hit |
| `impactMining_001.ogg` | Mining strike | Industrial, heavy |
| `footstep_carpet_000.ogg`, `_003.ogg`, `_004.ogg`, `footstep_concrete_000–004.ogg`, `footstep_grass_000–004.ogg`, `footstep_snow_000–004.ogg`, `footstep_wood_000–004.ogg` | Footsteps on that surface | Walking to a device, a room or a station in physical how-tos and topic videos; match the surface on screen |

### `casino/` - Card and chip sounds

Specific but great for swipe/deal/stack moments.

| Files | Character | Use for |
|---|---|---|
| `card-slide-1–8.ogg` | Card sliding | Swipe action, content sliding in |
| `card-place-1–4.ogg` | Card placement | Item landing, card appearing |
| `card-fan-1–2.ogg` | Cards fanning | Multiple items appearing in sequence |
| `card-shove-1–4.ogg` | Card shoved | Forceful card motion |
| `card-shuffle.ogg` | Shuffle | Transition with motion |
| `chip-lay-1–3.ogg` | Chip placed | Metric placed/confirmed |
| `chips-stack-1–6.ogg` | Chips stacking | Counter incrementing, stacking animation |
| `chips-collide-1–4.ogg` | Chips clinking | Celebratory, success with weight |
| `chips-handle-1–4.ogg`, `chips-handle-6.ogg` | Chips handled | Casual chip movement |
| `dice-shake-1–3.ogg` | Dice shaking | Build-up, anticipation |
| `dice-grab-1–2.ogg` | Dice grabbed | Pick up, quick action |
| `dice-throw-1–3.ogg` | Dice thrown | Chaotic/random moment |
| `die-throw-1–4.ogg` | Single die thrown | Lighter random accent |
| `cards-pack-open-1–2.ogg` | Pack opening | Reveal, product launch moment |

### `ui/` - Clicks and switches

| Files | Character | Use for |
|---|---|---|
| `click1–5.ogg` | Various click tones | Button tap, cleaner than interface clicks |
| `mouseclick1.ogg` | Mouse click | Simulated cursor interaction |
| `rollover1–2.ogg`, `rollover4–5.ogg` | Hover/rollover | Subtle hover feedback, very soft accent |
| `switch1–38.ogg` | Switch variants | Toggle, mode change - pick by character |

---

## Style → SFX approach

| Style | Approach |
|---|---|
| `clean` | `ui/mouseclick1` or `ui/click*` on each simulated click, sparse `keyboard/` ticks on typing, one `interface/drop_001` on the final result. Nothing else. |
| `friendly` | As `clean`, plus `interface/drop_*` when a new panel or dialog opens. |
| `release` | High energy around the demos: a soft reveal hit on the hook (`impactSoft_medium_*`), card sounds (`casino/card-slide-*`, `card-place-*`, `card-fan-*`) as change cards arrive, `interface/drop_*` or `chips-stack-*` for "New"/"Fixed" tags and counters, a light payoff (`chips-collide-*` or `interface/drop_*`) on the outro. Inside a change's UI demo, back to `clean`: clicks and typing. |
| `quick-tip` | Clicks and typing only. |

The whole library is available in every style; the table is the default posture, not a ban list.
Use louder or odder sounds (`impactPunch_*`, `glitch_*`, `dice-*`, `error_*`) when a moment calls for it: `glitch_*` for an AI or tech moment in an update, `error_*` softly when a step shows a validation error or a fixed bug's old behavior, `dice-*` for a playful shuffle between changes.
Two rules hold everywhere: never mask a narrated word, and keep one coherent sonic palette per video.

---

## Moment → sound heuristics

Use these as examples for Hyperframes, not a fixed recipe.
Sound should reinforce the edit, not call attention to itself.

| Moment type | Good sound families | Notes |
|---|---|---|
| Sequential cards/items opening | `casino/card-slide-*`, `casino/card-place-*`, `casino/card-fan-*`, `interface/drop_*` | Match the gesture. A card stack uses card sounds; a soft product grid can use drop sounds. For dense sequences, accent the first, last, or rhythmically important items only. |
| Big reveal / payoff | `impact/impactBell_heavy_000`, `_003`, or `_004`, `impact/impactSoft_medium_*`, `interface/bong_001`, `interface/drop_*` | One short announcement-style cue when the reveal lands. Keep it brief. |
| Text popping / typed copy | `keyboard/keypress-*.wav` (randomized), `interface/drop_*` | For per-character typing animations, pick a random file from `keyboard/` for each character. For soft label pop-ins, use `drop_001` or `drop_002`. Thin out or skip when copy is dense. |
| Simulated user action | `interface/click_*`, `interface/select_008`, `interface/switch_*`, `ui/mouseclick1`, `ui/switch*` | Use interaction sounds when the video shows a cursor, tap, button, toggle, swipe, or selection. Match the visible action. |
| Success / completion | `impact/impactBell_heavy_000`, `_003`, or `_004`, `casino/chips-collide-*`, `interface/drop_*` | Positive accent for approvals, matches, metrics, completed flows, or final CTAs. |
| Chaotic or comedic beat | `interface/glitch_002`, `interface/glitch_004`, `interface/error_005–006`, `impact/impactPunch_heavy_*`, `casino/dice-throw-*` | Update videos, sparingly: a fixed bug's "before", an AI moment, a playful bridge. Never loud under narration. |

When in doubt, pick fewer cues with better timing.
Prefer a coherent sonic palette for the whole video over a grab bag of cute sounds.

---

## Timing rules

These rules apply when Hyperframes is implementing the composition and the motion timings are known:

- Align SFX to the **start** of the animation, not the end
- Entry pop: 0.0–0.1s before the element's first visible frame
- Transition: at the transition start time
- Success ding: at the moment the final result is fully visible
- Click: at the frame the cursor presses, not when it arrives
- Typing: tick on every 1-2 characters, never louder than the voice
- For staggered elements: usually accent the first, final, or strongest beat; only score every item when that rhythm is intentional and still feels clean

Composition notation:
```
Scene 3 - Step 2: Add a file - 9.4s
  Narration scene-03.wav at 0.3s     ->  music ducks to 0.035 at 0.1s
  Ring on "Add knowledge" at 1.2s    ->  (no SFX, the voice names it)
  Cursor presses at 2.6s             ->  SFX: ui/mouseclick1 at 2.6s
  File dialog slides in at 2.8s      ->  SFX: interface/drop_001 at 2.8s, volume 0.4
  Filename types in 3.4-4.2s         ->  SFX: keyboard/keypress-* on every 2nd character, volume 0.35
```

---

## Music

### Available tracks

All tracks are "Happy Beats / Business Moves" by ende.app.
Upbeat, clean, corporate-adjacent.
Keep them quiet under narration.

| Filename | Duration | Character | Best for |
|---|---|---|---|
| `happy-beats-business-moves-vol-1-by-ende-dot-app.mp3` | 2:44 | Full upbeat track, most energetic | `release` (long updates) |
| `happy-beats-business-moves-vol-9-by-ende-dot-app.mp3` | 1:54 | Mid-energy, slightly more laid-back | `friendly`, `release` |
| `happy-beats-business-moves-vol-10-by-ende-dot-app.mp3` | 1:00 | Compact loop, punchy | `quick-tip` |
| `happy-beats-business-moves-vol-11-by-ende-dot-app.mp3` | 1:28 | Warm and business-y | `friendly` |
| `happy-beats-business-moves-vol-12-by-ende-dot-app.mp3` | 1:58 | Steady and clean | `clean`, long how-tos |

The bundled tracks are by Sascha Ende ([ende.app](https://ende.app/en)), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
When a video uses one, add a line to `credits.txt`: `Music: "Happy Beats / Business Moves Vol. <n>" by Sascha Ende (ende.app), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/`.
Also credit it in the video itself, so the credit travels with the file: the short line `Music: Sascha Ende (ende.app), CC BY 4.0` on the outro (step-3-compose.md, Credit line).

The bundled tracks are all upbeat business music; when none fits the video's mood, pick an Incompetech track (below).
If Incompetech is unreachable or has nothing that fits, use the closest bundled track and say so.
The default order is the bundled track, then Incompetech (CC BY); no generated music unless the user opts in with `--music suno` or `--music elevenlabs` (below), because the common open generators ship non-commercial weights.

### Incompetech (Kevin MacLeod)

About 1,400 recorded tracks by Kevin MacLeod, free under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), each tagged with feels such as Bright, Uplifting, Bouncy, Calming, Relaxed, Humorous, Mysterious, Epic, Somber, Driving and Intense.
From `<output-dir>/composition`, list tracks with one feel that run at least the video's length in seconds:

```bash
curl -s --compressed https://incompetech.com/music/royalty-free/pieces.json -o ../work/incompetech.json
node -e 'const p=require("../work/incompetech.json"),[feel,min]=process.argv.slice(1);for(const x of p){const [h,m,s]=x.length.split(":").map(Number);if((x.feel||"").includes(feel)&&h*3600+m*60+s>=+min)console.log(x.filename,x.length,x.bpm,"|",x.feel,"|",x.instruments)}' Uplifting 60 | head -20
```

Prefer instrumental beds without lead vocals or a busy melody under narration, then download the pick (filenames have spaces, so encode them) and listen before using it:

```bash
f="Angel Share.mp3"; curl -s -f -o "assets/music/$f" "https://incompetech.com/music/royalty-free/mp3-royaltyfree/${f// /%20}"
```

Add to `credits.txt`: `Music: "<title>" by Kevin MacLeod (incompetech.com), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/`, and put `Music: Kevin MacLeod (incompetech.com), CC BY 4.0` on the outro credit line.
Then run the beat analysis on it like a custom track.

If the video is longer than the track, loop it with a crossfade at a phrase boundary or fade it out under the last narration; never let it cut off abruptly.

A generated bed (Suno or ElevenLabs) is asked for at the video's length plus `BED_EXTRA` (2s, `scripts/audio_common.py`), so the trim has room for its fade-out.

### Suno (`--music suno`, opt-in)

showhow never calls Suno: no MCP server, no wrapper, no download on the user's behalf.
The user needs a Suno plan that allows commercial use (Pro or above) and makes the track on suno.com; see `docs/research/suno-elevenlabs.md` for terms and risks.
The run stops after the narration while the plan's `- track:` is empty (P-audio reports "waiting for the Suno track"):

```bash
uv run --project <skill-dir>/scripts python <skill-dir>/scripts/suno_music.py <output-dir> [--suno-plan Pro] [--start <s>]
```

1. With no file in `<output-dir>/work/music/` it prints one copy-ready block: title, style (the plan's direction, instrumental, a steady BPM for the style), instrumental on, exclude styles, Variety off and a length of the video plus `BED_EXTRA`.
   Show it as printed and wait for the user to say "done" after dropping the file.
   Keep artist, client and product names out of the style, because Suno trains on submissions.
2. A track shorter than the video, even from 0s, gets one request for a longer take (a longer length, or Extend).
   Never loop it.
3. Otherwise the script strips any cover-art stream and picks where the bed starts.
   A Suno intro can be beatless, so it starts at the first strong beat when the rest still holds the video plus the tail.
   When the beat grid starts too late for that, it starts at the latest point that still fits and keeps part of the intro (a 72s track with its grid at 19.88s, for a 56.4s video, starts near 14.6s).
   `--start <s>` overrides the choice; the output names the start and why.
   It then trims to the video length plus a short tail with a fade-out and writes `composition/assets/music/suno-bed.mp3`.
   It writes `- track: work/music/<file>` into the plan's `## Audio`, so P-audio passes; a `- track:` path outside `work/music/` is refused.
   It runs the cue analysis (`analyze_music_cues.py`, or `uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats` when that cannot run) and writes `work/music/music.json` with `start_offset`, `tempo` and `duck_volume`.
   `duck_volume` is the rule above applied to the measured voice clips in `composition/assets/voice/`, so run it after the narration exists, or pass `--voice <clip.wav>`; use it as the bed's `data-volume` under narration.
4. It appends one Suno line to `work/sources.md` (track, plan, date) and writes no music line to `credits.txt` or the outro credit line: the Terms need no credit.
   Say in the delivery notes that Suno gives no copyright guarantee.

### ElevenLabs Music and sound effects (`music: elevenlabs`, `sfx: elevenlabs`, opt-in)

Both go through `elevenlabs_audio.py`, which uses the same client as narration (`scripts/elevenlabs_client.py`), so one `ELEVENLABS_API_KEY` or one connector covers voice, music and effects.
Terms, plan checks and the credit each plan needs: `docs/research/suno-elevenlabs.md`.

**Cost estimate.** Show it at Stop 1 for every paid part the plan uses (a howto or update with no script stop shows it before the first paid call), and wait for a yes before any paid call (API prices from `docs/research/suno-elevenlabs.md`, checked 2026-11-30):

| Part | Price | Estimate |
|---|---|---|
| Narration (`tts: elevenlabs`) | $0.08 per 1,000 characters (Multilingual v2, v3, v4); $0.04 for Flash and Turbo | characters of `narrate.py <plan> --script` (about 900 for a 60s narration), per language |
| Music (`music: elevenlabs`) | $0.15 per minute | the video's length plus `BED_EXTRA` |
| Effects (`sfx: elevenlabs`) | $0.12 per minute | the seconds of each `elevenlabs_audio.py --prompts` clip |

Self-serve plans spend credits at their own rate instead; say which applies.
A re-run spends nothing for what was already made: the narration take and the bed are reused while their text, voice, model, prompt and length are unchanged, and an effect already in `--sfx-out` is kept.

```bash
uv run --project <skill-dir>/scripts --group elevenlabs python <skill-dir>/scripts/elevenlabs_audio.py <plan> \
    --work <output-dir>/work --sfx-out <output-dir>/composition/assets/sfx/fetched --music --sfx [--elevenlabs-plan Creator]
```

1. Music: one instrumental bed (`force_instrumental`) of the video's length plus `BED_EXTRA`, composed with the plan's explicit `- music-model:` id (`music_v2_5`; never rely on a default, `music_v1` is removed 2027-01-31).
   The script is not sent with it.
   It lands raw as `work/music/elevenlabs-bed.mp3`; then run `suno_music.py <output-dir>`, which trims it, fades it out, finds the beat grid and the duck level exactly as for a Suno track and writes `composition/assets/music/elevenlabs-bed.mp3`.
2. Effects: one clip per distinct sound prompt in the scenes' `Audio:` lines (`click`, or `whoosh, 2s`; `none` and `music ...` parts are skipped).
   Seconds are clamped to the API's 0.5-30s, and a clip already in `--sfx-out` is not generated again, so a re-render makes no calls.
   Treat them like fetched SFX: single accent, 0.35 or lower, listen first.
3. Sources: one line per music bed or effect in `work/sources.md` (vendor, model, prompt, plan tier from `--elevenlabs-plan`, date); `narrate.py` writes the narration take's line (model, voice id, tier, date).
   Paid ElevenLabs output needs no credit line, so no `Music:` line goes in `credits.txt` or on the outro.
   The free plan needs "Music: created in collaboration with ElevenLabs" and has no downloads, so block it.
4. Connector instead of a key: run with `--prompts` to list each clip's file name, prompt and seconds, generate them with the connector, then pass `--music-file <bed>` and `--sfx-dir <folder with those file names>`.

### In a composition

After copying files (see Asset paths above), reference them with relative paths from `composition/`:

```html
<audio id="bg-music" data-start="0" data-duration="[total]" data-track-index="10" data-volume="0.35" src="assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"></audio>
```

Volumes: see the levels table at the top of this file.
Never above 0.4 for music in an instructional video.

### Ducking under the voice

Keep the music at its bed level and duck it to the measured level (about 0.035, `DUCK_DB` below the voice) for each narration clip (0.2s ramp down just before the clip, 0.4s ramp up after), using the best Hyperframes-supported way to automate volume.
If ducking isn't possible, keep the music at that level for the whole video.

If the music file doesn't exist, skip it and notify the user after rendering.

### Beat and cue sources

Beat sync needs a cue source; use the first one that works.

1. **Bundled track → precomputed preset (richest, instant, no deps).** The bundled tracks ship with cue metadata.
   Read the matching markdown summary, and pass the JSON path in `composition-brief.md`:

```text
<skill-dir>/assets/music/cues/<track-stem>.music-cues.md
<skill-dir>/assets/music/cues/<track-stem>.music-cues.json
```

2. **Any track → `analyze_music_cues.py`.** It writes the same cue JSON and Markdown as the presets, for any track:

```bash
uv run --project <skill-dir>/scripts --group music \
  python <skill-dir>/scripts/analyze_music_cues.py <track>.mp3 \
  --output-json <output-dir>/composition/assets/music/cues/<stem>.music-cues.json \
  --output-md  <output-dir>/composition/assets/music/cues/<stem>.music-cues.md
```

3. **Any track → `hyperframes beats`**, when the script can't run.
   After the music is wired into the composition:

```bash
uv run --project <skill-dir>/scripts <skill-dir>/scripts/tools.py beats <output-dir>/composition
```

It writes a beat grid with a normalized `strength` (0-1) per beat and no `strongCues` array: take the highest-`strength` beats as strong cues (output path: hyperframes-cli `beats` guidance).

The preset and `analyze_music_cues.py` share the rich schema:

- `duration`, `tempo`
- `beats`: beat-grid points with `time` and normalized `intensity`
- `strongCues`: highest-value landing moments with `time`, `intensity`, and `kind` (`strong_beat` / `onset_peak`)
- `scoring`: feature and normalization metadata

Planning rules (apply to whichever source you have):

- Use cue metadata to bias timing, not control it.
- Major reveals may move toward strong cues within about `±0.15s` (the strong-cue tolerance).
- Smaller entrances may align to nearby beat points within about `±0.10s`.
- `release` style uses cues: lock the hook, each change-card reveal and the outro to strong cues (within the strong-cue tolerance), and snap sequential tags/counters to the beat grid (±0.10s).
  How-tos use cues only for the title and outro, if at all.
- Narrated demo scenes follow the voice, never the beat.
- Promo, `release` and `hype`: lock 1-3 strong cues to beats within the strong-cue tolerance.
  When beats are under 0.6s apart, land text reveals on every other beat.
  A promo's teaser reuses the master's beat grid; it never re-analyses its own cut.
- Ignore cues when they harm copy readability, scene pacing, or the product story.

Cue/beat metadata sets the timing; the audio-reactive swells above are what make subtle visual properties breathe with the music.

If no source is available (no preset, no Python deps, and `hyperframes beats` not run), write:

```text
Music cue guidance: unavailable; continue without beat/cue sync.
```

### Adding SFX elements

Put narration on low tracks (e.g. 1-9, alternating per scene), the music bed at 10, and give each overlapping SFX its own ascending track-index from 11 up.
Never share a track-index between overlapping audio.

```html
<audio id="sfx-1" data-start="0.2" data-duration="1" data-track-index="11" data-volume="0.80" src="assets/sfx/interface/drop_001.ogg"></audio>
```

Set each SFX clip's `data-duration` to the file's real length (`ffprobe -v error -show_entries format=duration -of csv=p=0 <file>`); a longer slot makes `check` warn.

Wire each `<audio>` clip per the current hyperframes Data Attributes + Video/Audio contract (`data-track-index`, `data-volume`, `data-start`, `data-duration`).
`/showhow` owns only the volume policy above and the track-allocation convention; Hyperframes owns the clip schema.
