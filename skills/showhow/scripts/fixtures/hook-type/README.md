# hook-type

The `hook-type` recipe (`assets/recipes/hook-type.html`, layout L6), 3.4 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/hook-type.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py hook-type --format landscape,feed,vertical --at 2,1,3.2,2
```

Each format must print 0 changed pixels; the stills stay in `out/hook-type/<format>/stills`.

Expect, in every format:

- 1s: line 1 in, "before" in the accent, the next word still coming into focus.
- 2s: both lines in, "before" underlined in the accent.
- 3.2s: the type zooming through, larger and blurred.
- Landscape: two centred lines. Feed and vertical: three lines centred above the caption band, clear of the mark chip.
