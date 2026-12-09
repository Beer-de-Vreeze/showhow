# scenario-demo

The first scene (0 to 12s) is on the `office` set with all 12 props of the library in their slots, each switching through its states with `kit.state`.
`compositions/demo.html` holds the set's back layer, the desk, the monitor (locking at 6s) and the sticky note; `compositions/office-props.html`, over it, holds the other nine props and the set's front layer.
Render it after changing `assets/props/make_props.py`, the committed props or set, `scripts/prop.py` or `kit.state`, and look at the frames.

A second scene from 12s to 20s (`compositions/carry.html`) puts a `person` on the desk's left: they reach for the sticky note at 13.4s, carry it along the desk to the right slot from 14.2s to 16.2s with `carry`, and let go.
The person is 600px tall (the desk is 290px, the monitor 280px), feet on the rug.

From `skills/showhow/scripts` (it stages the copy and runs `prop.py inject`; add times to see the carry, as in `--at 3,13.8,15.2,17.5,3`):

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
- 15.2s (mid-carry): the note is in the person's hand, held out over the desk, tilted as it moves.
- 17.5s: the person stands at the desk's right with the note resting on its slot and the arm lowered.

Then one scenario point, the worked example of `references/scenario.md`: a wrong beat from 20s to 29s (`compositions/wrong.html`) and a right beat from 29s to 38s (`compositions/right.html`), each on its own copy of the set, so the right beat starts from the reset set.
`index.html` lays both out per format around the note and the doer (and fits the library scenes above to the narrow frames); `index.motion.json` fails `hyperframes check` in any format where the note leaves the frame, and the people are made with `inFrame: true`.
Check all three formats (each runs `hyperframes check` too):

```bash
uv run --project . python check_fixture.py scenario-demo --format landscape,vertical,square --at 28.2,21.65,22.5,23.3,26.7,27.4,31.9,33,36,28.2
```

- 21.65s: under a "Wrong" label with a cross, the doer has walked in from the right and winds up for the take: the head turned a little the wrong way, the arm swung back.
- 22.5s: the arm up at the monitor with the note in a gripping hand, the doer stepping in behind the desk; the screen shows the unlocked desktop.
- 23.3s: the note stuck on the monitor's corner (the `monitor-corner` slot), the doer's hand open again and the arm settling down.
- 26.7s: the doer has gone; the librarian leans in and points at the note, the pointing hand just beside it, surprised: brows raised in arches, eyes wide inside the glasses, mouth open; the label's second line reads "Anyone walking past can read it".
- 27.4s: mid push-in; 28.2s: the push-in held, close on the note and the librarian's face, the label untouched and clear of both.
- 31.9s: under a "Right" label with a tick, back at the wide framing, the doer carries the note off the screen in a gripping hand towards the open drawer, stepping out beside the desk.
- 33s: the arm lowers and the note drops behind the drawer's front.
- 36s: the drawer shut with a padlock, the screen locked, the doer smiling beside the desk.
- In vertical the label sits at the top of the safe zone (from 288px down, 120px to 888px across) and overlaps the top of the set (from 300px), over the wall, clear of the people; in every format the note and the doer are whole in the frame, and square pushes in less than the others.

Before a release, and after changing the cast, the kit, a scene's layout or the HyperFrames pin, render the first half second of every format too (about 20s a format, too slow for CI):

```bash
uv run --project . python check_fixture.py scenario-demo --format landscape,vertical,square --render --at 28.2,28.2
```

Run `safe-zone-render` too (its README has the command): it covers the kit's safe-zone check on a root the render still has in page flow.

Every scene here builds inside `document.fonts.ready` (`step-3-compose.md`): a synchronous build measures its set where the render does not lay it out, and threw in the render on this fixture.
`render.py` fails, naming the scene, when a scene script throws in the render, synchronously or inside `fonts.ready`.

A full render of the fixture fails G-still on 0 to 20s (the catalogue scenes `demo`, `office-props` and `carry`), and that is expected: those scenes switch prop states and hold them, with nothing else moving.
G-still is a gate for a video, not for this catalogue; the scenario beats from 20s move throughout.
