# rail-window

The `rail-window` recipe (`assets/recipes/rail-window.html`, layout L8) on the Northwind demo screen, 10 seconds, with the mark chip and grain from `index.html`.
`check_fixture.py` copies the recipe to `compositions/rail-window.html`, the same step the agent takes.

From `skills/showhow/scripts`, check it in all three formats, the first and last time twice:

```bash
uv run --project . python check_fixture.py rail-window --format landscape,feed,vertical --at 3,8,3
```

Each format must print 0 changed pixels; the stills stay in `out/rail-window/<format>/stills`.

Expect, in every format:

- 3s: the camera pushed in about 2x on the Orders card, sharp, the rest of the page dimmed; "1,240" in the accent under the title.
- 8s: the camera on the Average delivery card, dimmed around it; "2.4 days" in ink under "1,240".
- The screen fills the frame and runs off its edges; no window, no frame around it.
- The two-line caption pill floats over the screen, clear of the rail and the dimmed card.
- The "Northwind" mark chip top left and the "Example data" chip top right.
- Landscape: the rail on the right on the paper scrim.
- Feed and vertical: the rail across the top on the scrim, figures side by side, the card under it, above the caption pill.
