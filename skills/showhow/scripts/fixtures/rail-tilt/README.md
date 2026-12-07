# rail-tilt

The `rail-tilt` recipe (`assets/recipes/rail-tilt.html`, layout L8, the mirrored rail-window) on the Northwind demo screen, 10 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/rail-tilt.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py rail-tilt --format landscape,feed,vertical --at 1,3,8,1
```

Each format must print 0 changed pixels; the stills stay in `out/rail-tilt/<format>/stills`.
`test_recipes.py` checks the keys against the promo tilt rule (promo.md, "Motion and layout"): settled from the recipe's `READ` time (2s) on.

Expect, in every format:

- 1s: the page tilted about 12 degrees, mid-move from the overview towards the Average delivery card.
- 3s: the page nearly flat, pushed in about 2x on the Average delivery card, the rest dimmed; "2.4 days" in the accent.
- 8s: flat on the North Coast row of Top regions, dimmed around it; "312" in ink under "2.4 days".
- The screen fills the frame and runs off its edges; no window, no frame around it.
- The two-line caption pill floats over the screen, clear of the rail and the dimmed region.
- The "Northwind" mark chip top left and the "Example data" chip top right.
- Landscape: the rail on the left on the paper scrim, the page leaning in from the right.
- Feed and vertical: the title and figures across the top on the scrim, the focus under them, above the caption pill.
