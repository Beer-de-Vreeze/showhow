# lean-scroll

The `lean-scroll` recipe (`assets/recipes/lean-scroll.html`, layout L4) on the Northwind demo screen, 8 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/lean-scroll.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py lean-scroll --format landscape,feed,vertical --at 1,3,6,1
```

Each format must print 0 changed pixels; the stills stay in `out/lean-scroll/<format>/stills`.
`test_recipes.py` checks the keys against the promo tilt rule (promo.md, "Motion and layout"): settled from the recipe's `READ` time (5s) on.

Expect, in every format:

- 1s and 3s: the page leaning (about 24 then 18 degrees) and scrolling down; the title and its line on a paper ground with one soft radial light.
- 6s: the page flat; in landscape the whole page in view right of the title, below the chips; in feed and vertical the page fills its window.
- The "Northwind" mark chip top left and the "Example data" chip top right, clear of the page.
- Landscape: the copy on the left. Feed and vertical: the copy above the window, all above the caption band.
