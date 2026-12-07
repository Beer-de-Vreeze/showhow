# custom-helix

An 8-second `scene3d` of `kind: "custom"`: `helix.js`, a one-off module in the composition folder, builds a DNA double helix of 2 turns with 10 base pairs each on the shared scaffold (`references/3d-scenes.md`, "Custom").
The strands draw on from 0.3s to 2.9s, each base pair grows from its strands to the axis once they pass it, and the coil turns about its axis.

From `skills/showhow/scripts`:

```bash
uv run --project . python check_fixture.py custom-helix --at 3,1.5,6,3
```

It copies the fixture to `out/custom-helix/composition`, stages it, diffs the first and last still (0 changed pixels, or it exits 1) and keeps the stills in `out/custom-helix/stills`.

Expect toon-shaded strands with ink outlines, accent base pairs, beads at every strand end (no open tube end), and the "Backbone" and "Base pair" plates clear of the helix.
