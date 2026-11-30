# Motion toolkits for the showhow promo mode

Researched 2026-11-30.
Builds on `2d-motion-graphics.md` (GSAP, Remotion, Motion Canvas, Manim, Lottie, Rive license and seek table) and `competitor-landscape.md` (hosted tools).
Those two are not repeated; this file only adds what is new, and re-states a fact only where it changes a promo decision.
"Read" means I read the owner's repo, license file or docs page through the GitHub API or curl.
"Search only" means I saw it in a search summary.
"Not verified" means exactly that.
GitHub stars and push dates are from the GitHub API on 2026-11-30.

## Summary

- "brag" is almost certainly `latent-spaces/brag`, an MIT agent skill that turns a project into a 15-25 second launch video through HyperFrames (the user has since confirmed this).
- brag is the same pipeline as showhow (agent reads the repo, plans, hands a brief to HyperFrames, renders), so its value to us is its creative rules and its beat-sync procedure, not its tech.
- HyperFrames already ships a launch/promo story type, device and logo-outro blocks and a `beats` command, so most "promo" machinery exists; what is missing is a promo-specific rule set, claim checking, a hype style and a teaser cut.
- Every other toolkit here is either a different renderer (Remotion, Motion Canvas, Revideo, Rive, Theatre.js) or a source of ideas only.
- Biggest license flag: Remotion is source-available, not open source, and needs a paid company license for most teams.

## What "brag" is

Best match, high confidence: https://github.com/latent-spaces/brag.

| Fact | Value | Basis |
|---|---|---|
| Tagline | "You built it. Now brag." One command makes a short launch video from the project you just built | README, read |
| Author | Shunit Haviv Hakimi (latent-spaces) | LICENSE, read |
| Created / last push | 2026-06-16 / 2026-11-15 | API |
| Stars | about 22,967 | API |
| License | MIT for the code; bundled music is separate | LICENSE and `assets/music/README.md`, read |
| Install | Claude Code plugin marketplace, Codex plugin, or `npx skills add https://github.com/latent-spaces/brag --skill brag`; also exposed for opencode and Antigravity via symlinked discovery paths | README, read |
| Requires | Node 22+, FFmpeg, HyperFrames CLI (`npx hyperframes`) | README, read |
| Hosted twin | letsbrag.app: paste a site link, get a 20 second video | README, read; site not opened |

Why I am confident this is the one:
- Name, plugin, "launch video" and "powered by Hyperframes" all match the context of this task.
- The user confirmed the repo.
- A second repo, `shaaz1000/brag-motion`, is a fork-like combination of brag with another engine (see Other agent skills); it is not the original.

### How it works (read from the repo)

- Four steps, each a reference file the agent reads in turn: inspect the project (a rubric of 9 questions), plan and storyboard into `brag-plan.md`, hand a composition brief to HyperFrames, then validate, render and deliver.
- Division of labour: brag owns story, angle, tone, storyboard, audio choice and cue guidance; HyperFrames owns composition, timing mechanics, lint (`npx hyperframes check` is the gate) and render.
- Renderer: HyperFrames in the full workflow.
  Since version 0.4.0 there is also `/brag-slim`, a single `SKILL.md` that builds the video with whatever tools are on the machine (ffmpeg, a headless browser) and no HyperFrames; on Opus 5.5, Sonnet 5.5 or Fable 5.2 plain `/brag` switches to slim automatically, and `--full` keeps HyperFrames.
- Options: `--tone` (7 presets: default, polished, yc-parody, chaotic, deadpan, cinematic, app-store, or freeform), `--format` (landscape, vertical, square), `--duration`, `--no-music`, `--no-sfx`, `--title`, `--voice` (Kokoro, off by default).
- Output: `brag-output/` with `brag-plan.md`, a composition brief, `share-copy.txt`, `brag.mp4`, and a picked poster `brag.jpg` baked in as frame 0 of the mp4 so every platform thumbnail shows it.

### Creative laws worth knowing (read from `SKILL.md`)

- Short: 15-25 seconds unless `--duration` is explicit.
- Readable: fast in, then hold; a short label about 0.8 s settled, a sentence about 0.3 s per word.
- Specific: made for this exact project; "streamline your workflow" is banned; use the project's own copy and claims.
- Show the thing: at least one scene shows real UI; data about people is shown with obviously placeholder records, never real rows.
- The hook is everything: the first 2 seconds decide whether anyone keeps watching.
- Shape: hook (2-3 s), reveal (2-4 s), 2-3 highlights (5-12 s), punchline or outro (2-4 s).

### Beat sync (read from `references/step-3-compose.md` and `scripts/analyze_music_cues.py`)

- Cue sources, best first: a bundled preset JSON, `analyze_music_cues.py` on any track (Python plus librosa), or `npx hyperframes beats` (no Python, HyperFrames 0.6.99 or newer).
- `strongCues` (drops, swells, accents) are for major moments only: lock 1 to 3 per video, within about 0.15 s, marked `// beat-locked: 5.80s`.
- `beats` snap small sequential events (cards, stats) within about 0.10 s.
- Reading-time guard: if the items are text and beats are under about 0.6 s apart, reveal on every other beat or reveal fast and hold; non-text accents may still hit every beat.
- "Do not force every tween onto a beat"; readability and story come first.
- Audio-reactive visuals are subtle only (RMS/bass breathing a glow or card), no waveform bars, and no claim of exact BPM sync without a real beat detector.

### Audio assets and their licenses (read)

- Music: five "Happy Beats / Business Moves" tracks by Sascha Ende (ende.app), CC BY 4.0, explicitly not covered by the repo's MIT; credit line required: "Music: Sascha Ende, ende.app (CC BY 4.0)".
- SFX: Kenney.nl CC0 (statement from brag's own `audio.md`; I did not open Kenney's pages).
- `brag-motion`'s THIRD_PARTY.md says brag's music has "redistribution terms not stated", which contradicts brag's CC BY 4.0 note; I did not open ende.app to settle it.

### What brag does well for commercial/promo videos

- Hook-first planning with a written hook before anything else, and a fixed short length.
- A discipline for honest content: placeholder records for people data, no invented facts, project's own copy.
- Delivery polish: poster frame picked and baked in as frame 0, share copy drafted, vertical safe-zone bands (brag-slim: keep reading content between about 13% and 80% of height, out of the right 140 px of the lower half at 1080x1920).
- Beat-lock procedure with a reading-time guard.
- Tone presets that change pacing, type and transitions (`app-store` is the closest to a commercial feature-card look).

### Borrow into HyperFrames versus needs brag itself

Everything useful is process text, so all of it can be borrowed into showhow's promo reference files; nothing needs brag at run time.

| Item | Borrow as recipe? | Needs brag? |
|---|---|---|
| Creative laws, hook rule, reading-time floor | Yes, copy the wording into the promo reference | No |
| Beat-lock procedure (1-3 strong cues, +/-0.15 s, every-other-beat for text) | Yes; uses `npx hyperframes beats`, already in the HyperFrames skills (`references/film.md` mentions its `bpmConfidence`) | No |
| Poster as frame 0, share copy | Yes, ffmpeg step plus a text file | No |
| Vertical safe-zone bands | Yes, a check on one still | No |
| Bundled CC BY music and SFX | Technically yes, but needs the credit line | Do not bundle; license burden |
| `/brag-slim` no-HyperFrames path | Not needed; showhow is on HyperFrames | No |

## Other agent skills for promo and motion (read unless noted)

| Repo | License | Stars | Renderer | What is new for promo |
|---|---|---|---|---|
| Barty-Bart/motion-graphics, skill `explainer-high-energy` | MIT (LICENSE read; GitHub shows NOASSERTION); Geist fonts OFL; icons from Lucide (ISC) | 1,601 | Own single-file HTML with `window.seek(t)` pure function, Playwright capture, synthesised audio | A full hype recipe: 6-8 scenes of 1.5-3 s on a 120-140 BPM grid, a shape that carries across every transition, kinetic triplet at two beats per word, HUD corner brackets, grain, vignette, motion blur. Rule: no made-up stats, customers or offers; CTA only from a URL or offer the user gave |
| charlie947/motion-graphics-skills | MIT | 865 | Single HTML with `window.seek(seconds)` | `launch-video` (30-45 s, 7 beats: hook, proof, product working, quality tick, how it works, number with source, CTA), `newsletter-promo` (15 s: hook, three proof frames, end card), `apple-launch-film`, `brand-intake`. Never invent price, date, "spots left", testimonial or result |
| bangtutorial/bang-motion | MIT | 3,304 | Single `index.html` | Openers, promos, bumpers, kinetic type; "slides" vs "continuous world" rules; vertical and horizontal; header says it derives look from the brand through a required style brief (README only) |
| iart-ai/motion-skills | MIT | 2,421 | Not checked | 56 skills incl. kinetic typography and data-viz (search/README line only) |
| shaaz1000/brag-motion | MIT, with a non-MIT character likeness inside | 0 | huashu-motion engine (HTML + GSAP, own Chrome capture) | 30, 45, 60 s lengths and `om claims`: every on-screen claim is checked against the code |
| mattypark/Motion-graphics-skill | No LICENSE file in repo root (read); README install line points at a different owner | 174 | Canvas, SVG, Three.js, GSAP | Approval gates (script, plan, preview) before full render; ElevenLabs word timing |
| nexu-io/openmotion | Apache-2.0 | 17,717 | Not checked | Described as turning a reference video into editable motion graphics with a brand kit (search list line only) |
| vibe-motion/skills | None detected by API | 2,054 | Not checked | Not read; ranked 3rd in a third-party bake-off |
| zhuyansen/awesome-claude-video-skills | Listing, license not checked | 3,071 | n/a | Index of 578 repos, 108 under "Promo & demos"; includes a 2026-10-11 bake-off where 16 skills made the same 15 s promo; its own note says plain Claude Code with no skill also passed every check, so a skill must earn its place with a look or workflow |

Cautions on the list above:
- The bake-off scores only plays, length and size, copy readability and motion; the maintainers say look quality is not scored.
  Treat it as a pointer, not a ranking.
- None of these were run.

## Toolkit by toolkit

Columns follow the request: license, borrowable inside HyperFrames or needs another renderer, one idea for promo mode.
Where the first doc already covers the license and seek fact, I only add the promo angle.

### HyperFrames itself (already installed here)

- License: Apache-2.0 (API, `heygen-com/hyperframes`, about 92,979 stars, pushed 2026-11-30); the installed skills are read locally.
- Already has for promo: a launch/promo/feature-film type (`references/types/launch.md`: hook, tension, reveal, proof, payoff, claim, end card, usually 20-45 s), registry blocks for device scenes (`app-showcase`, `vfx-iphone-device`, `multi-device-splay`, `hero-device-assemble`), `logo-outro`, `logo-brand-close`, and `ai-answer-rank` (a marketing mock-UI block, from `npx hyperframes catalog --json`), plus `hyperframes beats` and `audio --only sections,onsets,moments`.
- Local rule that constrains hype: launch.md says "Real UI, never a mockup" and "never product UI tilted in 3D"; Barty-Bart's hype recipe tilts a floating UI card in 3D with ghost cards, so a `hype` style must be an explicit, labelled exception or keep tilt to a non-product card.
- Idea: promo mode should be a thin layer over `types/launch.md` plus the registry blocks, not a new engine.

### Remotion and its agent skills

- License (read, `remotion-dev/remotion` LICENSE.md and the pricing page): free for individuals, for-profit organizations up to 3 employees, non-profits and evaluation; every other company needs a Company License.
  Pricing page: Creators $25 a month per seat (manual, local, including AI agents), Automators $0.01 per render with a $100 monthly minimum, Enterprise from $500 a month.
  The repo notes Remotion 5.0 changes the license; PR 3750 says contractors will count toward team size and the company license will be bound to new terms.
  GitHub shows NOASSERTION for the repo license.
- Agent skills (`remotion-dev/skills`, about 8,442 stars, pushed 2026-11-24; API shows no license for the skills repo and I did not find a LICENSE file): 14 skills including `remotion-best-practices`, `remotion-captions`, `remotion-elements` (copies reusable titles, backgrounds, charts and caption styles into a project), `remotion-saas`, `remotion-render`.
- Docs pages for transitions, audio visualization, captions, shapes and Lottie exist (HTTP 200); I did not read them, so their feature depth is not verified.
- Borrow vs renderer: needs its own renderer (React component per frame), as the first doc says; can be used only as an idea source.
  The Elements model (copy source into the project, user owns the copy) is the same as `hyperframes add`.
- Commercial angle: a promo mode that outputs a Remotion project would pull showhow users into the company license; do not.
- Idea: none to copy technically; keep the template-to-project "copy source, you own it" pattern that HyperFrames already has.

### Motion Canvas and Revideo

- License: both MIT (API; `motion-canvas/motion-canvas` about 20,589 stars, last push 2026-07-02; `redotvideo/revideo` about 4,251 stars, last push 2026-07-15).
  Neither has been pushed in about four and a half months, so maintenance activity is lower than HyperFrames or Remotion (push dates only; no issue triage checked).
- Borrow vs renderer: both have their own TypeScript scene renderers (see first doc for Motion Canvas); I did not re-read Revideo's docs, so its rendering model is general knowledge (a fork of Motion Canvas aimed at programmatic rendering).
- Idea: generator-style sequencing (`all()`, `chain`) maps to nested GSAP timelines, which the first doc already notes; nothing new for promo.

### Rive

- License: web runtime MIT (API on `rive-app/rive-wasm`, pushed 2026-11-30).
  Editor pricing page read today: the free plan exports `.riv` files with a Rive splash screen; paid plans remove it.
  So the free editor is not clean for a commercial deliverable if the `.riv` is shipped as is; whether the splash appears in an MP4 render from our own player is not verified.
- Borrow vs renderer: needs authored `.riv` files and the Rive runtime's own render loop (first doc); skip as agent-built.
- Idea: skip for promo; the Rive angle is interactive in-app animation, not video.

### Lottie and dotLottie

- License: `lottie-web` MIT (API, last push 2025-09-01); `LottieFiles/dotlottie-web` MIT (API, pushed 2026-11-29).
  Animation files carry their own terms; I fetched the LottieFiles "Lottie Simple License" page but only got page chrome, so its terms are not verified.
- Borrow vs renderer: `lottie-web` can be seeked with `goToAndStop` (first doc) so it fits HyperFrames; dotLottie player seek not verified.
- Promo angle: ready-made Lottie icons or confetti are an option for end cards, but they need authored files and license checks per file.
- Idea: allow one optional user-supplied Lottie (logo sting) as an asset, never agent-generated.

### Theatre.js

- License: Apache-2.0 (API, `theatre-js/theatre`, about 13,174 stars), but last push 2024-08-14, so it looks dormant (push date only).
- Borrow vs renderer: a JS animation editor and runtime; features not read for this research, so any claim about its timeline editor or Three.js integration is general knowledge.
- Idea: skip; GSAP already covers the promo needs and has the seek contract HyperFrames uses.

### GSAP (re-checked for promo only)

- Already covered in the first doc (free for commercial use including SplitText and MorphSVG under the 2025-04-30 license; do not build a competing visual animation tool).
- Promo-relevant plugins from that doc: SplitText masks for kinetic type, MorphSVG for logo reveals and shape bridges, DrawSVG for line draws, MotionPath for a dot travelling a route.
- Idea: a kinetic-triplet component (three words, two beats each, each on its own background) as a registry-style snippet; Barty-Bart proves the pattern.

## Ideas for the promo mode, ranked

Ranked by value over effort, and by fit with HyperFrames and showhow's code-derived approach.

1. Claim check before render.
   Every on-screen claim, number and CTA must trace to the repo, docs or a user-supplied fact; anything unproven is dropped or shown as a labelled placeholder.
   Sources: brag-motion `om claims`, Barty-Bart "never invent facts", charlie947 launch-video "never invent a price, a date, a testimonial".
   Showhow already reads code, so this is mostly a checklist file plus a `claims` table in the plan.
2. Beat-lock rule for hype and teaser.
   Lock 1-3 strong cues at +/-0.15 s, snap sequential non-text accents to beats, reveal text on every other beat when beats are under about 0.6 s apart.
   Use `npx hyperframes beats` (already available); the teaser cut inherits the same grid.
3. Hook-first plan with a hard length and a 15 s teaser built from the same scenes.
   Write the 2-second hook before anything else; shape hook, reveal, 2-3 benefits, proof, CTA; the teaser is hook plus one benefit plus CTA, reusing scene files.
   Sources: brag creative laws and its 15-25 s window; charlie947 `newsletter-promo` 15 s structure.
4. Delivery kit: baked poster frame, share copy, vertical safe zones.
   Pick the strongest settled frame, bake it as frame 0 with ffmpeg, check one vertical still against the 13%-80% bands, write share copy.
   Source: brag `step-4-deliver.md` and brag-slim.
5. `hype` style as an opt-in recipe, labelled as an exception to `launch.md`.
   Carry a shape across scene transitions, kinetic triplet at two beats per word, corner-bracket HUD at about 50% opacity, grain and vignette, 120-140 BPM grid, end card with real URL only.
   Source: Barty-Bart `explainer-high-energy`.
   Keep real product UI untilted and unmocked per `launch.md`; if a 3D tilt is wanted, use a non-product card.

Not recommended: bundling brag's music (CC BY credit burden; showhow already uses Incompetech CC BY with credit), adopting Remotion, Rive or Theatre.js, or copying brag-slim's tool-agnostic build path.

## License red flags

- Remotion: source-available, company license required for most for-profit teams over 3 people; 5.0 counts contractors and adds terms.
- `remotion-dev/skills`: no license detected by the API; do not copy its text into showhow without checking.
- `mattypark/Motion-graphics-skill`: no LICENSE file in the repo root, and the README install command points at a different GitHub owner, so provenance is unclear; do not borrow code.
- `vibe-motion/skills`: no license detected.
- brag music: CC BY 4.0 requires attribution and is not under MIT; the sibling repo says redistribution terms are unstated, so confirm on ende.app before reuse.
- `shaaz1000/brag-motion`: MIT overall, but the cartoon character in `runtime/clip/lib/toon.js` is explicitly not licensed for other uses.
- Barty-Bart and brag-motion show NOASSERTION on GitHub although their LICENSE files read as MIT; I read the first lines only.
- Rive free exports carry a splash screen; Lottie files carry per-file terms (not verified).

## Sources

All checked 2026-11-30 unless noted.

| Topic | URL | Read how |
|---|---|---|
| brag repo, README, SKILL.md, references, scripts | https://github.com/latent-spaces/brag | GitHub API, read |
| brag music license | https://github.com/latent-spaces/brag/blob/main/skills/brag/assets/music/README.md | API, read |
| brag-slim | https://github.com/latent-spaces/brag/blob/main/skills/brag-slim/SKILL.md | API, grep only |
| brag hosted | https://letsbrag.app | Mentioned in README, not opened |
| brag-motion | https://github.com/shaaz1000/brag-motion | API, README/LICENSE/THIRD_PARTY/CREDITS read |
| Barty-Bart motion-graphics | https://github.com/Barty-Bart/motion-graphics | API, README and explainer-high-energy SKILL.md read |
| charlie947 skills | https://github.com/charlie947/motion-graphics-skills | API, README and 3 SKILL.md heads read |
| bang-motion | https://github.com/bangtutorial/bang-motion | API, README head read |
| Motion-graphics-skill | https://github.com/mattypark/Motion-graphics-skill | API, README head read |
| awesome-claude-video-skills | https://github.com/zhuyansen/awesome-claude-video-skills | API, README grep only |
| bitwize-music-studio repo | https://github.com/bitwize-music-studio/claude-ai-music-skills | API, README grepped for video/brag; CC0, 723 stars, org has one repo |
| HyperFrames | https://github.com/heygen-com/hyperframes | API for license and stars; local skills read |
| Remotion license | https://github.com/remotion-dev/remotion/blob/main/LICENSE.md | API, read |
| Remotion pricing and FAQ | https://www.remotion.dev/docs/license/pricing and https://www.remotion.dev/docs/license/faq | curl, read |
| Remotion 5.0 license PR | https://github.com/remotion-dev/remotion/pull/3750 | gh, description read |
| Remotion skills | https://github.com/remotion-dev/skills and https://www.remotion.dev/docs/agents/skills | API for repo, search summary for docs page |
| Motion Canvas, Revideo | https://github.com/motion-canvas/motion-canvas, https://github.com/redotvideo/revideo | API metadata only |
| Rive | https://rive.app/pricing and https://github.com/rive-app/rive-wasm | pricing page curl, grepped; repo API |
| Lottie, dotLottie | https://github.com/airbnb/lottie-web, https://github.com/LottieFiles/dotlottie-web, https://lottiefiles.com/page/license | API metadata; license page did not render |
| Theatre.js | https://github.com/theatre-js/theatre | API metadata only |
| Local house rules | `C:\Users\BeerdeVreeze\.claude\skills\hyperframes\references\types\launch.md`, `film.md`, `hyperframes-registry\references\discovery.md` | Read |

## Not verified

- `latent-spaces/brag` was never run; its output quality is unrated, and I read `SKILL.md`, parts of three references and the script header, not every file.
- Whether brag is the only "brag" the user meant; I found `brag-motion` and `letsbrag.app` as variants but did not search npm, skills.sh or Claude plugin marketplaces directly (WebFetch failed on the haiku model, so I used GitHub API and curl).
- The star count of 22,967 for brag is the API figure; it looks very high for a 5-month-old repo and I did not cross-check it.
- Kenney CC0 status, the ende.app standard license text and the Lottie Simple License text.
- Remotion docs pages (transitions, audio visualization, captions, shapes, Lottie) and the Remotion skills repo license file.
- Revideo and Theatre.js feature sets, dotLottie seek behavior, whether Rive's splash screen appears in rendered video, and whether Motion Canvas or Revideo are actively maintained beyond their last push dates.
- Barty-Bart, charlie947, bang-motion and brag-motion code was not run; claims are from their own READMEs and SKILL.md files.
- `nexu-io/openmotion`, `iart-ai/motion-skills` and `vibe-motion/skills` contents were not read beyond metadata and list descriptions.
- The bitwize-music-studio repo is a Suno music skill set with a promo-video tool in Python (ffmpeg); its README never mentions brag, so it did not resolve the name.
