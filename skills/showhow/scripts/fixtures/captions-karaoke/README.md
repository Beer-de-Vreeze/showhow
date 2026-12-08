# captions-karaoke

The grey-to-ink karaoke captions for promo and update (`kit.karaoke`, step-3-compose.md, "Caption style"): three cues in 10 seconds on a plain paper ground.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py captions-karaoke --captions --format landscape,feed,vertical --at 1.8,5,9,1.8
```

Each format must print 0 changed pixels and a caption line ending in `ok`; the stills stay in `out/captions-karaoke/<format>/stills`.
`--captions` reads the first still, half way through the first cue: the ink and the grey of the unspoken words must each have 4.5:1 on the plate, and the grey must be lighter than the ink.
The ground stays plain and grain-free, because that check takes the plate, ink and grey from exact pixel colours.

Expect, in every format:

- 1.8s, half way through the first cue: "You find the answer in your" in ink, "own files" in grey.
- 5s: the second cue, "Every order and return in" ink, "one" part way, "place" grey.
- 9s: "Try it free today" all ink: every word is ink by 70% of its cue.
- One plate at a time, centred, in the paper colour with a soft shadow.
- Landscape: the plate 80px from the bottom.
- Feed and vertical: its bottom edge 35% up the frame.
