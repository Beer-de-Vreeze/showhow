# Products like showhow: the field, the evidence and where showhow stands

Read 2026-12-08 (every vendor page and repo below, unless a line says otherwise).
This updates `docs/research/competitor-landscape.md` (read 2026-11-27); it cites that note instead of repeating what still holds.
"(read)" means the page text was fetched.
"(search)" means only a search-engine summary was seen.
Nothing was signed up for, downloaded or tried.
I could not watch any video; where a video is mentioned I describe only what its page states.

## Summary

- The closest competitors are no longer hosted tools: open agent skills now do the same job (`video-explainer`, `codebase-explainer`, `talkreel`, `explainroo`), all MIT, most on Kokoro plus a code renderer, and `competitor-landscape.md` missed all of them.
- showhow is ahead of every product found on sourced accuracy (`[NEED]` gate, real UI labels, fictional data), on local-by-default privacy and on breadth of automatic checks; no hosted tool offers all three.
- showhow is furthest behind on non-English voice (local voice is English only), on training output (SCORM, quizzes, analytics) and on scenario characters (one office set, 12 props, no elbow, grip or sit, a flapping mouth instead of lip sync).
- Generative video is not a rival for this job: Sora 2 and its API were shut down on 2026-09-24 and the Veo 3.1 preview models on 2026-10-22, and no vendor documents readable on-screen text for explainers.
- Independent quality evidence is thin everywhere: no named-author, dated, hands-on review of any tool in the set was found, and the only study found (13 students) shows no learning difference between avatar and human video.

## E. Ranked findings

Ranked by how much each matters to someone choosing a tool.

### 1. Behind: non-English narration needs a paid cloud voice

- Bar: HeyGen 175+ languages with lip sync; Colossyan 120+ languages with lip sync in each; Synthesia 140+ voices and 70+ dubbing languages (all vendor claims, A.2).
- Open bar: explainroo ships Kokoro with 54 voices in eight languages (English, Spanish, French, Japanese and others) free and local; German needs a paid voice or your own recording.
- showhow: Kokoro English only; every other language needs `--tts elevenlabs`, which sends the script to ElevenLabs (README, "Voice, music and languages").
- Match: add Kokoro's other-language voices per `--lang`, plus the pronunciation and glossary file already suggested in `competitor-landscape.md`.
- Fit: fits the design; it keeps the local default and is mostly voice and caption plumbing.
- Sources: [6], [10], [14], [24].

### 2. Behind: no training-grade output (SCORM, quizzes, branching, analytics)

- Bar: Colossyan (SCORM 5 exports a month on Professional, unlimited on Enterprise; 10 to 15 interactive videos a month, then unlimited) and Synthesia (roleplay shared by link, embed or SCORM; Pro adds interactive video) (vendor pages).
- Clueso gates SCORM and interactive video to Enterprise.
- showhow: none of these; it ships mp4, srt, chapters, a companion and a share post.
- Match: an interactive HTML wrapper and a SCORM zip are local work and fit; per-learner analytics and a hosted player contradict "local" and should stay out.
- Sources: [4], [5], [12], [13].

### 3. Behind: scenario characters (the feature just added)

- Bar for volume: Vyond (1,300+ AI avatars, three animated styles, "thousands of actions and expressions" on its own site, per-release batches such as 57 actions for kids and 20 for adults), Articulate Storyline (100,000+ combinations of character, pose and expression; about 100 characters; forum estimate of 33 poses and 12 expressions per illustrated character).
- Bar for settings: Colossyan names offices, factory floors, retail and healthcare as scenario settings.
- Bar for narrative: NINJIO ships one animated episode a month, written by "Hollywood writers, actors, and animators" (vendor claim).
- showhow: one `office` set, 12 props with states, 5 roles built from layers, 4 mouth shapes, moves `enter`, `point`, `carry`, `look`, `nod`, `shake`, `blink`, `pose`; the rig has no elbow, grip, bend or sit (`skills/showhow/references/scenario.md`).
- Gap: lip sync is a flapping `talk`, not visemes; Duolingo's published approach uses 20+ mouth shapes (`docs/research/business-characters.md`, P13).
- Match: more sets (meeting room, warehouse, home office), more roles and poses, a seated pose; none of it needs recording and all of it fits.
- Not worth matching: photo-real actors and conversational avatars (Synthesia Roleplay, Colossyan conversation); they need hosted models.
- Sources: B section, [4], [8], [9], [15], [16], [17].

### 4. Behind: updating a finished video after the product changes

- Bar: Supademo agents that re-record and refresh demos after a release; Clueso Agent auto-update (Enterprise paid add-on); Synthesia edits that propagate to links and LMS copies.
- showhow: `update` mode makes a new what's-new video; no mode patches an old one (README).
- Match: diff the code since the last render and rebuild only the changed scenes; git history makes this unusually cheap here, and it fits.
- Sources: [5], [11], `competitor-landscape.md` rows "Update an existing video".

### 5. Behind: it needs a developer setup

- Bar: Clueso, Arcade, Trupeer and Guidde run in a browser with a free tier; the installer here pulls Node, ffmpeg, Python, uv, whisper-cpp and a browser, on Windows only automatically (README).
- Open rivals have the same cost (Node 20 to 22, ffmpeg, uv, a 300 to 860 MB model download).
- No hosted tool is the audience for showhow; this only matters to a non-developer buyer.
- Match: not worth it; a hosted wrapper contradicts the design.
- Sources: [18], [19], [21].

### 6. Behind on proof: no independent evidence and little adoption data

- Bar: HyperFrames (the renderer) shows about 97.5k GitHub stars and Apache 2.0; GitDiagram 19.3k stars; explainroo 1.6k; `video-explainer` 818.
- showhow: no independent review, no benchmark, no user study found; star count not checked.
- No competitor has one either, so this is a level playing field, but the vendors sell reference customers.
- Sources: [20], [21], [22], [23], [24].

### 7. Ahead: sourced, checkable accuracy

- Avatar and animation tools read the script you give them and make no claim about its truth; Colossyan, Synthesia and HeyGen turn a document into a video but publish no fact-check step (not stated on the pages read).
- showhow ties facts to sources, refuses to render with `[NEED]` left, takes UI labels from the product's own code and localized strings, and checks the finished mp4.
- Nearest: showhowai.com marks gaps `[FILL]` and says "We never invent facts"; `talkreel check` fails on stats and quotes without a source; `codebase-explainer` checks facts against source and has a second agent review.
- showhow goes further than all three by rebuilding the real screens and gating the output (plan gates, video gates, loudness).
- Sources: [3], [20], [22], [23], `README.md`.

### 8. Ahead: local by default, with a stated data flow

- Hosted tools upload recordings, scripts or documents by design (all of A.1 to A.3, A.6).
- showhow sends nothing about the project in the default run; each outbound path (ElevenLabs, Incompetech, Openverse, `--source general`) is listed in the README.
- Only the open skills match this; `video-explainer` sends text to Google if you pick Gemini voice, `codebase-explainer` and `explainroo` stay local.
- Caveat: HyperFrames's browser Studio and `share` need a HeyGen sign-in and cloud render is optional; showhow uses the CLI, but its renderer is a dependency of a vendor that sells a rival (avatars).
- Sources: [20], [22], [24].

### 9. Not comparable: avatars, voice cloning, live roleplay

- HeyGen, Synthesia and Colossyan sell presenters and cloned voices; this is a different product and `competitor-landscape.md` was right to rule it out.
- The one study found says avatar and human presenter give similar learning, with the human preferred on experience (search summary; see C).

### 10. What nobody does

- No product produces both a sourced script and a rebuilt-from-code UI, and then plays a wrong-then-right behaviour scene on a real-policy script; the scenario tools above ship hand-written or stock scenes.
- No product publishes accuracy rates, render failure rates or a learning outcome measurement for its own output.
- No product offers per-scene patching from a git diff with a gate that fails the build when a spoken number and an on-screen number differ (showhow has the gate, not the patching).

## A. The field

### A.1 Screen-recording-to-tutorial tools

All need a human to record once.
`competitor-landscape.md` covers features; below is only what changed or is new on 2026-12-08.

| Product | Input and human effort | Output | Accuracy and update | Privacy | Price (read 2026-12-08) |
|---|---|---|---|---|---|
| Clueso | Recording, deck, PDF, prompt or browser agent; edit in editor | Video and articles, 10k+ AI voices on paid plans, translation on all plans | Real product shown; Clueso Agent auto-update is a paid Enterprise add-on | Hosted; not stated on pricing page | Free; Solo $30 a month yearly (page shows "full price $50"); Business $75 yearly ("full price $150"); a Thanksgiving sale was running [1] |
| Arcade | Extension capture, connectors, MCP | Video up to 5 min, 4K export | Model picks cost credits; manual edits free | Hosted; not stated | Free (250 credits once, 30 s); Lite $29 or $23 yearly (1 min); Pro $59 or $49 yearly (5 min); Enterprise custom [2] |
| Guidde | Capture | Narrated video, 50+ AI-voice languages | Real product; blur on Free and Pro, auto PII redaction on Enterprise | Hosted | Free; Pro $29 or $19 yearly; Business $59 or $39 yearly per creator [3] |
| Scribe | Capture | Step guides; video on all plans | Real product; auto PII redaction Enterprise only | Hosted | Basic free; Pro Personal $35 or $25; Pro Team $17 or $13 per seat; Enterprise custom [25] |
| Tango | Capture | Guides; Guide Me live on Free | Real product; PII redaction Enterprise | Hosted | Free; Pro $30 monthly or $22 yearly (1-2 users); Pro Team $20 or $15 (3+); Enterprise custom [26] |
| Trupeer | Recording | Video plus guide; 100+ languages | Real product; translation costs 100 credits per minute per language | Hosted | Free 10-day trial; Pro $40 or $49; Scale $199 or $249; Enterprise custom [27] |

Stated limits worth knowing: Guidde's Free tier contradicts itself on the page (25 or unlimited videos); Clueso's page lists video minutes yearly in the cards and monthly in the table (3 hours a year against 15 a month on Solo), unexplained.
Arcade's page says planning and edits use Claude models (High is "Claude Opus 5.5") and that existing customers move to new credit rates on 2026-12-16.

### A.2 AI avatar and presenter video

| Product | Input and effort | Output | Price (read 2026-12-08) |
|---|---|---|---|
| Synthesia | Script, doc, PPT, URL; review and publish | 125+ avatars on Starter, 180+ on Pro, 140+ languages, dubbing 70+ languages, SCORM, Syren AI video agent, interactive video on Pro, Roleplay sessions | Basic $0 (10 min a month, watermark); Starter $19 monthly or $14 yearly; Pro $89 or $59; credits shared across features; holiday offer from 2026-12-09 [4] |
| Synthesia Roleplay | Build a scenario, learners talk to an Interactive Avatar | Scored against a rubric, AI coach, SCORM; 7 languages (EN, DE, ES, FR, IT, PL, ZH) | Free 10 sessions a month; Learner Seats $29 monthly or $25 yearly [8] |
| HeyGen | Prompt, script, photo | 500+ to 700+ stock avatars, 175+ languages, Video Agent, 1080p on Creator, 4K on Pro | Free (3 watermarked videos, 1 minute); Creator $29 (600 credits, 30 min); Pro $49 (1,000 credits); Business $149 plus $20 a seat [6] |
| Colossyan | PDF, deck, URL, video; review plan | 300+ avatars, 700+ voices, 120+ languages, lip sync in each; branching and software simulation listed | Starter free (page: "$27/month worth of value"); Professional $59 yearly, extra members $30; Enterprise custom; conversational avatars only in Enterprise (1,000 min) [5] |

Accuracy: none of these publishes a fact check; they say the script is yours (not stated on the pages read).
Update cost: Synthesia edits propagate to links and LMS copies (`competitor-landscape.md`).
Privacy: hosted; Synthesia lists SOC 2 Type II, ISO 27001 and EU data residency for Roleplay [8].
Stated limits: Colossyan Professional is 30 minutes of NEO video a month and 40 scenes; Synthesia's pricing text is internally inconsistent on Pro's first-month price.

### A.3 Text-to-explainer and animated-character makers

| Product | Input and effort | Output | Price (read 2026-12-08) |
|---|---|---|---|
| Vyond | Text, doc, script, URL via Vyond Go; edit in Studio | Three animated styles, 1,300+ AI avatars, 650+ voices, 95-language translation, video up to 25 to 90 min; lip sync not mentioned on the pricing page | Starter $58 yearly or $99 monthly; Professional $100 or $199; Enterprise $137 yearly; Agency $167 yearly [9] |
| Powtoon | Template editing, Anything to Video | Characters with lip-sync on Advanced only, 3 to 30 min by plan; character and template counts not stated | Lite $15, Professional $40, Advanced $40 (sale, normally $125), all yearly [28] |
| Animaker | Template editing | Custom characters 55 a month on Max; lip sync not mentioned | Starter $25 yearly or $45 monthly; Pro $43 or $79; Max $79 or $139; the page shows older prices too [29] |
| showhowai.com | Topic or script, approve plan and stills | Three aspect ratios, captions | $1 trial then $19, $39 or $79 a month; $9 first video then $5; edits $2 [3] |

showhowai.com: still the nearest hosted twin; it states a script and facts you approve, preview stills before render, "[FILL]" for gaps and private-by-default files; no avatars [3].

### A.4 Generative video models

- OpenAI Sora 2 and the Videos API: the official guide says they were "shut down on September 24, 2026" and are no longer available, with no one-to-one replacement [30]; Axios reported the discontinuation plan on 2026-03-24 (search) [31].
- Google Veo 3.1 preview models (`veo-3.1-generate-preview` and the fast and lite variants): the model page says they were shut down in the Gemini API on 2026-10-22 and points to `gemini-omni-1.2-flash` or GA models [32].
- Runway: pricing lists Gen-4.5 at 12 credits a second, Standard $15 monthly or $12 yearly for 625 credits (52 seconds of Gen-4.5), Pro $35 or $28, Max $95 or $76; it states no maximum clip length [33].
- None of these pages states readable text, number or UI accuracy; explainroo's README says AI clips "get text and diagrams wrong" (vendor of a rival, but a stated limit) [24].
- Use for this job: b-roll at most; they cannot rebuild a real screen or keep a spoken number and an on-screen number equal.

### A.5 Code-to-video frameworks and agent skills (closest to showhow)

| Product | Input | How | Voice and languages | Accuracy | Privacy | Licence and size |
|---|---|---|---|---|---|---|
| HyperFrames (HeyGen) | HTML you or an agent write | Headless Chrome and FFmpeg render an HTML composition; about 450 registry blocks; 9 skills | `/media-use` skill: local tools or HeyGen | None built in | Studio and `share` need a HeyGen sign-in; cloud render optional | Apache 2.0; about 97.5k stars; Node 22.19+ [20] |
| Remotion skills | A request such as "make a promo video for a record store" | React compositions; skills are "best practices" for an agent | Not stated on the skills page | None built in | Not stated | Free for individuals and companies of up to 3; Creators $25 a seat a month; Automators $0.01 a render with a $100 monthly minimum; Enterprise from $500 [34] [35] |
| `video-explainer` (petergyang) | Topic, doc, codebase or URL | Three engines (Motion, Illustrated, 3D), HyperFrames renders to 1080p; 10 QA checks, a second agent reviews frames | Local or Gemini TTS; Parakeet alignment; languages not stated | Agent verifies facts; web sources attributed; no guarantee | Local unless Gemini chosen | MIT; 818 stars; about one minute long [22] |
| `codebase-explainer` (bhaveyx) | GitHub link or folder | Maps code and commit and PR history, checks facts against source, a reviewer agent, Remotion render under 10 minutes | Kokoro, two voices (narrator and sidekick); languages not stated | Facts checked against source | All local; warns to review before sharing private code | MIT; 0 stars; 9 commits [21] |
| `talkreel` (mohamedzhioua) | Repo, doc or idea | Claude Code writes scripts and HTML scenes; HyperFrames renders; real terminal views, Mermaid | Kokoro; English and French, Arabic with your own recording | `talkreel check` fails on unsourced stats and quotes | Offline | MIT; 0 stars; 61 commits; CPU render about 4x realtime [23] |
| `explainroo` (vincentsch) | Agent writes `script.md` and `scenes.js` | Headless Chrome, Rough.js, about 1,800 icons, camera moves | Kokoro, 54 voices in 8 languages; ElevenLabs or Cartesia optional | Layout check, speech check; no benchmarks | No telemetry; downloads about 860 MB first run | MIT; 1.6k stars; version 0.6.2 dated 2026-11-21 [24] |
| GitDiagram videos | A GitHub URL | About a minute, landscape or 9:16, captions burned in | OpenRouter voice | Script from Claude or GPT | Hosted early access; private-repo handling for video not stated | MIT; 19.3k stars [36] |

Star counts, commit counts and "last commit" were read from the repo page; none of the pages shows a last-commit date.
Of these only `video-explainer` and `talkreel` cover more than one input kind, and none has promo, update and how-to as separate types with their own gates.

### A.6 Interactive demo and documentation tools

| Product | Notes (read 2026-12-08) |
|---|---|
| Supademo | Free (5 guided demos, 50 videos); Scale $50 or $38 yearly (branching, variables, MCP); Business $249 or $199; Growth $450 or $350 (sandbox, voice cloning); AI Demo Agent credits $99 for 1,400, 1,500 free credits [11] |
| Storylane | Free; Starter $50 or $40; Growth $625 or $500 (HTML demos); Premium $1,500 or $1,200 (AI translation); AI voiceover in every plan [12] |
| Navattic | Starter free (1 demo); Base and Growth billed yearly, price not shown; Base has MCP server and 100 AI avatar minutes; HTML capture translation Enterprise [13] |
| Scribe, Tango | See A.1; documents and in-app guides rather than video |

These compete for the same job without video: a click-through the buyer can try.
They need a recording or capture of the real running product, so the demo can show a stale UI until re-recorded.

## B. Characters and scenario training

### What the products offer

| Product | Characters and sets | Actions | Lip sync | Evidence |
|---|---|---|---|---|
| Vyond | Three styles; "40,000+ props" and "thousands of actions and expressions" (site, search) [9] [37] | Expressions and actions picked from separate panels; releases add batches (57 for kids, 20 for adults, prosthetic arms 2026) | Separate automatic lip-sync tool that ignores low noises; pricing page silent [37] | Reviewers report limited motions and choppy extended scenes (G2 and Capterra, some 2020 to 2021, some vendor-invited) [38] |
| Articulate Storyline 360 | About 100 illustrated and photographic characters; 100,000+ combinations (Articulate blog, search) [15] | 33 poses and 12 expressions per illustrated character, three viewing angles (forum reply, unofficial) | Not stated | Forum users complain of few side poses and no talking poses for conversation scenarios [15] |
| Colossyan scenario avatars | Offices, factory floors, retail, healthcare, warehouses; counts not stated [4] [16] | "Gestures, head turns, and eye contact timed to speech" (NEO 2 generally) | "Adapts to each language" | Two-avatar conversations: third-party 2024 report, no independent test of quality [16] |
| Synthesia Roleplay | Named personas for sales, manager and retail conversations | Real-time conversation with an Interactive Avatar | Not stated | Scoring rubric and SCORM; 7 languages [8] |
| NINJIO | Animated episodes with characters; length and languages not stated on the page | One new episode a month, written by "Hollywood writers, actors, and animators" | Not stated | Vendor figures only (4.8 or 4.9 of 5 on Gartner Peer Insights, "55% reduction in risky behaviors") [17] |
| KnowBe4 | 47+ languages of content, AI video from your policies | Not stated | Not stated | The page does not describe animated characters [39] |
| Powtoon | Character library size not stated | Camera control from Professional | Character lip-sync on Advanced only | [28] |

### How the models differ

- Stock-library tools (Vyond, Articulate, Powtoon) hold hundreds of hand-made characters with a menu of poses and a fixed grid of backgrounds; you assemble scenes by hand or by AI prompt.
- Avatar tools (Colossyan, Synthesia) use video-model people in photo-real settings; actions are driven by the speech, not chosen.
- NINJIO sells finished, professionally produced episodes, not a tool.
- showhow draws every figure and prop from the script and fixes the acting to a small set of moves, so the same scene exists in landscape, vertical and square.

### showhow against that bar

- Rig: head, two arms, two legs, eyes; part ids with set pivots; no elbow, grip, bend or sit (`references/scenario.md`).
- Expressions: four mouth shapes (smile, open, flat, frown), blink, look, nod, shake; against Articulate's 12 expressions and Duolingo's 20+ visemes this is thin.
- Actions: `enter` (slide, hop, pop, walk), `point`, `carry`, `pose`, `look`; Vyond's thousands of actions include seated, typing and holding items.
- Sets: one `office` set with 12 props and named slots; Colossyan names four set types, Vyond tens of thousands of props.
- Lip sync: none in the rig; `talk` flaps the mouth while a line plays and is barred from lip-syncing someone else's voice.
- Where it can be level: wrong-then-right structure, labels that carry the point without colour, safe layout per format, props whose state changes (drawer unlocked to locked) and a plan gate that stops an unsourced behaviour.
- Verdict: for a security or workplace scenario video from a known policy, showhow is credible but visibly flatter than Vyond or a produced NINJIO episode; it is a small, honest set, not a library.

## C. Evidence of quality and adoption

### Not vendor marketing

- JMIR Formative Research, 2026: a randomised crossover feasibility study with 13 engineering undergraduates found no statistically significant difference in learning gain between avatar and human videos, with user-experience ratings favouring the human presenter; only a search summary was read, as the fetched page returned no text [40].
- Other studies named in the same search (a 2025 management course study, Netland and colleagues 2025, a 2026 three-condition experiment where the avatar was sometimes "distracting") are summarised in search results only; not read.
- Wireflow's "HyperFrames vs Remotion" by Andrew Adams, 2026-10-13: document review, not a test; he says "Neither project publishes a speed benchmark" and cites a second-hand report that Remotion gave better results from the same prompts [41].
- Skill123 on DEV Community (2026-09-21, one author-run directory): scores ten video skills out of 10 on trigger quality, structure, workflow, content, engineering and security; none is repo-to-video, and it does not say what inputs it used [42].
- User reviews of Vyond on G2 and Capterra describe limited actions and choppy extended scenes; several are from 2020 to 2021 and some were invited by the vendor [38].
- Trails.so (author not shown) tested Clueso and Trupeer for recording, editing and guide generation and found both narrations "fairly natural" and Clueso's script more salesy; search excerpt only [43].

### Vendor claims only

- Every figure on NINJIO's site (55% reduction, 80% retention, 4.9 of 5).
- Vyond "65% of the Fortune 500" and the "thousands of actions" count.
- Colossyan "80% video production cost reduction" (Sonesta) and "natural gestures and facial expressions".
- HeyGen and Synthesia realism claims; the blog tests found were affiliate-style.
- Clueso's own comparison pages (it ranks itself first).

### Public example videos

- I could not watch any video.
- `video-explainer` links two demo videos on its README (a one-minute general explainer and one prompt in all three styles); not watched [22].
- GitDiagram's gallery at `gitdiagram.com/videos` lists "about a minute" videos; not watched [36].
- Shot lengths, motion and on-screen text quality are therefore unrated for every competitor here.

## D. Comparison table

Verdicts are for someone choosing a tool to turn a product or topic into a narrated video with little editing.

| Dimension | showhow | Clueso | Arcade | Synthesia | Colossyan | Vyond | showhowai.com | video-explainer | codebase-explainer | explainroo |
|---|---|---|---|---|---|---|---|---|---|---|
| Input | Code, docs, git, or topic | Recording, prompt | Capture, connectors | Script, doc | Doc, PDF, URL | Text, doc | Topic or script | Topic, code, URL | Repo | Script by agent |
| Human work | Approve script and stills | Record, edit | Record, edit | Edit script | Review plan | Build in Studio | Approve plan and stills | Run agent | Run agent | Run agent |
| Shows the real product | Rebuilt from code | Yes (recorded) | Yes (recorded) | No | No | No | No | No | Partly (code) | No |
| Languages | English local; others paid cloud | Translation on all plans | Not stated | 140+ | 120+ | 95 translation | Not stated | Not stated | Not stated | 8 local |
| Characters | 2D script-drawn, one office set | No | No | Avatars | Avatars, scenarios | Large library | No | No | No | No |
| Privacy | Local default | Hosted | Hosted | Hosted, SOC 2 | Hosted | Hosted | Hosted, private by default | Local or Gemini | Local | Local |
| Update cost | New video per run | Agent add-on (Ent.) | Re-edit | Edits propagate | Edit scenes | Edit scenes | $2 edit | Re-run | Re-run | Re-run |
| Price | Free plus optional audio | $30 to $75 a month | $23 to $49 a month | $14 to $59 a month | $0 to $59 a month | $58 to $100 a month | $19 to $79 or $5 each | Free | Free | Free |
| Training output (SCORM, quizzes) | No | Enterprise | No | Yes | Yes | Not stated | No | No | No | No |
| Facts checked | Sourced, gated | No | No | No | No | No | Marks gaps | Agent checks | Source checks | Layout and speech |

Verdict per rival (showhow against it):

| Rival | Verdict | Reason |
|---|---|---|
| Clueso | Level | Same job; Clueso has translation, SCORM and an editor, showhow has real-UI accuracy without recording and local privacy |
| Arcade | Level | Arcade wins on speed for marketers and polish; showhow wins on update-from-git and no capture |
| Synthesia | Not comparable | Avatar presenter and LMS output against a drawn, sourced screen video; showhow behind on languages and SCORM |
| Colossyan | Behind | Training output, 120+ languages with lip sync and scenario avatars; showhow ahead only on sourced accuracy and privacy |
| Vyond | Behind on characters, ahead on automation | Library and actions far larger; Vyond needs hand-built scenes |
| showhowai.com | Level | Same explainer approach and approvals; showhow adds code-reading, four types, 3D and local running; the other is hosted and cheaper to start |
| `video-explainer` | Ahead | More types, plan and video gates, brand kits, cast, scenario; it has 818 stars and more reach |
| `codebase-explainer` | Ahead on checks, level on code reading | It reads history and reviews scripts; showhow adds real-UI rebuild and gates |
| `explainroo` | Level on rendering, ahead on workflow, behind on languages | 54 free voices in 8 languages against English only |
| Remotion skills and HyperFrames | Not comparable | Frameworks, not a workflow; showhow is built on HyperFrames |

## Not checked

- No video watched; no tool tried; no sign-in or trial.
- Vyond's help pages and the Articulate community pages returned 403; their numbers come from search summaries.
- Powtoon and Animaker character and template counts: not stated on the pricing pages read.
- Veo's GA specifications and clip lengths, and Runway's maximum clip length: not stated on the pages read.
- Remotion and HyperFrames showcase videos, HyperFrames release dates and showhow's own GitHub star count.
- KnowBe4, Infosec IQ and NINJIO prices and episode length: not on their pages (search figures conflict, so not used).
- Second half of Storylane's page, and Synthesia's page after the first 100,000 characters.
- The JMIR study page returned no text; its figures are from a search summary.
- Named-author hands-on reviews: none found for the hosted tools; the sources I did find are anonymous or affiliate-style, and I did not weigh them as evidence of quality.

## Out-of-date claims in `competitor-landscape.md`

- "Showhow ... only the capture tools' newest agent modes ... come close" and the whole field map: it omitted open skills such as `video-explainer`, `codebase-explainer`, `talkreel` and `explainroo`, which share showhow's approach.
- "Agent-native angle is table stakes in distribution": partly stale; the real competitors in distribution are now other open skills, not only the vendors' MCP servers.
- Clueso "Solo $40, Business $120": the page now shows $30 and $75 (a sale, with "full price" $50 and $150).
- Arcade "Free (250 credits once), Pro $49 annual": the free tier and Pro hold, but a Lite plan ($29 or $23) now exists and credit rates change on 2026-12-16.
- Colossyan "Starter $27": the page now lists Starter as free with "$27/month worth of value".
- Vyond "Starter $58, Professional $100": holds, but Enterprise ($137) and Agency ($167) are not listed in the older note.
- Gap-table rows "Preview stills per scene", "Script and scene plan approval before render", "Multiple aspect ratios in one run" and "Own music": README now says explainers and promos stop for both approvals and render several formats in one run.
- Gap-table row "Multi-language narration": showhow has `--lang`, but non-English narration still needs ElevenLabs.
- invideo listed as the generative end: Sora 2 is shut down (2026-09-24) and Veo 3.1 preview is shut down (2026-10-22), so "frontier video models" claims need re-checking per vendor.
- "Which products have a local or offline mode was not researched; assume none": true of the hosted set, false of the open skills above.
- "Not recommended: avatars": still stands, but scenario characters are no longer out of scope.

## Sources

All read 2026-12-08 unless marked.
URLs are the pages fetched; none shows a publication date unless noted.

1. https://www.clueso.io/pricing
2. https://www.arcade.software/pricing
3. https://www.guidde.com/pricing and https://www.showhowai.com
4. https://www.synthesia.io/pricing
5. https://www.colossyan.com/pricing
6. https://www.heygen.com/pricing
7. (unused)
8. https://www.synthesia.io/sessions/roleplays
9. https://www.vyond.com/plans/ and https://www.vyond.com
10. https://colossyan.com/scenario-avatars
11. https://supademo.com/pricing
12. https://www.storylane.io/pricing
13. https://www.navattic.com/pricing
14. https://github.com/vincentsch/explainroo (languages)
15. https://community.articulate.com/articles/bring-courses-to-life-with-characters-from-content-library-360 (403; figures from search results)
16. https://www.colossyan.com/posts/scenario-based-training/ and TechCrunch 2024-02-06, https://techcrunch.com/2024/02/06/colossyan-uses-genai-to-create-corporate-training-videos (search)
17. https://ninjio.com
18. https://github.com/bhaveyx/codebase-explainer (setup)
19. https://github.com/vincentsch/explainroo (setup)
20. https://github.com/heygen-com/hyperframes
21. https://github.com/bhaveyx/codebase-explainer
22. https://github.com/petergyang/video-explainer
23. https://github.com/mohamedzhioua/talkreel
24. https://github.com/vincentsch/explainroo
25. https://scribe.com/pricing
26. https://www.tango.ai/pricing
27. https://www.trupeer.ai/pricing (page says dated 2026-12-08)
28. https://www.powtoon.com/pricing/
29. https://app.animaker.com/pricing
30. https://developers.openai.com/api/docs/guides/video-generation
31. https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app (search; not fetched)
32. https://aistudio.google.com/docs/video
33. https://runway.com/pricing
34. https://www.remotion.dev/docs/ai/skills
35. https://www.remotion.dev/docs/license/pricing.md
36. https://github.com/ahmedkhaleel2004/gitdiagram
37. https://help.vyond.com/hc/en-us/sections/17215784488852-Talking-Characters and https://product.vyond.com (search; 403 on fetch)
38. https://www.g2.com/products/vyond/reviews and https://www.capterra.com/p/182240/Vyond/reviews/ (search)
39. https://www.knowbe4.com/products/security-awareness-training
40. https://formative.jmir.org/2026/1/e90037 (search summary; fetch empty)
41. https://www.wireflow.ai/blog/hyperframes-vs-remotion (Andrew Adams, 2026-10-13)
42. https://dev.to/skill123/the-10-best-video-generation-skills-for-ai-agents-tested-and-scored-3k3j (SKILL123.me, posted Sep 21, year not shown)
43. https://trails.so/compare/clueso-vs-trupeer (search excerpt; author not shown)
44. `README.md`, `skills\showhow\SKILL.md`, `skills\showhow\references\scenario.md`, `skills\showhow\references\characters.md`, `docs\research\competitor-landscape.md`, `docs\research\business-characters.md`
