# Reels (`--reel`)

A reel is a 15-25 second voiceless cut of a promo or an update, made to be watched muted in a feed or autoplayed in a README.
It is brag's launch-reel craft ([latent-spaces/brag](https://github.com/latent-spaces/brag), MIT) inside showhow's rules.
Research and every number below: `docs/research/brag-study.md`.

It is a flag on `--mode promo` and `--mode update`, not a new type: the shape, sources, proof and grounding rules stay as they are.
A how-to needs its voice to teach and an explainer is one picture per voiced sentence, so they refuse `--reel`; a reel has no teaser.

## Shape and timing

- 15-25 seconds, 18-22 is the sweet spot; the hard limit is 30 (P-time).
- Promo: hook (4-6 beats), promise (4-8), 2-3 benefits (6-10 each), at most one proof (4-6), the CTA (4-8), an optional outro.
  Update: the hook with "What's new in [version]" on screen, 2-3 changes (6-10 beats each), how to get it (4-8).
- Every scene is a whole number of beats of the track (P-beat): its heading's seconds equal `Beats x 60 / tempo` within one frame, and every cut falls within 0.10s of a beat.
- 1-3 strong cues (the hook landing, the strongest result, the CTA or end card) lock within 0.15s of a beat.
- Two strong benefits beat three thin ones; one claim per scene. A reel that wants seven claims is a tour: make the long video for that.

## Copy

- At most 7 words on any card and the hook, at most 40 on screen in the whole reel (P-hold).
- Each scene holds its text at least 0.6s + max(1.5s, 0.3s a word) (P-hold): the entrance, then time to read.
- The product is named by 5 seconds (P-hook); P-words bans the hype list plus "streamline", "elevate" and "excited to share".
- Sentence case; all caps only in `hype`.
- With no voice, `## On-screen script` lists every `On screen:` line in order; it becomes the text alternative in `showhow.md`.

## Motion

- Entrances 0.3-0.6s, then hold; never in fast and gone.
- Cuts land on the beat; between two busy layouts, cut hard or dip through the background, never a plain crossfade (a double exposure of two screens).
- No flash frames or strobe (the no-flashing law replaces brag's flash cut); a 1.2 to 1.0 zoom cut is allowed in `hype`.
- Show the real thing in at least one benefit (a screen, a click, typing); at most one scene is a pure stat or headline card.
- Scenes hold their final state to the end, so stills and the poster show settled frames.

## Sound

- Music leads; no narration, captions or ducking unless the plan says `narrate: yes`.
- Pick the track at plan time and write its tempo; set `offset` (the second of the track that plays at frame 0) so a beat lands on frame 0.
  `suno_music.py` and `analyze_music_cues.py` give the tempo and the beat grid.
- SFX fire on the beat with the motion they score, sit under the music, and number 3-5 in `release`, 2-3 in `clean`, more in `hype`.
- The music ends on a strong cue under the CTA or end card and fades over the last second, never cut off.

## The plan

The promo or update template (`step-2-plan.md`) with:

- a `## Reel` section: `narrate`, `track`, `tempo`, `offset`, `strong-cues`, `poster` (seconds of a settled frame);
- `Beats: N` on every scene, and headings with two decimals (`### Scene 1 - Hook - 2.72s`);
- no `Narration:`, `Spoken:` or `Caption:` lines with `narrate: no`;
- `## Teaser` as `none`.

The gates: P-shape, P-hook, P-proof, P-partner, P-need, P-words and P-audio run as for the type; P-time is the reel's; P-described runs only with `narrate: yes`; P-teaser does not run; P-beat, P-hold and P-poster are the reel's own.

## Build, render, deliver

- Build the composition from the plan's scene times; never retime a scene in the composition, change the plan and its `Beats` instead.
- Stills from every scene at its settled point and at each cut, then `render.py ... --poster-at <poster>`: the poster is the plan's settled frame, baked as frame 0.
- On the mp4: `video_gates.py` (G-blank and G-frames, the frame count against the duration; no captions to gate), then `frame_sheet.py` at each strong cue.
- Deliver `<video-name>-reel.mp4` and its poster, `showhow.md` with the on-screen script, and a 1-3 sentence `share-copy.md` caption; no `captions.srt` or `chapters.txt` for a voiceless reel.
- Default format: `vertical` for feeds, `landscape` for a README or a site; keep text clear of the vertical safe zones (`promo.md`).
