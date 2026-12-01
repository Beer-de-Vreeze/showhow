# cast-demo

A 6-second composition that uses every cast move: `hopIn`, `wave`, `wiggle`, `hop`, `hopOut` and `peek`, on the fixture's own kit in `cast/beertje/`.
Render it after changing `assets/kit/showhow-cast.js` or `scripts/cast.py`, and look at the frames.

From `skills/showhow/scripts` (it stages the copy and runs `cast.py inject` with the fixture's `cast/` folder):

```bash
uv run --project . python check_fixture.py cast-demo --at 1.2,3.2,4.2,1.2
```

Expect in the stills:

- 1.2s: Beertje under the title with his right arm raised mid-wave.
- 3.2s: Beertje off the ground in a hop.
- 4.2s: Beertje still standing, and a second Beertje peeking up from the bottom right.
- The last still matches the first: 0 changed pixels.
