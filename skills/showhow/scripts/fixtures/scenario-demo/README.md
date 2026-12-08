# scenario-demo

A 12-second composition on the `office` set: the desk, the monitor and the sticky note in their slots, and the monitor locking at 6s with `kit.state`.
Render it after changing `assets/props/make_props.py`, the committed props or set, `scripts/prop.py` or `kit.state`, and look at the frames.

From `skills/showhow/scripts` (it stages the copy and runs `prop.py inject`):

```bash
uv run --project . python check_fixture.py scenario-demo --at 3,10,3
```

Expect in the stills:

- 3s: the office set (window, clock, pinboard, rug, plant in front), the desk, the monitor on a light desktop, the sticky note propped on the desk's right.
- 10s: the same, with the monitor's screen locked: a padlock and a password field on a deep screen.
- Every prop filled in theme colours with a soft shadow under it, no bare outlines.
- The last still matches the first: 0 changed pixels.
