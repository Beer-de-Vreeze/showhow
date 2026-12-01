# cast-demo

An 8-second composition that uses the cast moves on three starters: the `bear` hops in, waves, blinks, points, talks and hops out; the `owl` peeks from the bottom-right corner; the `developer` hangs in from the top, then pops in frowning and idles.
The caption is marked `data-keep-clear`, so a move that rested a character over it would fail the render.
Render it after changing `assets/kit/showhow-cast.js`, the starter kits or `scripts/cast.py`, and look at the frames.

From `skills/showhow/scripts` (it stages the copy and runs `cast.py inject`):

```bash
uv run --project . python check_fixture.py cast-demo --at 0.75,1.2,2.9,4.2,6.6,0.75
```

Expect in the stills:

- 0.75s: the bear standing under the title after its hop in from the left.
- 1.2s: the bear's right arm raised mid-wave, mouth open.
- 2.9s: the bear's left arm raised toward the "Point here" chip; the owl's head and both eyes in the bottom-right corner, leaning in.
- 4.2s: the developer's head upside down at the top edge, near the left.
- 6.6s: the developer standing at the left, frowning, one arm out.
- The last still matches the first: 0 changed pixels.
