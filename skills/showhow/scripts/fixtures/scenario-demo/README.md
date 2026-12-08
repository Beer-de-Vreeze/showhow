# scenario-demo

A 12-second composition on the `office` set with all 12 props of the library in their slots, each switching through its states with `kit.state`.
`compositions/demo.html` holds the set's back layer, the desk, the monitor (locking at 6s) and the sticky note; `compositions/office-props.html`, over it, holds the other nine props and the set's front layer.
Render it after changing `assets/props/make_props.py`, the committed props or set, `scripts/prop.py` or `kit.state`, and look at the frames.

From `skills/showhow/scripts` (it stages the copy and runs `prop.py inject`):

```bash
uv run --project . python check_fixture.py scenario-demo --at 3,10,3
```

Add `7` (`--at 3,7,10,3`) to see the drawer's middle state.

Expect in the stills:

- 3s: the office set (door, window, clock, pinboard, low cabinet, rug, plant in front) with the door open onto a corridor, the whiteboard written on, a page left in the printer, the shredder bin under the desk, the top desk drawer pulled open, the laptop open, the phone, loose papers, the badge, the monitor on a light desktop and the sticky note.
- 7s: the door shut, the whiteboard wiped, the printer empty, the drawer shut, the laptop shut, the papers stacked and clipped, the monitor locked.
- 10s: the same, with a padlock through the drawer's handle and the key turned in its lock.
- Every prop filled in theme colours with a soft shadow under it, no bare outlines.
- The last still matches the first: 0 changed pixels.
