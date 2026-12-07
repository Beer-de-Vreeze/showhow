# logo-wipe

The `logo-wipe` recipe (`assets/recipes/logo-wipe.html`, layout L10) with its placeholder Northwind wordmark (the mark is an `<img>` of an SVG with only a viewBox, the logo with no intrinsic size), 3 seconds, with grain from `index.html` and no mark chip (the end card shows the logo itself).
`check_fixture.py` copies the recipe to `compositions/logo-wipe.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, mid-wipe first and last:

```bash
uv run --project . python check_fixture.py logo-wipe --format landscape,feed,vertical --at 0.3,2.5,0.3
```

Each format must print 0 changed pixels; the stills stay in `out/logo-wipe/<format>/stills`.

Expect, in every format:

- 0.3s: the wordmark half unmasked, the accent bar on its leading edge.
- 2.5s: the whole wordmark, no bar, "northwind.example" and the note line under it, centred.
- Feed and vertical: the mark beside the whole word "Northwind" (a viewBox-only SVG that collapses or pushes the word out of the wipe is the bug this catches); the block centred above the caption band; the wordmark and the trademark note (wrapped on two lines) inside the 64px side margins.
