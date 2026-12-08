# deal-cta

The `deal-cta` recipe (`assets/recipes/deal-cta.html`, layout L9) on the Northwind demo screen, 5 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/deal-cta.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, mid-deal first and last:

```bash
uv run --project . python check_fixture.py deal-cta --format landscape,feed,vertical --at 0.4,3,0.4
uv run --project . python check_fixture.py deal-cta --format landscape,feed,vertical --at 3,4.6,0.4,1.1,3
```

The second run seeks away and back, through an earlier time mid-deal, the order a render worker may take.

Each format must print 0 changed pixels; the stills stay in `out/deal-cta/<format>/stills`.

Expect, in every format:

- 0.4s: the three tiles on their way in from below, turned, the first nearly landed.
- 3s: the tiles flat in their slots with no overshoot, each a window with its benefit in a title bar: the orders chart, the Average delivery card, the Top regions table; the "Try Northwind free" capsule under them.
- The "Northwind" mark chip top left and the "Example data" chip top right, clear of the tiles.
- The capsule clearly apart from the two-line caption pill under it: about 100px of ground between them in every format.
- Landscape: the big tile left, the small ones stacked right.
- Vertical: the big tile on top, the small ones side by side, the capsule under them.
- Feed: only tiles 1 and 2, side by side and large enough to read, the capsule under them.
