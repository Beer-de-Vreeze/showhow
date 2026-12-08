# scenario-demo

The first scene (0 to 12s) is on the `office` set: the desk, the monitor and the sticky note in their slots, and the monitor locking at 6s with `kit.state`.
Render it after changing `assets/props/make_props.py`, the committed props or set, `scripts/prop.py` or `kit.state`, and look at the frames.

A second scene from 12s to 20s (`compositions/carry.html`) puts a `person` on the desk's left: they reach for the sticky note at 13.4s, carry it along the desk to the right slot from 14.2s to 16.2s with `carry`, and let go.
The person is 600px tall (the desk is 290px, the monitor 280px), feet on the rug.

From `skills/showhow/scripts` (it stages the copy and runs `prop.py inject`; add times to see the carry, as in `--at 3,13.8,15.2,17.5,3`):

```bash
uv run --project . python check_fixture.py scenario-demo --at 3,10,3
```

Expect in the stills:

- 3s: the office set (window, clock, pinboard, rug, plant in front), the desk, the monitor on a light desktop, the sticky note propped on the desk's right.
- 10s: the same, with the monitor's screen locked: a padlock and a password field on a deep screen.
- Every prop filled in theme colours with a soft shadow under it, no bare outlines.
- The last still matches the first: 0 changed pixels.
- 15.2s (mid-carry): the note is in the person's hand, held out over the desk, tilted as it moves.
- 17.5s: the person stands at the desk's right with the note resting on its slot and the arm lowered.
