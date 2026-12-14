# showhow

<p align="center"><img src="docs/assets/hero.svg" width="100%" alt="showhow: turn any topic, or your code, into a finished video. showhow's bear and owl stand on either side of the wordmark." /></p>

**Turn any topic, or your code, into a finished video.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent skill](https://img.shields.io/badge/agent-skill-black.svg)](https://skills.sh)
[![Built with Hyperframes](https://img.shields.io/badge/built%20with-Hyperframes-ff5a36.svg)](https://github.com/heygen-com/hyperframes)

`/showhow` is an agent skill for Claude Code, Codex, OpenCode and any agent that loads `SKILL.md` skills.
It reads your code, docs and git history, writes the script, rebuilds the real screens, and renders an MP4 with voice-over, captions, music and sound effects.
No screen recording, no live URL, no video editor.

<p align="center"><a href="docs/assets/showhow-reel.mp4"><img src="docs/assets/showhow-reel.gif" width="100%" alt="The showhow reel: Still screen-recording every tutorial? showhow: turn any topic, or your code, into a finished video. 4 kinds of video. Any topic, or your code. Any voice, any language. Every cut on the beat. Every screen size. It checks its own work. Bring your own cast, with showhow's bear and owl. npx skills add Beer-de-Vreeze/showhow." /></a></p>

*The showhow reel, made with showhow (25 seconds). Click it for the version with music, or watch the [narrated promo](docs/assets/showhow-promo.mp4) (74 seconds).*

```text
/showhow how to export a report
/showhow what's new in 2.4.0
/showhow --mode explainer how a gear train trades speed for force
/showhow --mode promo --style hype --tts elevenlabs --music suno
```

## Contents

- [What it makes](#what-it-makes)
- [What you get](#what-you-get)
- [Install](#install)
- [Usage](#usage)
- [Video types](#video-types)
- [Voice, music and languages](#voice-music-and-languages)
- [Look and feel](#look-and-feel)
- [Quality checks](#quality-checks)
- [Options](#options)
- [How it works](#how-it-works)
- [Privacy and cost](#privacy-and-cost)
- [Credits](#credits)
- [License](#license)

## What it makes

<img src="docs/assets/types.svg" width="100%" alt="Four kinds of video: how-to, update, explainer and promo." />

Every video has a **type** (`--mode`) and a **source** (`--source`), picked separately and inferred from your request.

| Type | Use it for | Afterwards the viewer can | Length |
|---|---|---|---|
| `howto` | One task in your product | Do the task without the video | 45-120s, 180s max |
| `update` | A release, tag, PR or commit range | Say what changed, where it is and why it matters | 30-90s, 2-5 changes |
| `explainer` | An idea, mechanism, place or bit of history, from a topic or your own script | Explain how it works | 60-120s, 180s max |
| `promo` | A commercial video for ads, sites and sales meetings | See the problem, the product, what it does and the next step | 30-60s, 90s max |

| Source | Use it for | Screens come from |
|---|---|---|
| `codebase` | Your product, with its code in the current project | Its own components, styles and copy, with fictional data |
| `general` | A third-party app, a process, a physical task, a partner product or a topic | Official docs and screenshots of the real pages, rebuilt with fictional data and marked "Shown as of" the month captured |

Steps outside your product, like creating an API token in a vendor portal before connecting it, work with either source.

## What you get

Every run writes a folder to `~/Downloads/showhow-<video-name>/`:

| File | What it is |
|---|---|
| `<video-name>.mp4` | The video; with several formats, one `<video-name>-<format>.mp4` each |
| `<video-name>-teaser.mp4` | A short teaser cut (promo by default, update with `--teaser`) |
| `<video-name>.jpg` | Poster, also baked into frame 0 so Teams, Slack and SharePoint show it |
| `captions.srt` | Captions that match the narration word for word |
| `chapters.txt` | Chapter timestamps for YouTube, Vimeo or an LMS |
| `showhow.md` | A written companion: the steps, the changes or the script as an article with sources |
| `transcript.md` | A descriptive transcript: per scene, what is heard and what is seen |
| `share-copy.md` | A post to share the video, plus a title and description for the upload page |
| `credits.txt` | Attribution for any CC BY music, photo or sound used |
| `showhow-plan.md` | The script and storyboard the video was built from |
| `composition/` | The Hyperframes project, so you can edit and re-render |

## Install

### 1. Add the skill

With the [skills CLI](https://skills.sh), for any supported agent:

```bash
npx skills add Beer-de-Vreeze/showhow
```

Or as a Claude Code plugin:

```text
/plugin marketplace add Beer-de-Vreeze/showhow
/plugin install showhow@showhow
```

Or as a Codex / ChatGPT plugin:

```text
codex plugin marketplace add Beer-de-Vreeze/showhow
```

Then install showhow from the showhow marketplace in the Plugins Directory.

### 2. Add Hyperframes

showhow builds its videos with the [Hyperframes](https://github.com/heygen-com/hyperframes) skills:

```bash
npx skills add heygen-com/hyperframes
```

### 3. Install the tools

On Windows, let the skill do it:

```text
/showhow install
```

It installs Node.js LTS, ffmpeg, Python 3.12, uv, whisper-cpp (checked against a SHA256), a Python venv for Kokoro voices, the helper scripts' Python packages and the Hyperframes browser, all at pinned versions.
Docker Desktop is optional: `install.ps1 -Docker` adds it for reproducible `render --docker` renders (it asks for admin).
It also tries to install [earshot](https://github.com/Leonxlnx/earshot) to listen to the finished video; showhow works without it.
Restart your agent app afterwards so it picks up the new `PATH` and `HYPERFRAMES_PYTHON`.

On macOS and Linux, install these yourself:

| Tool | Used for |
|---|---|
| Node.js 22.19+ | The Hyperframes CLI |
| ffmpeg | Rendering and audio |
| Python 3.12 + [uv](https://docs.astral.sh/uv/) | Helper scripts |
| A venv with `kokoro-onnx==0.6.1 soundfile==0.14.0 numpy==2.5.3`, exported as `HYPERFRAMES_PYTHON` | Kokoro voice-over |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (`whisper-cli` on `PATH`) | Caption timing |
| Optional: [earshot](https://github.com/Leonxlnx/earshot) v0.2.0 | Listening to the finished video |

Then run `uv run --project skills/showhow/scripts skills/showhow/scripts/tools.py browser ensure` (the pinned Hyperframes CLI) and `uv sync --project skills/showhow/scripts --all-groups`.

### 4. Optional: paid audio

For ElevenLabs voices, music or effects, set `ELEVENLABS_API_KEY` (a paid plan; the free plan has no commercial downloads) or use your agent's ElevenLabs connector.
For Suno music you need a Suno plan that allows commercial use (Pro or above); showhow never calls Suno itself.

## Usage

Open your project in your agent and describe the video:

```text
/showhow how to add knowledge to a project
/showhow --mode update 2.4.0 --teaser
/showhow how to restore a prompt version --format vertical --music
/showhow --mode howto --source general how to share a calendar in Outlook
/showhow --mode explainer --source general how a train gets its power
/showhow --mode promo --format all --lang en,nl --tts elevenlabs
```

Commands that make no video:

| Command | What it does |
|---|---|
| `/showhow options` | Lists every type, source, style, visual type, theme, brand kit, voice and format on your machine |
| `/showhow install` | Installs the tools (Windows) |
| `/showhow brand <name> <repo or URL>` | Saves a brand kit from a codebase or website |
| `/showhow cast <name> <character sheet>` | Draws a 2D cast kit from your character sheet |
| `/showhow learn <output-dir>` | Records the lessons from a past video as house style |

## Video types

### How-to

One task, one action per step.
showhow traces the task through your code: the entry point, every control you touch with its exact on-screen label, what happens after each action, and where the result lives.
Every step points before it acts: the target gets a ring or zoom while the voice names it, then the cursor clicks, then the result holds until the narration ends.
A step counter stays in one place, the most likely mistake gets one line with the way out, and the video ends on "Now try it" with a concrete example.
More than about 8 actions is two tasks, so showhow proposes a split.
`--style quick-tip` makes a 20-40 second cut for one small trick.

### Update

What's new in a release.
showhow pins the range from your tags, CHANGELOG and version-bump commits, reads your own release notes first, keeps the 2-5 changes a user can see, and shows each one working in the real UI.
The most visual change is already moving, with "What's new in [version]" on screen, within 3 seconds.
A fixed or redesigned screen can morph from the previous release's real screen into the new one.
`--teaser` adds a short second video: the hook, one change and how to get it.

### Explainer

A narrated video about an idea, where every spoken sentence gets one picture drawn in code.

- **Your script or a drafted one.**
  A pasted script is narrated word for word.
  A topic gets a drafted script with every fact tied to a source, and the run stops for your approval.
  A fact it cannot source shows up as `[NEED: what is missing]`, and the plan check refuses to render until you fill it in.
- **A script people keep watching.**
  A drafted script opens on a short claim or question about the viewer's own world, not on the topic's name.
  Every rule comes with its reason, instructions never pile up three in a row, and the recap answers the opening.
  The plan check fails a plan that opens on a label, is mostly text on a plain ground, or describes a behaviour with nobody acting it out.
- **An opening that shows the subject.**
  The first scene, which is also the thumbnail, puts the claim on a panel beside a close-up of the subject with a person in it, in all three formats, and the recap mirrors it with everything put right.
  The plan check warns when the opening or the recap is text alone.
- **Visual types**, one per sentence:
  - `flow`, `chart` (bars from zero, axes first), `map`, `photo` (licensed) and `card` (one number, name or quote).
  - 2D motion: `stroke-reveal`, `kinetic-type`, `data-anim`, `morph`, `flat-scene`, and `parallax` for the intro.
  - `scenario`, for a behaviour or a policy: a cast person at a filled office set shows the wrong way and what goes wrong, then the right way.
    People play each action as a take (wind up, act, hold, settle), react with brows and eyes, grip what they carry and point at what they mean, and the camera pushes in on the prop and the face when the consequence lands.
    Twelve office props with states (a screen that locks, a drawer that padlocks) ship with it; a prop the library lacks is drawn for the video and shown as a still at the script stop.
    Each wrong and right label carries a word and an icon, and what it says is also spoken. `--no-cast` turns scenario off.
  - `scene3d`, one 3D stage per video: `machine` (gears, shafts and springs built from the script's numbers, with a cutaway, exploded view, slow motion and airflow), `globe` (a country, great-circle routes, a zoom that cuts to a flat map), `hero-number` or a `custom` scene written for this video on the same stage (checked for determinism and shown as a still at the plan stop); your own glTF model can stand in.
  - Every number in a 3D scene is also spoken, so the model never contradicts the voice.
- **Three formats in one run**: landscape, vertical and square, each laid out for its own frame.
  In vertical, text stays inside the area the platforms' own buttons leave free, the opening line is on screen from the first frame and the voice starts within the first second.
- **Preview before render**: one still per scene in every format, approved before the render.

### Promo

A commercial video: hook, promise, 2-3 benefits each shown working on a real screen, at most one proof, and exactly one call to action.

- **Hook** is the buyer's pain as on-screen text from frame 0, so it reads muted; the product is named within 5 seconds.
- **Benefits** show before, one action and after, each ending on one concrete result that is on screen and spoken.
- **Motion**: every scene names a layout and most are built from a tuned recipe: the real screen fills the frame while a page camera pushes in and tilts, a spotlight dims the rest, numbers count up, one hero number slams in, whip-pans land on the beat and captions turn from grey to ink as they are spoken.
- **Honest by default**: no number without a source, no customer name, logo or quote without a source and recorded permission, no comparisons with competitors, and a CTA that is never invented.
- **Two approval stops**: the script (with the render count and cost of any paid audio), then the preview stills.
- **Teaser on by default**: hook, strongest benefit and CTA in 15 seconds or less, in every format.
- **Partner products**: a promo for a product you resell keeps the partner's screens full-frame and unaltered, and adds their trademark and permission lines.
- Defaults to landscape, feed (1080x1350) and vertical, with safe zones for social overlays.

## Voice, music and languages

The voice leads: one narration clip per scene, and each clip sets its scene's length.
The music bed sits 20 dB under the voice, ducked under every line and never cut off abruptly.
That level is good practice in the spirit of WCAG 1.4.7 (Low or No Background Audio, Level AAA), which is written for audio-only content.

| Part | Free and local (default) | Paid, opt-in |
|---|---|---|
| Voice (`--tts`) | `kokoro`: English, `--voice <id>`, default `af_heart` | `elevenlabs`: any language, a voice picked to fit the style |
| Music (`--music`) | `bundled`: bundled tracks, then Incompetech (CC BY) | `elevenlabs`: a bed composed to the video's length; `suno`: the run pauses for a track you make on suno.com and drop in `work/music/` |
| Effects (`--sfx`) | `bundled`: Kenney and keyboard packs, then Openverse | `elevenlabs`: generated from the sound each scene's plan names |

Generated beds (Suno or ElevenLabs) are trimmed, faded out, beat-mapped and ducked by the same script, so cuts and reveals still land on the beat.

**Languages.** `--lang en,nl` makes one plan, one script approval and one set of videos per language.
Counters, chapters and "Now try it" are written in the plan's language, UI labels come from the product's own localized strings, and a label it can't find is `[NEED: ...]`, never a guess.
Every language other than English needs `--tts elevenlabs`.

## Look and feel

Five styles, in every type:

| Style | Feel |
|---|---|
| `clean` | Neutral, precise, product docs (default for how-tos) |
| `friendly` | Warm and patient (default for explainers) |
| `release` | Punchy, beat-locked change cards with "New" and "Fixed" tags (default for updates and promos) |
| `quick-tip` | One trick in 20 to 40 seconds |
| `hype` | Opt-in: kinetic type, 2-4 second cuts, bigger sound; demos stay readable and hype words are banned |

Add freeform direction on top, such as `--style "calm, like Apple support videos"`.

- **Themes:** `--theme <preset>` dresses the titles, cards, captions and counters: `showhow` (warm paper, ink line drawings and one teal accent) or any Hyperframes frame preset. Rebuilt product screens keep their own look.
- **Brand kits:** `--brand <name>` uses your colours, fonts and logo from `~/.showhow/brands/<name>/` (never committed); 3D scenes and 2D motion take their colours from it too. After a run on a repo, showhow offers once to save the theme it found as a kit.
- **Characters:** `--cast bear,owl` brings 2D characters from local kits in `~/.showhow/cast/<name>/` into any scene: they pop up from a corner with only their head in frame, hang in from the top, hop or walk in from any side, point at the thing being explained, blink, frown or gasp, and pose any limb, but never rest over a caption, a highlight, a counter or key text (the moves refuse to). Starters ship with it (CC0): showhow's own chibi mascots `bear` and `owl`, the mascots `blob`, `robot` and `fox`, and people in three styles (geometric by default, chibi, editorial line) dressed as a `librarian`, `developer`, `nurse` or `presenter`, or any role you describe; `/showhow cast <name> <character sheet>` draws a kit from your own character sheet for you to approve.
- **House style:** showhow reads `~/.showhow/verdicts.md` (your defaults and always and never rules) and `~/.showhow/edits.md` (before and after lessons) at the start of every run. When you ask for changes, it keeps the lasting ones there and shows you the diff.
- **Design floor:** the video's own chrome follows contrast and type checks and refuses generated-design defaults such as eyebrow labels and blurred gradient backgrounds.
- **Formats:** `landscape` (1920x1080), `vertical` (1080x1920), `square` (1080x1080) and `feed` (1080x1350); `--format all` or a comma list renders several in one run.

<p align="center"><img src="docs/assets/cast.svg" width="100%" alt="The starter cast. Mascots: bear, owl, blob, robot and fox. People built from a role: a librarian, developer, nurse and presenter in the geometric style, a developer in the chibi style and a presenter in the editorial line style." /></p>

*The starter cast. Each one is a kit you can copy to `~/.showhow/cast/` and change, and people take any role you describe.*

## Quality checks

showhow checks its own work and fixes a failure instead of arguing with it.

- **Plan gates** (`plan_gates.py`) run before anything is built: one action per step, steps long enough to follow, length limits, a "Now try it" ending, every number and bold label on screen also spoken, no `[NEED` left, the promo shape and proof permissions, the teaser shape, the audio settings, and no hype words in a `hype` run.
  For an explainer they also check the opening, runs of instructions, that somebody acts in a behaviour topic, and that a scenario scene says aloud what its label shows and names the prop it is about.
- **Composition check:** `hyperframes check` passes with zero errors, contrast included.
  A person or a prop that would rest over a caption or a label, or leave the frame, fails it, with the camera's moves taken into account; so does text outside the safe zone in vertical and feed.
- **Stills:** a snapshot at every highlight, result and transition, each described in a sentence before it is judged.
- **Video gates** (`video_gates.py`) measure the finished mp4: no blank frames, captions within 37 characters a line and readable in time, no dragging ending, no more than three general flashes in any second (WCAG 2.3.1, Three Flashes or Below Threshold, Level A; red flashes are left to a person), and a voice that starts within the first second in the narrow formats.
  Captions faster than 160 words a minute get a warning.
- **Render check:** frames pulled from the mp4 itself at every highlight, and the chapters matched against the real scene times.
  A render fails when any scene script throws, so a scene never ships without its animation.
- Loudness is normalised to -16 LUFS, -1 dBTP.

Every video also follows the teaching rules: outcome first, point before acting, one action per step, hold the result, say what changed so it works without sight, work muted, and never flash more than three times a second.

## Options

| Option | Values | Default |
|---|---|---|
| `--mode` | `howto`, `update`, `explainer`, `promo` | Inferred |
| `--source` | `codebase`, `general` | Inferred: `codebase` when the subject lives in the current project |
| `--style` (alias `--tone`) | `clean`, `friendly`, `release`, `quick-tip`, `hype`, or freeform | `clean`; `release` for updates and promos; `friendly` for explainers |
| `--format` | `landscape`, `vertical`, `square`, `feed`, `all`, or a comma list | `landscape`; landscape, vertical and square for explainers; landscape, feed and vertical for promos |
| `--tts` | `kokoro`, `elevenlabs` | `kokoro` |
| `--voice` | A Kokoro voice id | `af_heart` |
| `--music` | `bundled`, `elevenlabs`, `suno` | `bundled` |
| `--sfx` | `bundled`, `elevenlabs` | `bundled` |
| `--lang` | One or more language codes, such as `en,nl` | `en` |
| `--theme` | A frame preset, `showhow` first | The product's theme (`codebase`), a preset that fits the topic (`general`), `showhow` for explainers |
| `--brand` | A local brand kit name | None |
| `--cast` | One or two local cast kit names, such as `bear,owl` | None; a `scenario` explainer gets two starter people |
| `--no-cast` | Flag | Off; a behaviour or policy explainer uses `scenario`, and this turns that off |
| `--audience` | Freeform, such as "new users" | Inferred |
| `--title` | Text | Inferred |
| `--duration` | Seconds | Set by the narration |
| `--teaser` / `--no-teaser` | Flag | On for promos, off for updates, never for how-tos and explainers |
| `--music` / `--no-music` | Flag | Bed off for `clean`, `friendly` and `quick-tip`; on for `release`, explainers and promos |
| `--no-voice`, `--no-captions`, `--no-sfx` | Flag | All on |

`--mode general` is gone: use `--mode howto --source general` for a task and `--mode explainer --source general` for a topic.

## How it works

<img src="docs/assets/how-it-works.svg" width="100%" alt="Four steps: inspect, plan, compose, deliver." />

1. **Inspect.** Reads the code, docs and styles for the real flow, git history and release notes for an update, or official docs and screenshots for a general source.
2. **Plan.** Writes `showhow-plan.md` with the goal, audience, script and a scene-by-scene storyboard, then runs the plan gates. Explainers and promos stop here for your approval.
3. **Compose.** Generates the voice-over, sets each scene to its clip, and builds a Hyperframes composition that rebuilds your UI from its own components, styles and copy.
4. **Deliver.** Checks, renders every format and teaser, runs the video gates, and writes the poster, captions, chapters, companion doc, credits and share post.

## Privacy and cost

With the defaults, rendering, voice-over, captions and music run on your machine.
Two things can be downloaded per video: an Incompetech track when no bundled one fits, and a sound effect from Openverse when the bundled library has none; only the search terms are sent.
`--tts elevenlabs` sends the script to ElevenLabs, and the plan says so; `--music elevenlabs` and `--sfx elevenlabs` send only the music and sound prompts.
Before any paid call, showhow shows the cost estimate and waits for a yes (about $0.08 per 1,000 characters of narration, $0.15 per minute of music and $0.12 per minute of effects at API prices).
`--source general` and outside steps go online to read official docs and capture public pages.
`npx` (for the pinned Hyperframes CLI) and `uv` fetch their packages the first time; neither sends anything about your project.
showhow skips `.env` files, keys and credentials while it reads your project, replaces names, emails, hostnames, IDs and tokens with fictional values before anything reaches the video, and never signs in to a site or types a password for you.

## Credits

- Built on [Hyperframes](https://github.com/heygen-com/hyperframes) by HeyGen.
- Started as a fork of [brag](https://github.com/latent-spaces/brag) by Shunit Haviv Hakimi (MIT); parts of the audio pipeline still come from it.
- The design floor (`references/design-floor.md`) is adapted from [impeccable](https://github.com/pbakaus/impeccable), [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0), rewritten for video.
- The house-style files, the video gates, the review step and the motion values come from [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing), [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0), rewritten in our own words.
- Design-floor rules and the optional before and after change come from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); a video that uses the before and after credits it on the outro.
- The pictured-promise and one-view-per-point rules come from [taste-skill](https://github.com/Leonxlnx/taste-skill), [MIT](https://opensource.org/licenses/MIT).
- Fonts in the `showhow` theme: EB Garamond and Inter, [SIL Open Font License](https://openfontlicense.org).
- Country shapes for the `globe` scene: [Natural Earth](https://www.naturalearthdata.com), public domain.
- Music: "Happy Beats / Business Moves" by Sascha Ende ([ende.app](https://ende.app/en)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); extra tracks by Kevin MacLeod ([incompetech.com](https://incompetech.com)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), downloaded per video when needed.
- Sound effects: [Kenney](https://kenney.nl) and [unicae_games](https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes), CC0.
- Every CC BY track, sound effect or photo a video uses gets a line in `credits.txt` and on the outro.

## License

[MIT](LICENSE) for the skill.
Bundled and downloaded music, sound effects, fonts and photos keep their own licenses, listed above.
