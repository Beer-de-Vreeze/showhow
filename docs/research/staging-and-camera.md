# Staging and camera for scenario scenes

Researched 2026-12-08.
Scope: how one or two flat front-view 2D characters at a set are staged and shot in a short explainer, in landscape, vertical and square.
Claims carry a source number from the Sources section; "local" means a file in this repo or the installed HyperFrames skill.
"Secondary" means I saw the claim only in a search summary or a third-party page, not the owner's own text.
"Inference" and "my arithmetic" mean no source says it; I derived it from the cited files.
Nothing was rendered or run for this note.

## Summary

- The strongest-supported staging ideas are old and cheap: one idea at a time, a clear silhouette, and eyes led to where the action is [1][2].
- The 180-degree rule and eyeline matching matter only when the camera cuts between positions; the front-view rig never changes side, so the rule reduces to "keep screen direction and the axis the same across beats" [2].
- No study I found tests cuts, zooms or close-ups on a flat explainer like this; the nearest evidence says cuts at action boundaries are safe, and a minimal zoom is a plausible attention cue (secondary) [3][4][5].
- For vertical and square, platform guidance is thin and mostly secondary: Meta's developer docs give "bottom 35% clear", TikTok gives templates not numbers, and square has no safe-zone guidance at all [10][11].
- HyperFrames can do every move below as tweens on the set container inside one scene; the limit is that the cast kit's frame and keep-clear checks measure the static layout, not a moving camera [14][16].

## Ranked rules

Ranked by effect for effort.
"Rig" says whether the current front-view rig can do it; "new art" says what drawing it needs.

1. **Push in on the focus prop when the consequence lands (rig).**
   - At the moment the passer-by reads the note (fixture wrong beat, about 5.8 s), move the camera from the beat's wide framing to a medium close-up that holds the focus prop and the head of whoever looks at it, over 0.6 to 1.0 s with `power2.inOut`, then hold until the line ends.
   - Why: attention follows motion and the eye must be led to the one place the idea is [1]; a minimal digital zoom is reported to act as an attention cue (secondary) [5]; house law already makes between-step moves zooms and pans, 0.6 to 1.0 s, and camera moves ease both ways [14][16].
   - Numbers, relative to the focus box: take the region R = the focus prop's box united with the looking head's box, in set pixels (width rw, height rh).
     `s_close = min(frame_w / (1.3 * rw), frame_h_available / (1.3 * rh))`, so the region fills about 77% of the limiting side.
     The 1.3 margin is my choice, untested.
     Put the region's centre (cx, cy) at the frame point (fx, fy): `tx = fx - cx * s_close`, `ty = fy - cy * s_close` with `transform-origin: 0 0`.
   - Fixture check (my arithmetic, boxes read from `wrong.html`: note 1264,524 120x128; passer-by box 1275.5,318 375x600, head assumed at its top): region about 400 by 334 set pixels, so `s_close` is about 2.5 in landscape (height-limited), about 2.1 in square (width-limited) and about 2.0 in vertical (width-limited), against beat scales of 1.4, 1.244 and 1.5.
   - Hold the label `data-keep-clear` and keep it on screen; it is the muted-viewer carrier of the consequence.

2. **Change framing only at action breakpoints, one framing per action (rig).**
   - Allowed camera changes: doer exits then passer-by enters (about 3.5 to 4.6 s in the fixture), and the consequence push-in (rule 1).
   - Never move or cut mid-gesture (a carry, a point).
   - Why: viewers segment film at breaks in action more than at breaks in space or time (secondary) [3]; cuts at breakpoints gave fuller recall of that section and cut count did not drive segmentation (secondary) [4]; staging shows "one idea at a time" [1].
   - Inference: a push-in that starts as the passer-by's `look` lands uses the gaze as the cue, as continuity editing does [2].

3. **Fix the axis and screen direction once per point, across both beats (rig).**
   - Pick which side the doer enters from and which way they face; use the same side and direction in wrong and right, and the same side for the passer-by.
   - Why: the 180-degree rule exists so a cut does not reverse screen direction and eyelines [2]; the wrong to right switch is the one cut in the point, and the fixture already holds this (`face(0, "left")`, `from: "right"` in both beats) [16].
   - Eyelines: show the gaze (`look`) before the `point`, and hold it for a beat; viewers follow a gaze to its target [2].
   - Two people at once: stand them either side of the focus prop, each facing it, so both eyelines land on the prop; keep the one-at-a-time default for vertical (rule 5).
   - Honest limit: viewers often fail to notice a crossed line even in film (a review's citation) [2], so this rule is cheap consistency, not a hard law.

4. **Place the people on a third and give them looking room (rig).**
   - The person's centre at about 0.62 to 0.70 of the shown region's width, the focus prop between them and the frame's open side, so more space is in front of the face than behind it.
   - Fixture (my arithmetic from the CSS): landscape doer centre at 0.70 and note at 0.57 of the region; square 0.66 and 0.45; vertical 0.64 and 0.30 [16].
   - Source quality: the thirds grid and looking room are practitioner convention; I reached no primary text, and the 1797 origin is disputed (secondary) [9].
     Use it as a placement default, not as a rule with evidence.

5. **Vertical: one person at a time, key content inside 14% to 65% of the height, set at the bottom, label above (rig).**
   - On 1080 by 1920 that is y 269 to 1248; the set's lower part (desk, floor, plant) may fall below as scenery only [13][14][16].
   - Two people side by side do not fit at the beat scale: two 375 px people plus a 150 px gap need `s <= 1080 / 900 = 1.2` (my arithmetic), so stack them in time or depth.
   - Check the fixture: the note's start box ends at y 1278 in vertical (`524 + 128 = 652` set px, `652 * 1.5 + 300`; my arithmetic), past 1248 by 30 px; I did not run `hyperframes check`, so it is unverified.

6. **Stage gestures in silhouette (rig).**
   - Raise the arm out to the side to point; never act in front of the torso, where the hand disappears into the body [1].
   - Do not promise elbow, grip, bend or sit (already in `scenario.md`) [16].
   - Review each beat's key frame as a flat black silhouette before rendering.

7. **Reaction face close-up (rig for the framing, new art for the acting).**
   - Scaling the passer-by to a medium close-up works in the rig, but the face has eyes and four mouths and no brows (`person.py` has no brow layer) [16].
   - A close-up shows less than it costs unless the face can act; low rank until a brow layer exists.

Need new drawings (nothing in the rig does them): over-the-shoulder and true shot/reverse-shot (a back view), three-quarter turns, sitting, hands gripping, brows, a face that holds at close-up scale in the `line` style (its small face gets lost) [16].

### Cut versus move

- Within one set: move (push, pan), 0.6 to 1.0 s; this is the house law "same screen, same camera" and HyperFrames' ease rule [14][16].
- A hard punch-in inside a beat is allowed by HyperFrames ("hard cuts belong inside a scene") but the house law prefers a move; reserve it for `release` or `hype` energy [14][16].
- Between beats (wrong to right) the scene boundary is the cut; the right beat opens on the set as the wrong beat found it [16].
- If a move cannot be smooth, ring the area first, then jump (the existing rule from Plaisant) [local: `instructional-video-evidence.md`].

### What changes per format

| | Landscape 16:9 | Vertical 9:16 | Square 1:1 |
|---|---|---|---|
| Wide shot | Region about 1371 by 771 set px, `s` 1.4; person and prop on thirds | Region 720 wide, `s` 1.5, set at bottom under a 300 px band | Region about 868 square, `s` 1.244 |
| Close-up | `s` about 2.5 (height-limited) | `s` about 2.0 (width-limited) | `s` about 2.1 (width-limited) |
| People | One or two; two either side of the prop | One at a time | One or two, tight; two need `s <= 1.2` |
| Label | Top left, 56 px in | Top band inside y 269 to 1248 | Top left, 40 px in |
| Pace | 15 to 60 s per segment (instructional) | Platform guidance says shots of 1 to 2 s, a beat every 2 to 4 s [14]; this conflicts with a hold of several seconds, so keep the holds and move the camera at the beats | No guidance found |

Numbers in the wide row are the fixture's [16]; the close-up row is rule 1's arithmetic.

## A. Staging and composition fundamentals

### Staging, one idea, silhouette (read)

- Lasseter (1987), Pixar, defines staging as presenting an idea so it is completely and unmistakably clear, and says it carries over directly from 2D hand-drawn animation [1].
- The audience's eye must be led to exactly where it needs to be at the right moment; staging, anticipation and timing together direct the eye [1].
- Only one idea should be seen at a time; if much happens at once the eye does not know where to look [1].
- The object of interest should contrast with the rest: in a still scene the eye goes to movement, in a busy scene to something still [1].
- In Luxo Jr. only one of the two lamps does an important action at a time, never both [1].
- Silhouette: an action that happens in front of the body is unclear, so Disney staged actions to the side; Lasseter's example is a scratch staged at the side, not the stomach [1].
- Applies to our scenes: yes, all of it; the passer-by's `point` and `look` are exactly "look at this, now look at this" [1]. The fixture's one-at-a-time cast (doer exits before passer-by enters) follows it [16].
- Does not apply: Lasseter's staging is partly about camera angle and 3D pose (side-view silhouette); our rig is front view only, so silhouette is limited to arm and head angles.
- Not reached: Thomas and Johnston's *The Illusion of Life*, Richard Williams' *The Animator's Survival Kit*; the staging chapter text is unverified here.

### 180-degree rule and eyelines

- Smith (2012) states the rule: the camera never crosses the axis of action, the imaginary line between the main characters, so all shots stay in one 180 degree arc [2].
- Crossing the line reverses screen direction and where characters look relative to the screen [2].
- In shot/reverse-shot the two considerations are that the camera never crosses the axis and that eyelines match across the cut [2].
- Continuity cuts work by using attention cues: off-screen sounds, conversational turns, motion, gaze cues and pointing gestures [2].
- Viewers follow an eyeline to the target of a gaze (cited to Langton, Watt and Bruce 2000) [2].
- The caveat: viewers can understand spatial layout but often fail to notice when the line is crossed (cited to d'Ydewalle et al. 1998; Germeys and d'Ydewalle 2007); I did not read those papers, so this is secondary through Smith [2].
- Applies to us: the doer's gaze and point are the cues; the axis is the line between doer and prop, and it never flips because there is no camera move around the set.
- Does not apply: shot/reverse-shot and over-the-shoulder, since a reverse shot needs a character seen from behind or at three-quarter, which the rig cannot draw.

### Lead room, thirds, centring

- Thirds and looking room: practitioner convention; the earliest written "rule of thirds" (J. T. Smith, 1797) was about light and shade, not a screen grid (secondary, contested) [9].
- No primary text for headroom, lead room or centred versus offset framing was reached (Mascelli, Katz, Bordwell and Thompson are books I did not read).
- Judgement: for a flat front-view cut-out with a mirrored face, looking room is cheap and keeps the gaze direction readable; centring suits a single subject in vertical (HyperFrames: "one subject, centred, stacked") [14].

### Depth layers

- The set already layers back, people, desk, props, front [16].
- 2d-motion-graphics.md lists "offset and scale proportional to depth" for a layered camera (a parallax push) [local: `docs/research/2d-motion-graphics.md`, lines 94-95].
- Inference: a push-in at one uniform scale keeps the layers locked and is the safest; parallax needs separate layers moved by different amounts and breaks the "set is one container" simplification.

## B. Shot grammar for teaching

What exists:

- Signalling (cues that show how material is organised) has a median effect size of 0.70 and coherence (cut extraneous material) 0.86 in Mayer's tables, as quoted in a search summary of a Mayer handout; the handout's test counts conflicted with a handbook chapter and I could not open the PDF (secondary) [8].
- Attention cueing in animations helps pick out key information and sometimes improves learning; cues for structure and relations need more work; cues made for static images may not transfer (de Koning et al. 2009, abstract read) [6].
- A later de Koning study of spotlight and colour cueing is reported to guide attention without necessarily improving conceptual understanding (secondary, search summary) [6].
- Zoom as a cue: Glaser, Lengyel, Toulouse and Schwan (2017) tested static clips against minimal zoom-ins and zoom-outs with eye tracking; the summary I saw says zoom-outs and static clips patterned alike, and a citing preprint claims zoom-ins raise gaze coherence and dwell time (secondary; the citing claim unverified) [5].
- Cuts and comprehension in film: Schwan et al. (2000) report that segmentation followed breakpoints in the activity, not cut frequency, and cuts at breakpoints gave more detailed recall (secondary, abstract via search) [4].
- Magliano and Zacks (2011): edits that break the action change segmentation most; breaks in space or time had minor effects (secondary, abstract via search) [3].
- Segmenting and signalling meta-analyses, Plaisant's zoom advice, and the 15 to 60 s segment length are already in `docs/research/instructional-video-evidence.md` (sections 1 and 6) and are not repeated.
- Shot length: film averages fell from about 12 s in 1930 to about 2.5 s now (Cutting, secondary) [17]; these are entertainment figures and say nothing about teaching.

What is not there:

- No study I found tests close-up versus wide framing, or camera moves, on animated or cut-out explainers.
- Close-up versus wide in lecture video (for example a drawing-board close-up versus a talking head) exists, but I could not confirm its results from what I read.
- Nothing I found shows that cuts at action boundaries hurt learning; nothing shows they help beyond recall of detail in one film study.

Reading for the rules: put camera changes where the action changes, use a slow move rather than a jump, and treat the close-up as an attention cue whose benefit is plausible rather than proven.

## C. Vertical and square

Platform guidance:

- Meta, Reels ads (developer docs): resize to 9:16; keep text stickers, calls to action and key messages inside the safe zones; keep the bottom 35% free of text, logos and other key elements; no pixel dimensions are given [10].
- Meta's Stories spec reportedly says to keep about the top and bottom 14% (about 250 px) clear; the Help Center page returned 404 and I saw this only in a search summary (unverified) [12].
- TikTok Ads help: 9:16 recommended at 540 by 960 or larger, 16:9 and 1:1 (640 by 640 or larger) supported for non-Spark ads; the safe zone depends on orientation, caption length and extra formats; TikTok publishes template files and no numbers [11].
- Third-party guides disagree on the numbers: one gives top 14%, bottom 35%, sides 6% (which `design-floor.md` also uses), others a centred 1080 by 1420 (secondary) [13].
- HyperFrames (local, tool-enforced): safe area on 1080 by 1920 is 288 to 1248 px down and 120 to 888 px across, narrowing to 780 px below 840 px; `check` warns `outside_safe_zone`; outside it only texture or decoration [14].
- showhow's own floor: top 14%, bottom 35%, sides 6% (269, 672 and 65 px) [local: `skills/showhow/references/design-floor.md`].
- Square: no platform safe-zone guidance found; Meta's aspect-ratio page did not load [11][13].
  HyperFrames mentions 1:1 only in frame presets (`biennale-yellow`, `blockframe`: 1080 by 1080, "9:16 / 1:1 are guidance") [14].

Practitioner guidance:

- HyperFrames `vertical.md`: recompose, do not squeeze; one subject, centred, stacked; landscape side-by-side layouts become a vertical sequence; titles about 1.35 times landscape; nothing read under 28 px [14].
- Stacking versus side by side for two people and a prop: no source found; the width arithmetic in rule 5 is mine.

What "lay out per format, do not crop" implies for staging:

- Each format is a different region of the same set, chosen from the focus box and the doer's box; the shot is therefore a region, not a crop of the landscape picture [16].
- Because the set is vector, a close-up at 2x or more stays sharp; a crop of a rendered landscape frame would not [16].
- The staging has to survive three regions: a person placed for landscape thirds sits at 0.64 to 0.70 in all three of the fixture's regions by my arithmetic, which is why the fixture works; a new character placement should be tested in all three regions the same way.
- Close-ups need their own region per format, computed from the same boxes (rule 1), not a shared transform.
- The label moves per format (top band in vertical) and stays `data-keep-clear` [16].

## D. HyperFrames and GSAP for camera work

What is offered:

- Camera, zoom and reframe: "tween `scale` and `x`/`y` on a wrapper inside the clip", chaining states on one timeline [14].
- Camera moves ease both ways (`power2.inOut`); a landed title stays still and the motion moves to the camera or world [14].
- Registry camera and transition pieces exist (`camera-shake`, `camera-scan-gate`, `whip-pan`); I did not install or inspect them [14].
- Transitions with a cause (iris, whip, dip cut, blur swap): all caused by something on screen; hard cuts belong inside a scene, at most a third of seams [14].
- GSAP: `x`, `y` and `scale` are shorthand for translate and scale; `transformOrigin` sets the pivot; GSAP applies translation, then scale, then rotation, whatever order is listed [15].
- GSAP page does not fully explain how it reads a transform set in a stylesheet; it only offers `parseTransform: true` to force a re-parse [15].
- `motion.json` assertions (`staysInFrame`) run on the seeked timeline [14].
- Opt-in render-time motion blur softens fast zooms and spins (`data-motion-blur="on"`) [14].

How it fits the scenario setup:

- The set is one container (`#wr-set`, 1920 by 1080, `transform-origin: 0 0`) with one CSS `translate(tx, ty) scale(s)` per format in `index.html` [16].
- A camera is a `fromTo` on that container's `x`, `y` and `scale` inside the beat's own timeline; with origin 0 0, `x = tx` and `y = ty` match the CSS (inference from the GSAP order [15]).
- Write both ends of the tween explicitly, not `to`; the HyperFrames lint `gsap_css_transform_conflict` asks for the start inside the tween, and `fromTo` is its own advice [14].
- The per-format values live in `index.html` and a scene file cannot see the main root; the scene script reads its own root's `data-width` and `data-height` and picks the layout from the aspect ratio [16].
  So the close-up region per format has to be computed in the scene script from those two numbers (or passed as variables), not written in the root's CSS.
- A hard cut inside a beat is a zero-duration change of the same three values at a fixed time, which the cast kit already does for its instant moves [16]; it stays a function of time.
- Do not nest or `add()` one scene's timeline into another's; a camera that spans beats is not possible, so each beat sets its own start framing [14].

Limits under the determinism rule:

- No `Date.now()`, unseeded random, timers or `repeat: -1`; a camera tween has none of these [14].
- The cast kit measures the layout once, with `getBoundingClientRect`, when each move is written; `inFrame` and `data-keep-clear` therefore test where the character rests against the set's transform at that moment (the format CSS), not against the camera at the move's time (read from `showhow-cast.js`, not run) [16].
  Consequence: a push-in can put a person or the label out of frame or over each other and `hyperframes check` will not see it through the cast kit.
  Cover it with `staysInFrame` assertions on the seeked timeline and stills at each camera keyframe (`render.py ... --stills`, `check_fixture.py --at`) [14][16].
- A camera wrapper that carries the set must not carry the label; the label is outside `#wr-set` in the fixture, which is the right place [16].
- Existing rule "leave a set feature either whole or out of the frame" needs a second look at each camera keyframe, not only at the beat's start [16].

## Not checked

- Books not read: Thomas and Johnston, *The Illusion of Life*; Williams, *The Animator's Survival Kit*; Mascelli, *The Five C's of Cinematography*; Katz, *Film Directing Shot by Shot*; Murch, *In the Blink of an Eye*; Bordwell and Thompson, *Film Art*. Staging, lead-room and shot-size claims lean on Lasseter and Smith instead.
- Springer, PubMed and PMC pages were blocked (login redirect, cookie wall, captcha): Magliano and Zacks, Schwan et al., Glaser et al., and de Koning et al. (2010) are secondary here.
- Mayer's 2021 effect sizes: the handout PDF could not be read; numbers and test counts are from a search summary, and the test count conflicts between sources.
- Tversky, Morrison and Betrancourt (2002), and the Ilioudi 2013 close-up study, were found but not read.
- Meta's Stories 14% rule (page 404), YouTube Shorts official safe-zone guidance, and any official square (1:1) guidance.
- Whether the fixture's note really ends at y 1278 in vertical, or any of the "my arithmetic" numbers; no render and no `hyperframes check` run.
- The head position of the passer-by in the close-up region (taken as the top of the person box).
- The registry camera blocks, and how GSAP reads a stylesheet transform when a `fromTo` begins on a container that CSS already transforms (only the docs' gap was read).
- Whether 40 to 77% region fill, the 1.3 margin and a 0.6 to 1.0 s push look right; they are starting values to tune on stills.

## Sources

Read on 2026-12-08 unless noted.

1. Lasseter, "Principles of Traditional Animation Applied to 3D Computer Animation", SIGGRAPH 1987, Computer Graphics 21(4). https://www.ics.uci.edu/~fowlkes/class/ics162/exercises/lasseter.pdf (full text, extracted locally; Staging, section 2.4).
2. Smith, "The Attentional Theory of Cinematic Continuity", Projections 6(1), 2012. https://ualresearchonline.arts.ac.uk/id/eprint/21187/2/6679.pdf (full text, extracted locally; the d'Ydewalle, Germeys and Langton citations are Smith's, not read).
3. Magliano and Zacks, "The impact of continuity editing in narrative film on event segmentation", Cognitive Science 35(8), 2011. https://profiles.wustl.edu/en/publications/the-impact-of-continuity-editing-in-narrative-film-on-event-segme/ (abstract via search summary; full text on PMC3208769 blocked by captcha) (secondary).
4. Schwan, Garsoffky and Hesse, "Do film cuts facilitate the perceptual and cognitive organization of activity sequences?", Memory and Cognition 28(2), 2000. https://pubmed.ncbi.nlm.nih.gov/10790977 (abstract via search summary; page blocked) (secondary).
5. Glaser, Lengyel, Toulouse and Schwan, "Designing computer-based learning contents: influence of digital zoom on attention", Educational Technology Research and Development 65(5), 2017. https://doi.org/10.1007/s11423-016-9495-9 (search summary only; publisher page redirected to login) (secondary).
6. de Koning, Tabbers, Rikers and Paas, "Towards a framework for attention cueing in instructional animations", Educational Psychology Review, 2009. https://cris.maastrichtuniversity.nl/en/publications/towards-a-framework-for-attention-cueing-in-instructional-animati/ (abstract read); and de Koning et al., Learning and Instruction 20(2), 2010, https://repub.eur.nl/pub/15347 (search summary only) (secondary).
7. Tversky, Morrison and Betrancourt, "Animation: can it facilitate?", International Journal of Human-Computer Studies 57(4), 2002. https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf (abstract via search summary only; not used for a rule) (secondary).
8. Mayer, research-based principles handout (median effect sizes from Mayer 2021). https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf (PDF unreadable; figures via search summary, test counts conflict with the Cambridge Handbook chapter) (secondary).
9. J. T. Smith, *Remarks on Rural Scenery*, 1797, https://ia800206.us.archive.org/13/items/remarksonruralsc00smit/remarksonruralsc00smit.pdf (not opened); origin and meaning from Wikipedia and photo-history sites via search (secondary, contested).
10. Meta for Developers, Reels ads. https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/reels-ads (read).
11. TikTok Ads Help, Auction In-Feed Ads specifications. https://ads.tiktok.com/help/article/video-ads-specifications?lang=en (read).
12. Meta Business Help Center, Stories ads design specifications. https://en-gb.facebook.com/business/help/188477725155524 (404; the 14% figure is from a search summary) (unverified).
13. Third-party safe-zone guides: https://www.hopperhq.com/blog/instagram-reel-size/ and https://www.sirency.com/blog/instagram-reels-safe-zone (search summaries; they disagree with each other and with others) (secondary).
14. HyperFrames skill, local: `~/.claude/skills/hyperframes\SKILL.md`, `references\motion.md` (transitions, "The right mechanism"), `references\format.md` (nesting, lint rules), `references\types\vertical.md`, `references\types\explainer.md`, `references\overlays.md`; `~/.claude/skills/hyperframes-registry\SKILL.md` and `references\discovery.md` (camera items).
15. GSAP docs, CSS plugin. https://gsap.com/docs/v3/GSAP/CorePlugins/CSS/ (read via fetch summary).
16. showhow, local: `skills/showhow/references/scenario.md`, `characters.md`, `step-3-compose.md`, `design-floor.md`; `SKILL.md` "Teaching laws"; `skills/showhow/assets/kit/showhow-cast.js`; `skills/showhow/scripts/person.py`; `skills/showhow/scripts/fixtures/scenario-demo/index.html` and `compositions/wrong.html`, `right.html`; `docs/research/instructional-video-evidence.md`, `docs/research/2d-motion-graphics.md`.
17. Film shot-length trend (Cutting; Bordwell), via search summary of Cinemetrics-linked pages, https://cinemetrics.uchicago.edu/ (not opened) (secondary).
