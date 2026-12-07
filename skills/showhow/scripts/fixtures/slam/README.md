# slam

The `slam` recipe (`assets/recipes/slam.html`, layout L3) on the Northwind demo screen, 6 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/slam.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py slam --format landscape,feed,vertical --at 4,2.2,2.9,4
uv run --project . python check_fixture.py slam --format landscape,feed,vertical --at 2.4,2.6,2.4
```

The second pair seeks back across the camera creep while the zoomed page shows; it caught page-camera raster state left over from the frame before (1104 changed pixels in landscape).

Each format must print 0 changed pixels; the stills stay in `out/slam/<format>/stills`.

Expect, in every format:

- 2.2s: the camera pushed in on the Average delivery card, sharp, the rest of the page dimmed.
- 2.9s: just after the impact at 2.8s: the near-black scrim with the dimmed page faintly visible through it, "2.4" in off-white with "days" in the accent and "average delivery time" under it, an accent ring pulsing out from the number.
- 4s: the figure and its sub-label at rest on the scrim; the "Northwind" mark chip and the "Example data" chip still on top.
- The screen fills the frame in every format with no page edge or empty band; on feed and vertical the figure and its sub-label sit above the two-line caption pill.
