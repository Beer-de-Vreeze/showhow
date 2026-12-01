# cast-demo

A 6-second composition that uses every cast move: `hopIn`, `wave`, `wiggle`, `hop`, `hopOut` and `peek`, on showhow's `bear` mascot from the starter cast.
Render it after changing `assets/kit/showhow-cast.js` or `scripts/cast.py`, and look at the frames.

From `skills/showhow/scripts` (it stages the copy and runs `cast.py inject`):

```bash
uv run --project . python check_fixture.py cast-demo --at 1.2,3.2,4.2,1.2
```

Expect in the stills:

- 1.2s: the bear under the title with his right arm raised mid-wave.
- 3.2s: the bear off the ground in a hop.
- 4.2s: the bear still standing, and a second bear peeking up from the bottom right.
- The last still matches the first: 0 changed pixels.
