# Character craft for HyperFrames explainers

Research date: 2026-12-08.
Read date for every source below is 2026-12-08 unless it says otherwise.
Marks: [P] = primary (official docs, installed skill source, the paper or book itself, read in this pass).
[A] = abstract or catalogue entry only, via a search result; the full text was not read.
[S] = secondary (a paper or site quoting another work); verify before relying on it.
[G] = general knowledge or my own design proposal, not checked against a source.
Local source files are cited by path; web sources by number in "Sources".

## Summary

- Biggest win for the least rig: act in "takes" on the current six parts (anticipate, act, hold, settle, with the head leading and the arms following), because HyperFrames' own character guide asks for exactly that and showhow's moves are all single-ease poses today [L1, L6].
- The weak spot (prop into a drawer or bin) is a contact problem: the hand has no elbow, no grip and no target tracking, so it cannot stay on a moving handle; a two-bone arm with a closed-form reach, three hand shapes and a prop with a moving part fix it, and all of it is a pure function of time [4, L2].
- HyperFrames offers no character blocks (the registry has none) and a character runtime only through Lottie; hand-rigged SVG is the cheapest route that stays deterministic and editable, so keep it [L2, L5].
- The evidence for characters in instructional video favours purposeful pointing and gesture over decoration, short segments, and showing a wrong example only when it is clearly labelled as wrong [10, 12, 16, 17, 18].
- Evidence for hooks, story arcs, shot variety and humour in instructional video is thin or mixed and mostly not about cartoon characters; treat those rules as craft, not as proven.

## D. Ranked changes for the scenario scenes

Ranked by effect for effort.
"Current rig" means it works with the six parts and `showhow-cast.js` as they are.
Effort is a guess: S is under half a day, M is a day or two, L is more.

| # | Change | Rig | Effort | Why (findings) |
|---|---|---|---|---|
| 1 | A `take` composite move: anticipation, act, hold, settle, with the parts offset in time (head first, arm 2 to 4 frames later, hand last) | Current | S | B1, B2; HyperFrames asks for it [L1]; anticipation prepares the viewer to follow the action [9]; start-of-action ordering is documented [7, 8] |
| 2 | Face states: brows, two or three eye shapes (wide, squint, closed), blink timed to beat changes, a held reaction | Small addition (new parts in `person.py`) | S to M | B3; consequence beats are mostly face and head; embodiment helps learning but the evidence is on gesture, gaze and expression together [11] |
| 3 | Three hand shapes (open, grip, point) swapped by opacity, one frame, with a short hold | Small addition | S | B3, A5; a grip is what separates "holding" from "a circle on a stick" |
| 4 | Two-bone arm (upper arm and forearm groups, hand a child) and a `reach(t, { at, bend })` move using closed-form IK | New rig (rebuilds the arm) | M | A2; fixes hand-on-target and arcs; the arm today is one rigid piece with a drawn bend [L6] |
| 5 | Prop with moving parts (drawer front slides, bin lid tips) and a hand that tracks the handle; the paper drops on an arc into the bin | Needs 3 and 4 for the full result; a reduced version works now | M | A2, A5, B1; the specific recipe is in "Recipe: drawer and bin" below |
| 6 | Shot variety inside the fixed set: hold the wide framing, one punch-in on the consequence, back out for the right beat | Current | S | A4 (HyperFrames numbers), C3; the shot-length evidence for explainers is thin |
| 7 | Upper-body lean: a `torso` group (torso, head, arms) that rotates about the hips, legs outside it | New rig (regroup, no new drawing) | S to M | B1; reading and looking at a prop become a lean plus a head tilt; Thomas and Johnston say actions start from the hips [7, 8] |
| 8 | Script-level craft: keep the wrong beat short and labelled, put one relevant gag in the consequence only, write the lines conversationally, land each pointing gesture on the word it matches | Current | S | C1, C2, C5; labelled wrong examples help, unlabelled ones mislead [17, 18]; pointing at the exact element helps, decoration does not [12] |

Sitting, three-quarter view and a drawn side view are not in the top 8.
They cost new drawings per character and the current set hides legs behind the desk; see A6.

## Recipe: drawer and bin

Goal: a person puts a note into the drawer, locks it; later a person drops a paper into the shredder bin.
Today the beat is a lowered arm while the prop sinks behind a wrapper [L6, `references/scenario.md`].

1. Split the `drawer` prop's front from its body: a `<g id="front">` that slides out along x, a body that stays.
   The current prop only has the states `open`, `closed`, `locked` [L6, `references/characters.md`]; keep those for the end states and tween `front` between them so the handle moves in space.
2. Compute the handle's position at each moment from the same tween (the slide is a known function of time).
3. Reach: the arm's upper and forearm rotations come from the closed-form IK in A2, sampled every 1/30 s over the slide, so the hand rides the handle both ways (pull open, push shut).
4. Hand shapes: `open` on approach, `grip` for the pull, `open` again to place the note, `point` is not used.
5. Take: look at the drawer (head leads, 0.1 to 0.2 s), reach, pull; place the note with a small downward arc, hold 0.3 to 0.5 s with the hand still in the drawer so the note reads as "inside"; push shut; turn the key (a one-frame `locked` state with a small squash of the lock) [G values; tune on stills].
6. Layering: the drawer front goes over the note and the forearm; the hand has to be above the front while it is gripping and below it while the note drops, so give the hand's group two z positions and swap at the contact frame (the existing wrapper trick does this for the note) [L6].
7. Bin: the paper leaves the hand when the hand opens, falls on a short arc (x linear, y `power2.in`, a small rotation), the lid or bin gives one small kick when it lands (a squash of 0.9 for 0.15 s using the existing `squash` pattern), the hand holds open for 0.3 s (follow-through), then drops.
8. Check: render stills at the grip, the pull's end, the note in, the push's end; add `staysInFrame` for the note and the drawer front in `index.motion.json` [L3, `references/scenario.md`].

This works on the current rig in a reduced form: keep the one-piece arm, add the sliding front and the paper arc, and put the hand circle on a target by rotating the whole arm with `point` to the handle.
That keeps the hand near the handle but not on it during the slide, which is why the two-bone arm is the real fix.

## A. Rigging in SVG and GSAP under the determinism rule

### A1. What HyperFrames itself says

- HyperFrames seeks each frame on its own, so motion must be a function of time and never of the previous frame [L2, 2026-12-08, [P]].
- Contract rules that bind a rig: tweens at absolute seconds; start states in `fromTo`; no `Date.now()`, no unseeded `Math.random()`, no timers, no `repeat: -1`; no CSS `transform` on an element GSAP transforms; measure layout once before building tweens, never in `onUpdate` [L4 items 3, 4, 6; L2, "GSAP facts that bite"].
- The character guide says: a rig is a set of parameters over time (position, squash, arm angles, an eye state, a mouth state), mood changes go through a take, parts are offset (head leads, arms follow) and never move in unison, contact sells it (feet on the ground, props held by the hand, eyes on what they look at) [L1].
- The same guide says hand-drawn life can be added by redrawing outlines about 12 times a second with a jitter seeded by `Math.floor(t * 12)` [L1].
- Runtimes the docs list: CSS keyframes, WAAPI, Lottie and dotLottie (`autoplay: false`, set `loop`, push to `window.__hfLottie`), anime.js, Three.js, p5 and canvas via the `hf-seek` event [L2].
- The guide says After Effects characters come in through Lottie [L1].
- The registry's discovery page lists no character, rig or mascot block; the only avatar-like entry is a YouTube lower third (`yt-lower-third`) [L5].
- I did not find a Rive, sprite-sheet or Spine runtime in the HyperFrames docs; Rive's own web runtime page does not document a seek or advance-to-time API, only autoplay, state machines and a "low-level API" for controlling its render loop [5, [A]].

### A2. Elbow, wrist, and reaching a target

Current state: each arm is one `<g id="arm-l|r">` holding a three-point polyline (shoulder, a mid point pushed 11 units outward, hand) and a hand circle; the group rotates about the shoulder pivot (`70% 8%` and `30% 8%`) [L6, `scripts/person.py` lines 59, 107-111, 266].

Cheap elbow by nesting:

- Make `arm-r` contain `arm-r-upper` (shoulder to elbow, drawn straight and vertical) and, inside it, `arm-r-fore` (elbow to wrist, drawn straight and vertical) and, inside that, `arm-r-hand`.
- Rotating the upper group about the shoulder carries the whole chain; rotating the forearm group about the elbow carries the hand; this is plain SVG group nesting, and GSAP rotates each group about its own `transformOrigin`.
- `transformOrigin` is measured in the element's own local space and works on SVG elements; `svgOrigin` uses the canvas's global space instead, and you can set one or the other in a tween but not both [3, [P]].
- Because the forearm is drawn straight, its pivot is the top centre of its box; put pixel values in `cast.json` instead of percentages if the box is not the bone.
- The existing slight bend is replaced by a rest elbow angle of a few degrees, so the arm still looks relaxed.

Reaching a target with closed-form two-bone IK (no solver, no state, one evaluation per frame or per sample):

```js
// bone lengths d1 (upper), d2 (fore); target (x, y) relative to the shoulder; bend = +1 or -1 picks the elbow side
function reach(d1, d2, x, y, bend) {
  const h2 = x * x + y * y;
  const c = Math.max(-1, Math.min(1, (h2 - d1 * d1 - d2 * d2) / (2 * d1 * d2)));
  const t2 = bend * Math.acos(c);                       // elbow angle, 0 = straight
  const k1 = d1 + d2 * Math.cos(t2), k2 = d2 * Math.sin(t2);
  const t1 = Math.atan2(y * k1 - x * k2, x * k1 + y * k2); // upper arm angle
  return { upper: t1, fore: t2 };                        // radians; convert and offset for the drawn rest pose
}
```

- The formulas are Juckett's: `cos t2 = (x^2 + y^2 - d1^2 - d2^2) / (2 d1 d2)`, then `t1 = atan2(y(d1 + d2 cos t2) - x(d2 sin t2), x(d1 + d2 cos t2) + y(d2 sin t2))`; negating `t2` gives the other elbow and still yields the right `t1` [4, [S]: a practitioner's page, not a standard text; the law of cosines it rests on is textbook geometry [G]].
- Unreachable targets: clamp the cosine into [-1, 1]; the arm then straightens (too far) or folds (too close) toward the target [4].
- Angles in SVG are clockwise and y points down, so flip signs once in one place and test with a still; this is the most likely first bug [G].
- Moving targets (a handle sliding, a carried prop): evaluate `reach` at the tween's own easing, for example every 1/30 s, and write the result as a keyframes array or a chain of short `ease: "none"` tweens; it is a pure function of time because the target's path is itself a known tween [G].
  `gsap.parseEase` would give the easing function in JS; I did not check it in the docs, so verify it before relying on it.
- Convert the target into the shoulder's coordinate space with `MotionPathPlugin.getRelativePosition()` or `convertCoordinates()`, which the docs describe as returning positions independent of nested transforms [1, [P]].
  Measure once before building the tweens [L2].
- `carry()` today moves the prop and the whole person together and does not move the hand relative to the body [L6, `showhow-cast.js` lines 253-288]; `reach` is the missing half: the person stays, the hand goes.

### A3. MotionPath

- `MotionPathPlugin` moves a target along an SVG path, path data or a point array; it has `align`, `alignOrigin`, `autoRotate`, `start`, `end`, `curviness`, `type: "cubic"`, `fromCurrent` and `relative` [1, [P]].
- Use: the paper falling into the bin, a prop's arc through the air, the hand's travel when you want a curved path instead of IK-per-sample.
- It does not solve the arm; it moves an element, so a hand target on a path still needs IK to turn that target into two angles.
- The showhow docs already list MotionPath and MorphSVG as free to use since 2025-04-30 [`skills/showhow/references/motion-2d.md` line 9; `docs/research/2d-motion-graphics.md`, source 2].

### A4. MorphSVG for mouths and hands

- MorphSVG animates a `<path>`'s `d` between shapes with different point counts; only `path`, `polyline` and `polygon` can be morphed, other shapes need `convertToPath()`; options include `shape`, `type: "linear" | "rotational"`, `origin`, `shapeIndex`, `map`, `precision`, `smooth`, `curveMode` [2, [P]].
- The page does not say how it behaves when a timeline is seeked or scrubbed; I found no statement either way, so test it: render stills at two out-of-order seek times and compare [2].
- For mouths the kit already swaps four drawings by opacity (`mouth-smile`, `-open`, `-flat`, `-frown`) [L6]; a morph adds in-between shapes, which only matters if a mouth shape is held for more than about a quarter of a second.
- For hands, prefer swapping three prebuilt drawings by opacity: no morph risk, one frame to change, and it matches how limited animation swaps drawings (B3).

### A5. Grip

- A grip is a hand drawing plus a hold anchor on the prop: the prop's `hold` anchor already snaps to the hand's tip in `carry` [L6].
- Add `hand-open`, `hand-grip`, `hand-point` inside the hand group; swap them at the contact frame, with the prop's anchor attached at the same frame, so the viewer sees the fingers close as the prop lifts.
- A grip drawn with the thumb over the prop reads better than a circle on top of it; put the prop between two draw layers of the hand (back fingers, prop, front fingers) [G].

### A6. Lean, sitting, turned head

- Lean or bend: regroup the body so one `torso` group holds torso, head and both arms, with its pivot at the hips and the legs outside it; rotate that group a few degrees to lean toward a prop [G].
  Today the head, hair and limbs are separate parts and the torso is static, so a lean needs a regroup in `person.py` but no new drawing [L6].
- Sitting: the desk already hides the legs [L6, `references/scenario.md`], so a seated person is the same body lowered by about the thigh length, with a chair back drawn in front of the torso; no new pose drawing is needed for a behind-the-desk scene [G].
  A seated person away from a desk needs a new drawing with bent legs.
- Turned head and three-quarter view: drawings, not rotation.
  The kit mirrors a whole figure with `face()` and moves the eyes with `look()` [L6]; a real turn is a swap between two or three head drawings (front, three-quarter, profile), hidden by a one-frame squash of the head's x scale at the swap [G].
  Limited-animation practice does exactly this (B3).
  It costs the head drawings per character, so do it only for the cast members who turn.
- Sprite sheets: HyperFrames has no sprite-sheet runtime in the docs I read; a sheet is an image with `steps()` or a per-frame `background-position` in a GSAP `onUpdate`, which is deterministic but loses the vector crispness and the theme colour variables [G].

### A7. Routes compared

| Route | Fits determinism | Editable in Studio | Cost | Verdict |
|---|---|---|---|---|
| Hand-rigged SVG plus GSAP (today) | Yes, by construction | Yes, in the HTML | Rig work in `person.py` and the kit | Keep; extend as in D |
| Lottie or dotLottie | Yes with the documented setup (`autoplay: false`, `loop`, `__hfLottie`) | Opaque JSON | Needs After Effects or a Lottie tool, a WASM player copied into the project, colours not on the theme variables | Only for a one-off imported character [L2, L1] |
| Rive | Unclear: no seek API in the docs I read [5] | No | A Rive editor and its runtime | Skip, as the earlier note concluded [`docs/research/characters.md`] |
| Sprite sheets | Yes | No | New drawings per pose, raster | Only for a held-pose swap set |
| Registry blocks | n/a | Yes | None | No character blocks exist [L5] |
| 3D (Three.js) | Yes via `hf-seek` | Partly | Large | Already researched [`docs/research/characters.md` 3.3] |

## B. Acting on a limited rig

### B1. The classic principles, ranked by return on a six-part rig

Primary sources I could read are weak on numbers.
Thomas and Johnston's book and Williams' book are not online; Lasseter's paper was only reachable as a scanned PDF and as the SIGGRAPH HyperGraph summary, which names the principles and gives no frame counts [6, [A]; the summary page states that it holds no frame counts].
So the numbers below come from HyperFrames' own guidance, from showhow's existing moves, or are marked [G] starting values.

| Principle | Carries a lot on a small rig? | Evidence and numbers |
|---|---|---|
| Anticipation | Yes, one counter-move per action | Chang and Ungar apply it to interfaces: a small contrary move before a big one prepares the viewer to follow the action [9, [A], OCR copy]; Neff's review lists recoil (a move opposite the intended one) among the most cited properties and calls it a form of anticipation [8, [P]]; start values [G]: 0.15 to 0.25 s, about a fifth of the main move, opposite direction |
| Follow-through and overlap | Yes, almost free: offset start times | HyperFrames: offset the parts, head leads, arms follow, vary the amounts [L1]; Thomas and Johnston, quoted in Neff: nearly all actions start with the hips with a small drop, then a turn or tilt, then a whiplash through the rest [7, 8, [S]: the book's words as quoted by Neff]; motion.md: the next element starts when the previous is 30 to 50 % done [L3]; start value [G]: 2 to 4 frames at 30 fps between head, arm, hand |
| Arcs | Yes, with the two-bone arm (A2) | A rigid arm rotated about the shoulder already moves on an arc; a hand that needs to reach a point on a straight line does not, hence IK per sample |
| Squash and stretch | Already used (`hop`, `squash`, `enter`) | Lasseter's list includes it; keep amounts small for people (the kit's `squash` is 0.88) [L6] |
| Staging | Yes; mostly composition | The character, the prop and the label in one read; the scenario layout already puts people behind the desk beside the prop [L6]; HyperFrames: "each action is one read", lead the eye to where it will happen, play the action fast and let the meaning land slowly [L1] |
| Timing and spacing | Yes | motion.md: landing slower than leaving, exits 40 to 50 % shorter than entrances, springs named by damping ratio (0.4 to 0.6 playful, under 0.3 a cartoon), ease by role not one `power2.out` for everything [L3] |
| Secondary action | Yes, cheap | A blink on a beat change, a head tilt while the hand works, an ear or hair `wiggle` [L6] |
| Holds and moving holds | Yes, the biggest single lever | HyperFrames: "hold the reaction"; a line the viewer must read holds about 0.5 s plus 0.3 s a word; hold 0.3 to 0.75 s before a payoff [L1, L3]; a moving hold is the idle sway the kit already has (`idle`) [L6] |

- Take structure for a mood change: anticipation, a squash, the new face, a settle; a face never snaps from one state to the next [L1].
- Never move both arms, both eyes or a crowd in unison [L1].
- Blink timing: showhow's `blink` is 0.07 s down and 0.1 s up [L6, `showhow-cast.js` lines 326-331].
  Spontaneous human blinks are reported at about 285 ms and 283 ms mean (two studies quoted by a 2015 paper), and a general range of 100 to 400 ms; the primary study (VanderWerf 2003) did not give me a usable figure [24, [S]].
  Fast cartoon blinks are a style choice, not a measurement; keep them short and do not fire them on a fixed period (the kit's idle blinks every 2.9 s, which can read as a tick) [G].
- Deterministic jitter and boil: seeded by `Math.floor(t * 12)` as the HyperFrames guide says, if a hand-drawn feel is wanted [L1].

### B2. A take, as one composite move (current rig)

Proposed `take(t, { anticipate, act, hold })` built from existing moves; the numbers are [G] starting values to tune on stills.

- t - 0.2: head tilts toward the target (`look`) and the body leans 1 to 2 degrees against the move (recoil).
- t: the main move, one ease from a family chosen by role (`power3.out` for a reach, `back.out(1.6)` for a point, as `point` does today) [L3, L6].
- t + 0.05 to 0.1: the second part starts (arm after head, hand after arm).
- Contact frame: a `squash` of 0.94 or so on the body, the face changes (B3).
- Hold 0.5 s plus 0.3 s per spoken word on the reaction beat, with `idle` sway under it [L3].
- Settle: parts return to rest on a long-tailed ease, 40 to 50 % shorter than the entry [L3].

### B3. Expression from few drawings

What I could read is thin: limited animation as a tradition is documented only at the level of a general encyclopedia [23, [S]].

- Limited animation reuses frames: cycles, mirrored drawings, still characters with only the mouth moving; Hanna-Barbera and Jay Ward and Filmation used it, and Chuck Jones' smear frame (a stretched in-between used instead of several drawings) appears in *The Dover Boys at Pimento University* (1942) [23, [S]].
- The article does not state drawings-per-second rules, on-twos or on-threes practice, or moving holds, so I give none [23].
- Practical translation for the rig [G]:
  - Pose to pose: author the key poses (anticipation, contact, reaction, rest) and let GSAP tween between them; the kit already works this way.
  - Strong silhouette: check each pose as a flat black shape; if the arm is lost against the body, change the angle, not the colour.
  - Eyes and brows carry the beat: three eye shapes (wide, normal, squint or closed) and two brow angles give the consequence beat its face, with the head tilt doing the rest; this is the cheapest expression upgrade.
  - Blink to mark a thought change, not on a timer.
  - Smear: for a fast `point` or a quick turn, swap in one stretched arm drawing for 1 to 2 frames; or use HyperFrames' render-time motion blur (`data-motion-blur="on"`, opt-in, with a cost it describes as varying by film) [L3].
  - Swap frames: for a hand shape change or a head turn, a single-frame swap hidden by a squash.
- Cut-out animation (jointed paper-like pieces moved as flat parts) is what the showhow rig already is; I did not find a source I could read for its conventions [not checked].

## C. Keeping a character-driven explainer interesting

### C1. Characters and pedagogical agents

- Earlier notes already cover: Schroeder et al. 2013 (agents help a little, moderated by context), the image principle (a visible speaker does not reliably help), the embodiment principle, behaviour modelling with mixed good and bad models [`docs/research/characters.md` section 1, [P and A]]; not repeated here.
- Instructor visibility alone does not help: Wilson et al. 2018, two experiments (168 and 206 participants), found no benefit of showing the instructor on mind wandering or comprehension and some evidence of a comprehension cost, though learners liked it and believed it helped [13, [A]]; this is about live presenters.
- Fiorella, Stull, Kuhlmann and Mayer 2019: a live-drawing instructor beat static drawings (d = .54 in experiment 1) and the authors concluded that specific presence features (dynamic drawing, eye contact) matter, not mere visibility [14, [A], live presenter].
- Mayer and DaPra 2012: across three experiments, agents with more human-like gaze, expression, body sway and gestures improved agent ratings and transfer; experiment 2 found it with a human voice but not a machine voice [11, [A]].
- Li, Wang and Mayer 2023: pointing at the relevant part of the graphic raised fixations and retention; pointing alone worked and gaze direction alone did not [12, [A]].
  The earlier "Getting the Point" study found the exact-element pointing was the active ingredient [12, [A], via the same search summary].
- Reading for showhow: a character earns time by pointing at the exact element, by acting a behaviour, and by showing a reaction; a character who stands and talks adds likeability, not learning.
  Gaze alone is cheap and harmless but is not what carries the effect [12].
- Personalization (conversational style): Ginns, Martin and Marsh 2013 meta-analysis of 3,312 students reported mean effects of d = 0.30 on retention and 0.54 on transfer, with small or non-significant effects in lessons longer than 35 minutes; Mayer's higher medians come from his own reviews, not that meta-analysis [21, [A]].
  Short explainers sit inside the range where it helped; this supports first-person, conversational scenario lines.
- Seductive details: the effect is small to moderate in reviews and stronger under limited study time; a 2021 study found no consistent harm to recall and transfer, and the effect on transfer is not clearly shown [20, [S], I did not reach Rey 2012 itself].
  Harp and Mayer 1998 is in the earlier note [`docs/research/characters.md`].
  Reading: decorative extras (a character doing something unrelated) cost little but gain nothing; keep gags tied to the point.
- Realistic avatars and the uncanny valley are covered in the earlier note and are not an issue for flat cartoon people.

### C2. Showing wrong, then right

- Booth, Lange, Koedinger and Newton 2013 (two in vivo algebra experiments): incorrect examples, alone or with correct ones, may be especially helpful for conceptual understanding [16, [A]].
- Adams and colleagues 2014 and Durkin and Rittle-Johnson 2012 report benefits of erroneous examples in tutoring systems; I have their titles and venues only [19, [A], not read].
- Muller, Bewes, Sharma and Reimann 2008: 364 first-year physics students, four multimedia treatments; the two that included a discussion of misconceptions were more effective [17, [A]].
- Counter-evidence: Kulgemeyer and Wittwer (2022 online, journal volume 2023): 149 pre-service teachers watched a 2 minute video that presented two force misconceptions as if correct, or the correct account; both groups felt they understood equally (1.66 vs 1.71 on a 1 to 5 scale, lower is stronger), but the misconception group scored lower on correct concepts (0.50 vs 0.63) [18, [P], read via Europe PMC].
- Reading: the harm in that study came from presenting the wrong idea as right.
  A wrong beat that is plainly labelled wrong (showhow's "Wrong" plate with a cross, spoken in the scene) is the helpful design in the studies above; never leave the viewer with the wrong version as the last image [`references/scenario.md`, `docs/research/characters.md`].
- Samples are students and adult learners on maths, physics and algebra; there is no study I found on cartoon people acting out workplace behaviours, so the transfer to showhow is an argument by analogy.
- Behaviour modelling with mixed models has the strongest evidence for interpersonal behaviour [`docs/research/characters.md` section 1].

### C3. Pacing, shots and how long a shot can hold

- Guo, Kim and Rubin 2014 (6.9 million sessions in four edX courses): median engagement time is at most 6 minutes whatever the video length, so chunks under 6 minutes; videos that alternate a talking head with slides are more engaging than slides alone; informal talking-head and Khan-style tablet drawing videos beat slides and code screencasts; faster, enthusiastic speakers are more engaging (speaking rates ranged from 48 to 254 words per minute, mean 156) [10, [P], read the full text via PDF extraction].
  Engagement here is watching time; it is not learning, and the courses are MOOCs.
- The paper's recommendation to "introduce motion and continuous visual flow" in tutorials comes from the tablet-drawing result, not a controlled test of motion [10].
- The earlier showhow note already carries the 15 to 60 s segment guidance for software demos [`docs/research/instructional-video-evidence.md`].
- Shot length: HyperFrames' own measurements of its launch films give montages cutting every 0.13 to 0.8 s, shots averaging 1.8 to 3 s with motion inside, a demo holding one framing for 7 to 10 s while the UI acts, and a hold of 0.3 to 0.75 s before the payoff; hard cuts belong inside a scene as punch-ins, and at most a third of seams should be hard cuts [L3, [P] for what the tool recommends, but measured on promotional films, not instructional ones].
- Cutting, DeLong and Nothelfer 2010 analysed 150 Hollywood films (1935 to 2005) and found shot-length patterns approaching a 1/f fluctuation; this is about feature films and I read the abstract only [25, [A]]; it is not evidence about explainer pacing.
- I found no controlled study of cut rate or camera moves in instructional animation; treat shot variety rules as craft.
- A scenario's two beats on one set are a deliberate repetition (same set, different behaviour), which supports comparison; a push-in on the consequence is the cheapest variation that keeps the set [L6].

### C4. Story structure for short explainers

- I found no experimental study I could read that tests a hook, stakes, goal and consequence structure in a short instructional video.
- One 2024 Learning and Instruction study (Endres and colleagues) reported that a value-evoking narrative frame, compared with an expository frame, was essential for sustained learning from emotionally designed videos [search summary only, [A]].
- Everything else here is craft [G]:
  - Hook: start the wrong beat mid-action, with the behaviour already happening, and keep the title off the first second.
  - Stakes: the consequence beat shows who sees or loses what (the passer-by reads the note).
  - A character with a goal: one want per beat (get the note off my desk), one obstacle, one result.
  - Consequence before the rule, rule before the right beat; end on the safe state, not the mishap (matches the last-image advice in C2).
- HyperFrames' character guide gives the same shape in other words: a character gives every transition a cause and the film its jokes; it rejects its own first try [L1].

### C5. Humour

- Evidence is mixed and mostly small: relevant humour tied to the content was linked to perceived learning and, in one lesson, retention; unrelated or hostile humour was not; null results exist for humorous visuals in a computer-based lesson and for funny clips before a lesson; a 2025 EEG study of 25 undergraduates found video-lecture humour raised motivation without clearly raising performance [22, [A], and [S] for the reviews it cites].
- Instructional Humor Processing Theory holds that humour should be relevant and contribute to the learning content [22, [S]].
- Reading for showhow: one gag per scenario, placed in the consequence, built from the behaviour itself (the passer-by's face when she reads the note), nothing aimed at a person or group; enjoyment is a reason to include it, not a learning claim.

## Not checked

- Thomas and Johnston, *The Illusion of Life*, and Richard Williams' *The Animator's Survival Kit*: not available online; every frame-count figure for anticipation, blink or overlap in B is a [G] starting value, not a quote.
- Lasseter 1987: only the SIGGRAPH HyperGraph summary (no numbers) and scanned PDFs I could not read; the full paper's text was not checked.
- Full texts of Mayer and DaPra 2012, Li, Wang and Mayer 2023, Wilson et al. 2018, Fiorella et al. 2019, Booth et al. 2013, Muller et al. 2008, Ginns et al. 2013 and the humour papers: abstracts and search summaries only; effect sizes beyond those quoted are unverified.
- Rey 2012 seductive-details meta-analysis, Adams et al. 2014 and Durkin and Rittle-Johnson 2012: not reached.
- GSAP: `MorphSVG` behaviour under seek or scrub is not stated in its docs; `gsap.parseEase` and `keyframes` arrays were not read in the docs; test both before relying on them.
- IK code is untested in this repo; the angle and sign conventions are the likely first bugs.
- Cut-out animation conventions and TV limited-animation drawing counts: no readable primary source found.
- Whether a Rive or sprite runtime works under HyperFrames: not in the installed docs, not tested.
- Anything visual: I rendered nothing, so every pose, hold and proportion in the recipe is a proposal to tune on stills.

## Sources

Local (read 2026-12-08):

- L1. `~/.claude/skills/hyperframes\references\types\character.md` - acting, reads, rig as parameters over time.
- L2. `~/.claude/skills/hyperframes\references\runtimes.md` - determinism, GSAP facts, Lottie and dotLottie setup, the seek protocol.
- L3. `~/.claude/skills/hyperframes\references\motion.md` - motion craft numbers, motion blur, `motion.json` assertions.
- L4. `~/.claude/skills/hyperframes\SKILL.md` - the contract.
- L5. `~/.claude/skills/hyperframes-registry\references\discovery.md` - no character blocks.
- L6. `skills/showhow/references\characters.md`, `references\scenario.md`, `assets\kit\showhow-cast.js`, `scripts\person.py`, `scripts\fixtures\scenario-demo\compositions\wrong.html`, `references\motion-2d.md`.
- L7. Earlier notes in `docs\research\`: `characters.md`, `business-characters.md`, `2d-motion-graphics.md`, `instructional-video-evidence.md`.

Web (read 2026-12-08):

1. GSAP, MotionPathPlugin. https://gsap.com/docs/v3/Plugins/MotionPathPlugin/ [P]
2. GSAP, MorphSVGPlugin. https://gsap.com/docs/v3/Plugins/MorphSVGPlugin/ [P]
3. GSAP, CSS core plugin (`transformOrigin`, `svgOrigin`, `smoothOrigin`). https://gsap.com/docs/v3/GSAP/CorePlugins/CSS [P]
4. Ryan Juckett, Analytic Two-Bone IK in 2D. https://www.ryanjuckett.com/analytic-two-bone-ik-in-2d/ [S, practitioner page]
5. Rive, web runtime (JS). https://rive.app/docs/runtimes/web/web-js [P, silent on seeking]
6. Lasseter (1987), Principles of traditional animation applied to 3D computer animation, SIGGRAPH '87, 35-44, DOI 10.1145/37401.37407; read only the SIGGRAPH HyperGraph summary https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/prin_trad_anim.htm [A]
7. Thomas and Johnston (1981), *The Illusion of Life*, p. 72 (the hips passage), as quoted in source 8 [S]
8. Neff, Lessons from the arts: what the performing arts literature can teach us about creating expressive character movement. https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf [P for what Neff states; [S] for the books he cites]
9. Chang and Ungar (1993), Animation: from cartoons to the user interface, UIST '93. https://courses.ischool.berkeley.edu/i247/s08/readings/Chang_AnimationInUI_UIST93.pdf [A, scanned PDF read through OCR text]
10. Guo, Kim and Rubin (2014), How video production affects student engagement, Learning at Scale. https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf [P]
11. Mayer and DaPra (2012), An embodiment effect in computer-based learning with animated pedagogical agent, J Exp Psychol Applied 18:239-252, DOI 10.1037/a0028616 [A, search summary]
12. Li, Wang and Mayer (2023), How to guide learners' processing of multimedia lessons with pedagogical agents; catalogue entry https://eld.bl.uk/catalog/100175079339_0x000001; the earlier "Getting the Point" study reached only via the same search summary [A]
13. Wilson et al. (2018), Instructor presence effect: liking does not always lead to learning, Computers and Education 122:205-220. https://uwspace.uwaterloo.ca/items/85a70662-2dfa-49b9-976a-fdc14f044c1d [A]
14. Fiorella, Stull, Kuhlmann and Mayer (2019), Instructor presence in video lectures, J Educ Psychol 111(7):1162-1171, DOI 10.1037/edu0000325 [A, search summary]
15. Schroeder, Adesope and Gilbert (2013); see the earlier note [`docs/research/characters.md`, source 2].
16. Booth, Lange, Koedinger and Newton (2013), Learning and Instruction 25:24-34, DOI 10.1016/j.learninstruc.2012.11.002 [A, search summary]
17. Muller, Bewes, Sharma and Reimann (2008), Saying the wrong thing, J Computer Assisted Learning, DOI 10.1111/j.1365-2729.2007.00248.x [A, search summary]
18. Kulgemeyer and Wittwer, Misconceptions in physics explainer videos and the illusion of understanding. https://pmc.ncbi.nlm.nih.gov/articles/PMC8932681/ (full text read through Europe PMC, last 7,000 characters not read) [P]
19. Adams et al. (2014), Computers in Human Behavior 36:401-411; Durkin and Rittle-Johnson (2012), Learning and Instruction 22(3):206-214; both cited by title only [A]
20. Seductive details: reviews cited in a 2023 Springer paper (https://link.springer.com/10.1007/s11251-023-09632-w) and Tislar and Steelman (2021) https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8442593/; Rey (2012) not reached [S]
21. Ginns, Martin and Marsh (2013), Educational Psychology Review 25:445-472. https://researchers.westernsydney.edu.au/en/publications/designing-instructional-text-in-a-conversational-style-a-meta-ana/ [A]
22. Humour: SAGE 2016 study https://journals.sagepub.com/doi/10.1177/2158244016670200; Bolkan, Griffin and Goodboy (2018), Communication Education 67:144-164, DOI 10.1080/03634523.2017.1413199; a 2025 EEG study; all through one search summary [A and S]
23. Wikipedia, Limited animation. https://en.wikipedia.org/wiki/Limited_animation [S]
24. Blink durations quoted from Guitton et al. (1991) and Sun et al. (1997) in https://arxiv.org/pdf/1507.01046; VanderWerf et al. (2003), J Neurophysiol 89:2784-2796 [S]
25. Cutting, DeLong and Nothelfer (2010), Attention and the evolution of Hollywood film, Psychological Science 21:440-447. https://www.psychologicalscience.org/journals/psychological-science/0956797610361679/ [A]
