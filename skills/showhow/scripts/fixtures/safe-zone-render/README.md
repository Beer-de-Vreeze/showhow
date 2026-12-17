# safe-zone-render

Three short scenes (`a`, `b`, `c`) with one `data-keep-clear` label each, a caption plate as a child of `index.html`'s root, and the kit on that root as well as on every scene.
Scene `b` has a character and sits on its own track.
No rule in the fixture sizes or positions the root or the hosts, and it uses a system font, so `document.fonts.ready` is already resolved when each script runs.

It guards the kit's safe-zone check in the real render, where a root can still be in page flow while its script runs:

- `index.html`'s root is then as tall as every scene stacked, so its laid-out size is not the frame's (a square frame looked vertical, and every caption plate threw);
- a scene's host sits 8px (the body's margin) or a whole frame away from its content, so a label inside the zone measured outside it.

The kit measures such a root placed as the runtime places it (absolute, at the frame's corner, at the size in `data-width` and `data-height`).

From `skills/showhow/scripts` (about 20s a format on an idle machine, too slow for CI; `test_kit.mjs` has the fast case):

```bash
uv run --project . python check_fixture.py safe-zone-render --format landscape,vertical,square --render --at 1,3,1
```

Expect `hyperframes check passed` and 0 changed pixels in every format, and no `render failed` line.
Without the fix the vertical render fails naming `#cap` ("keep it within 64-1000px across and 808-3744px down") and `#lab-a` (at 112px across, 8px off).

Which hosts are still in page flow depends on the runtime's timing: with all three scenes on one track the unfixed kit passed this fixture, with `b` on its own track it failed.
Run it before a release and after changing the kit's measuring or the HyperFrames pin.
