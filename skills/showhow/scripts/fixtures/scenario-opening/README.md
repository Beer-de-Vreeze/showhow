# scenario-opening

The opening and the recap of an explainer with a cast, as the split frame of `references/scenario.md`, "Opening and recap": a close-up of the office desk with a person, and the line on a paper panel.
`compositions/opening.html` (0 to 7s) has every problem on the desk at once (the screen unlocked, a note on it, loose papers) and a stranger who leans in and points at the screen.
`compositions/recap.html` (7 to 14s) is the same close-up with the screen locked, the desk clear, the drawer locked and the doer.
`index.html` lays both out per format and holds the two caption plates, so the cast checks each person against real captions.

From `skills/showhow/scripts`, check all three formats (each runs `hyperframes check` too):

```bash
uv run --project . python check_fixture.py scenario-opening --format landscape,vertical,square --at 6,0,13.5,6
```

Expect in the stills:

- 6s (the poster moment): the line "Your desk tells strangers more than you think" with "strangers" underlined in the accent colour; the stranger leaning towards the monitor, one arm out, the pointing hand just short of the screen, brows up; the monitor whole, the note on its corner, loose papers on the desk; no caption.
- 0s: the same picture already complete (panel, line, desk, person), before the lean and the underline: nothing fades in.
- 13.5s: the line "A clear desk tells strangers nothing" with "nothing" underlined; the doer smiling behind the desk; the screen on its lock screen, a padlock on the drawer, no note and no papers.
- Landscape: the panel on the left with an ink edge, the close-up on the right, the monitor clear of the edge.
- Vertical: the panel on top down to 840px, the line inside the safe zone, the close-up filling the frame below it.
- Square: the panel on top down to 300px, the close-up below, the person's feet above the caption band.
- In no format a sliver of the clock or the window, and the last still matches the first: 0 changed pixels.

Before a release, and after changing the cast, the kit or the HyperFrames pin, render the first half second of every format too:

```bash
uv run --project . python check_fixture.py scenario-opening --format landscape,vertical,square --render --at 6,6
```
