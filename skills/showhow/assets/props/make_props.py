"""Draw the office prop library next to this file and the office set in ../sets/office (CC0), through scripts/prop.py.
Re-run after editing a drawing; never edit a prop SVG by hand.

    python skills/showhow/assets/props/make_props.py

Everything is drawn front-facing in set pixels (the office set is 1920x1080) with flat fills from the theme tokens and
tints of them, an ink outline like the Geometric people (person.py), and a soft contact shadow under each prop, so the set
wears the brand kit it is staged with. Add a prop by adding a function to PROPS and its slot to SLOTS.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import prop  # noqa: E402
from person import CC0, n, nf, st  # noqa: E402

W = 5  # the outline, as on the geo people
SOURCE = "showhow office set (assets/props/make_props.py)"


def mix(a: str, pct: int, b: str) -> str:
    """A tint: pct% of theme token a into token b."""
    return f"color-mix(in srgb, var(--{a}) {pct}%, var(--{b}))"


P, I, A = "var(--paper)", "var(--ink)", "var(--accent)"
WOOD, WOOD_LIGHT, WOOD_DARK, WOOD_SHADE = mix("muted", 42, "paper"), mix("muted", 24, "paper"), mix("muted", 62, "paper"), mix("muted", 70, "ink")
TINT, TINT_LIGHT, TINT_DEEP = mix("accent", 34, "paper"), mix("accent", 16, "paper"), mix("accent", 60, "paper")
DARK = mix("ink", 88, "muted")


def rect(x, y, w, h, style, rx=0, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{f" rx={chr(34)}{n(rx)}{chr(34)}" if rx else ""} {style}{extra}/>'


def ellipse(cx, cy, rx, ry, style, extra=""):
    return f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" {style}{extra}/>'


def path(d, style, extra=""):
    return f'<path d="{d}" {style}{extra}/>'


def shadow(cx, cy, rx, ry=None):
    """The soft contact shadow: three stacked ink ellipses, the widest faintest, so the edge fades instead of cutting."""
    ry = ry or rx * 0.09
    return '<g id="shadow">' + "".join(ellipse(cx, cy, rx * k, ry * k, nf(I), f' opacity="{o}"') for k, o in ((1.0, 0.06), (0.8, 0.07), (0.58, 0.09))) + "</g>"


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n'


# ---- the desk: its top is the set's desk surface ------------------------------------------------------------------
DESK_W, DESK_H = 820, 300  # outer width, feet to top of the surface band
SURFACE = 26  # the band of desk top seen from a little above; props rest on it


def desk():
    x0, x1, top, feet = 20, 20 + DESK_W, 10, 10 + DESK_H
    edge = top + SURFACE  # the front edge of the top
    ped_x = x1 - 270  # the drawer pedestal on the right
    out = [shadow((x0 + x1) / 2, feet, DESK_W / 2, 16)]  # as wide as the desk, inside the viewBox
    out.append('<g id="state-default">')
    # the modesty panel at the back of the knee space, in shade, and the left leg panel
    out.append(rect(x0 + 40, edge + 30, ped_x - x0 - 40, 150, st(WOOD_DARK, W)))
    out.append(rect(x0 + 40, edge + 30, ped_x - x0 - 40, 26, nf(WOOD_SHADE), extra=' opacity="0.35"'))
    out.append(rect(x0 + 14, edge + 20, 40, feet - edge - 20, st(WOOD, W), 4))
    out.append(rect(x0 + 40, edge + 20, 10, feet - edge - 24, nf(WOOD_SHADE), extra=' opacity="0.25"'))
    # the pedestal: a body, three drawer fronts with handles, a lock on the top one, a plinth
    out.append(rect(ped_x, edge + 18, x1 - 14 - ped_x, feet - edge - 18, st(WOOD, W), 4))
    dh = (feet - edge - 18 - 34) / 3
    for i in range(3):
        y = edge + 26 + i * dh
        out.append(rect(ped_x + 14, y, x1 - 42 - ped_x, dh - 10, st(WOOD_LIGHT, W * 0.8), 6))
        out.append(rect(ped_x + 14, y + dh - 22, x1 - 42 - ped_x, 12, nf(WOOD), extra=' opacity="0.6"'))
        out.append(rect((ped_x + x1 - 14) / 2 - 34, y + 16, 68, 12, st(WOOD_SHADE, W * 0.6), 6))
    out.append(ellipse(x1 - 52, edge + 40, 7, 7, nf(WOOD_SHADE)) + rect(x1 - 54, edge + 42, 4, 10, nf(WOOD_SHADE)))
    out.append(rect(ped_x + 6, feet - 14, x1 - 26 - ped_x, 14, nf(WOOD_SHADE), 3))
    out.append(rect(x0 + 18, feet - 12, 32, 12, nf(WOOD_SHADE), 3))
    # the top: the surface band, its front edge, a shadow it throws on what is under it, a highlight along the edge
    out.append(rect(x0 + 50, edge + 18, x1 - x0 - 100, 14, nf(WOOD_SHADE), extra=' opacity="0.3"'))
    out.append(path(f"M{x0 + 14} {edge} L{x0 + 34} {top} H{x1 - 34} L{x1 - 14} {edge} z", st(WOOD_LIGHT, W)))
    out.append(rect(x0, edge, x1 - x0, 30, st(WOOD, W), 6))
    out.append(rect(x0 + 10, edge + 6, x1 - x0 - 20, 6, nf(WOOD_LIGHT), 3))
    out.append("</g>")
    return svg(x1 + 20, feet + 24, "\n".join(out)), {"states": ["default"], "anchors": {"rest": [(x0 + x1) / 2, feet]}}


# ---- the monitor: unlocked shows a working desktop, locked a lock screen --------------------------------------------
def monitor():
    w, h = 380, 312
    bx0, bx1, by0, by1 = 14, w - 14, 12, 232  # the bezel
    sx0, sx1, sy0, sy1 = bx0 + 16, bx1 - 16, by0 + 16, by1 - 30  # the screen
    sw, sh = sx1 - sx0, sy1 - sy0
    cx, base = w / 2, 292
    out = [shadow(cx, base, 150, 14)]
    # the stand and the bezel, shared by both states
    out.append(path(f"M{cx - 26} {by1 - 4} L{cx - 32} {base - 16} H{cx + 32} L{cx + 26} {by1 - 4} z", st(DARK, W)))
    out.append(rect(cx - 30, by1 + 4, 60, 10, nf(I), extra=' opacity="0.35"'))
    out.append(path(f"M{cx - 96} {base} Q{cx - 92} {base - 18} {cx - 60} {base - 20} H{cx + 60} Q{cx + 92} {base - 18} {cx + 96} {base} z", st(DARK, W)))
    out.append(rect(bx0, by0, bx1 - bx0, by1 - by0, st(DARK, W), 16))
    out.append(ellipse(cx, by1 - 15, 4, 4, nf(A)))
    # unlocked: a light desktop with an open window, lines of text, a small chart and a taskbar
    u = [rect(sx0, sy0, sw, sh, nf(TINT_LIGHT), 6),
         rect(sx0, sy1 - 20, sw, 20, nf(TINT), 0),
         *(rect(sx0 + 10 + i * 26, sy1 - 15, 16, 10, nf(P if i else A), 3) for i in range(4)),
         rect(sx0 + 22, sy0 + 16, sw - 120, sh - 52, nf(P), 6),
         rect(sx0 + 22, sy0 + 16, sw - 120, 18, nf(A), 6),
         rect(sx0 + 22, sy0 + 28, sw - 120, 6, nf(A)),
         *(rect(sx0 + 36, sy0 + 48 + i * 16, (sw - 160) * k, 7, nf(mix("muted", 45, "paper")), 3) for i, k in enumerate((0.9, 0.7, 0.82, 0.5))),
         rect(sx1 - 86, sy0 + 16, 66, 58, nf(P), 6),
         *(rect(sx1 - 76 + i * 17, sy0 + 64 - hh, 11, hh, nf(TINT_DEEP if i != 2 else A), 2) for i, hh in enumerate((18, 30, 40))),
         rect(sx1 - 86, sy0 + 84, 66, 40, nf(P), 6),
         ellipse(sx1 - 70, sy0 + 104, 9, 9, nf(TINT_DEEP)),
         rect(sx1 - 56, sy0 + 100, 28, 7, nf(mix("muted", 45, "paper")), 3)]
    out.append('<g id="state-unlocked">' + "".join(u) + "</g>")
    # locked: a deep screen with a glow, a padlock and a password field
    lx, ly = cx, sy0 + 62
    bg = mix("accent", 45, "ink")
    lk = [rect(sx0, sy0, sw, sh, nf(bg), 6),
          ellipse(lx, ly + 6, 70, 52, nf(mix("accent", 70, "ink"))),
          rect(lx - 22, ly - 32, 44, 50, nf(P), 22),
          rect(lx - 12, ly - 22, 24, 40, nf(mix("accent", 70, "ink")), 12),
          rect(lx - 32, ly - 6, 64, 48, nf(P), 9),
          rect(lx - 32, ly + 30, 64, 12, nf(mix("muted", 25, "paper")), 6),
          ellipse(lx, ly + 12, 7, 7, nf(bg)), rect(lx - 3, ly + 14, 6, 14, nf(bg), 2),
          rect(lx - 70, sy1 - 40, 140, 24, nf(mix("accent", 30, "ink")), 12),
          *(ellipse(lx - 45 + i * 18, sy1 - 28, 4.5, 4.5, nf(P)) for i in range(6))]
    out.append('<g id="state-locked" opacity="0">' + "".join(lk) + "</g>")
    # the glass: one soft diagonal sheen over either state
    out.append(path(f"M{sx1 - 120} {sy0} H{sx1 - 70} L{sx1 - 150} {sy1} H{sx1 - 200} z", nf(P), ' opacity="0.12"'))
    return svg(w, base + 18, "\n".join(out)), {"states": ["unlocked", "locked"], "anchors": {"rest": [cx, base]}}


# ---- the sticky note: a square note propped on the desk, something written on it ----------------------------------
def sticky_note():
    w, h, s = 120, 128, 84
    x, y = (w - s) / 2, 20
    out = [shadow(w / 2, h - 12, 46, 6), '<g id="state-default">', f'<g transform="rotate(-7 {n(w / 2)} {n(y + s)})">']
    out.append(path(f"M{x} {y} H{x + s} V{y + s - 18} L{x + s - 18} {y + s} H{x} z", st(TINT, W * 0.8)))
    out.append(rect(x + 3, y + 3, s - 6, 16, nf(TINT_DEEP), extra=' opacity="0.55"'))
    out.append(path(f"M{x + s} {y + s - 18} L{x + s - 18} {y + s} V{y + s - 18} z", st(TINT_LIGHT, W * 0.6)))  # a dog-ear
    for i, k in enumerate((0.72, 0.55, 0.64)):
        out.append(rect(x + 12, y + 30 + i * 14, (s - 24) * k, 6, nf(mix("ink", 80, "accent")), 3))
    out.append("</g></g>")
    return svg(w, h, "\n".join(out)), {"states": ["default"], "anchors": {"rest": [w / 2, h - 12], "hold": [w / 2, y + 10]}}


PROPS = {"desk": desk, "monitor": monitor, "sticky-note": sticky_note}

# ---- the office set: back wall and floor behind, a plant in front; slots in set pixels ------------------------------
SW, SH = 1920, 1080
SEAM, FLOOR = 840, 968  # where wall meets floor; the floor line the desk stands on
DESK_X = 1120  # the desk's centre
DESK_TOP = FLOOR - DESK_H + SURFACE * 0.55  # a prop rests a little behind the front edge of the desk top
SLOTS = {"desk": [DESK_X, FLOOR], "desk-left": [DESK_X - 260, DESK_TOP], "desk-centre": [DESK_X - 20, DESK_TOP],
         "desk-right": [DESK_X + 250, DESK_TOP]}


def leaf(x, y, length, angle, fill, vein):
    """One leaf from (x, y) along angle (degrees, 0 is right), with a darker midrib."""
    L = length
    return (f'<g transform="translate({n(x)} {n(y)}) rotate({n(angle)})">'
            + path(f"M0 0 C{n(L * 0.25)} {n(-L * 0.22)} {n(L * 0.75)} {n(-L * 0.2)} {n(L)} 0 C{n(L * 0.75)} {n(L * 0.2)} {n(L * 0.25)} {n(L * 0.22)} 0 0 z", st(fill, W))
            + path(f"M{n(L * 0.08)} -1.5 Q{n(L * 0.5)} {n(-L * 0.03)} {n(L * 0.9)} 0 Q{n(L * 0.5)} {n(L * 0.03)} {n(L * 0.08)} 1.5 z", nf(vein))
            + "</g>")


def office():
    wall, wall_low, floor = mix("muted", 12, "paper"), mix("muted", 22, "paper"), mix("muted", 52, "paper")
    b = [rect(0, 0, SW, SEAM, nf(wall)),
         rect(0, 268, SW, 10, nf(wall_low)),
         rect(0, 600, SW, SEAM - 600, nf(wall_low)),
         rect(0, 600, SW, 14, nf(mix("muted", 34, "paper"))),
         rect(0, SEAM - 26, SW, 26, nf(mix("muted", 48, "paper"))),
         rect(0, SEAM, SW, SH - SEAM, nf(floor)),
         rect(0, SEAM, SW, 34, nf(mix("muted", 55, "paper")), extra=' opacity="0.6"'),
         # floorboards: lighter bands, wider as they come forward
         *(rect(0, y, SW, h, nf(mix("muted", 40, "paper")), extra=' opacity="0.7"') for y, h in ((892, 8), (944, 10), (1010, 12))),
         # a rug under the desk, in a tint of the accent
         path(f"M{DESK_X - 560} {FLOOR - 50} H{DESK_X + 540} L{DESK_X + 640} {FLOOR + 90} H{DESK_X - 660} z", st(TINT, W)),
         path(f"M{DESK_X - 530} {FLOOR - 36} H{DESK_X + 512} L{DESK_X + 594} {FLOOR + 76} H{DESK_X - 612} z", nf(TINT_LIGHT))]
    # the window: sky, a distant skyline, a sheen, mullions and a sill
    wx0, wy0, wx1, wy1 = 150, 140, 610, 540
    b += [rect(wx0, wy0, wx1 - wx0, wy1 - wy0, st(P, W), 6),
          rect(wx0 + 18, wy0 + 18, wx1 - wx0 - 36, wy1 - wy0 - 36, nf(mix("accent", 26, "paper")))]
    bx = wx0 + 24
    for bw, bh in ((56, 120), (76, 190), (48, 90), (84, 150), (64, 230), (40, 110)):  # fits inside the glass
        b.append(rect(bx, wy1 - 18 - bh, bw, bh, nf(mix("accent", 44, "paper"))))
        b += [rect(bx + 12, wy1 - bh + 2 + k * 28, bw - 24, 8, nf(mix("accent", 26, "paper")), extra=' opacity="0.8"') for k in range(max(1, bh // 40))]
        bx += bw + 8
    b += [path(f"M{wx0 + 60} {wy1 - 18} L{wx0 + 220} {wy0 + 18} H{wx0 + 290} L{wx0 + 130} {wy1 - 18} z", nf(P), ' opacity="0.22"'),
          rect((wx0 + wx1) / 2 - 9, wy0 + 10, 18, wy1 - wy0 - 20, st(P, W * 0.6)),
          rect(wx0 + 10, (wy0 + wy1) / 2 - 9, wx1 - wx0 - 20, 18, st(P, W * 0.6)),
          rect(wx0 - 26, wy1 - 6, wx1 - wx0 + 52, 26, st(P, W), 4),
          rect(wx0 - 18, wy1 + 20, wx1 - wx0 + 36, 10, nf(I), extra=' opacity="0.08"')]
    # a wall clock
    cx, cy = 1000, 230
    b += [ellipse(cx + 6, cy + 8, 66, 66, nf(I), ' opacity="0.07"'), ellipse(cx, cy, 64, 64, st(DARK, W)), ellipse(cx, cy, 50, 50, nf(P)),
          *(f'<g transform="rotate({k * 30} {cx} {cy})">' + rect(cx - 2.5, cy - 46, 5, 10 if k % 3 else 14, nf(I)) + "</g>" for k in range(12)),
          f'<g transform="rotate(-50 {cx} {cy})">' + rect(cx - 4, cy - 30, 8, 34, nf(I), 4) + "</g>",
          f'<g transform="rotate(75 {cx} {cy})">' + rect(cx - 3, cy - 42, 6, 46, nf(I), 3) + "</g>",
          ellipse(cx, cy, 8, 8, nf(A))]
    # a pinboard with notes and a chart
    px0, py0, px1, py1 = 1500, 200, 1800, 460
    b += [rect(px0 + 8, py0 + 10, px1 - px0, py1 - py0, nf(I), extra=' opacity="0.07"'),
          rect(px0, py0, px1 - px0, py1 - py0, st(WOOD_DARK, W), 6), rect(px0 + 16, py0 + 16, px1 - px0 - 32, py1 - py0 - 32, nf(WOOD_LIGHT), 3)]
    for x, y, w, h, fill, rot in ((1532, 236, 100, 76, P, -4), (1652, 228, 110, 120, P, 3), (1540, 340, 80, 80, TINT, 5), (1640, 372, 120, 62, TINT_LIGHT, -3)):
        b.append(f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})">' + rect(x, y, w, h, st(fill, W * 0.6), 3)
                 + "".join(rect(x + 12, y + 18 + k * 14, (w - 24) * (0.9 - 0.2 * k), 6, nf(mix("muted", 40, "paper")), 3) for k in range(min(3, int(h // 28))))
                 + ellipse(x + w / 2, y + 6, 7, 7, nf(A)) + "</g>")
    # front: a tall plant in a pot at the bottom right, cut by the frame, in front of everything
    pot = mix("muted", 70, "ink")
    f = [ellipse(1790, 1076, 150, 14, nf(I), ' opacity="0.12"')]
    for x, y, L, ang, fill in ((1790, 900, 250, -150, mix("accent", 82, "ink")), (1790, 900, 300, -118, mix("accent", 70, "ink")),
                               (1800, 900, 280, -86, mix("accent", 82, "ink")), (1800, 900, 230, -58, mix("accent", 64, "paper")),
                               (1780, 905, 210, -172, mix("accent", 64, "paper")), (1800, 905, 250, -28, mix("accent", 70, "ink")),
                               (1790, 900, 200, -104, mix("accent", 55, "paper"))):
        f.append(leaf(x, y, L, ang, fill, mix("accent", 40, "ink")))
    f += [path("M1676 896 H1924 L1900 1080 H1700 z", st(pot, W)), rect(1664, 884, 272, 34, st(mix("muted", 55, "ink"), W), 8),
          path("M1700 930 H1760 L1748 1080 H1716 z", nf(P), ' opacity="0.1"')]
    body = f'<g id="back">\n{"".join(b)}\n</g>\n<g id="front">\n{"".join(f)}\n</g>'
    return svg(SW, SH, body)


def build_all(props_dir: Path = HERE, sets_dir: Path = HERE.parent / "sets") -> list[Path]:
    out = []
    for name, draw in PROPS.items():
        drawing, meta = draw()
        out.append(prop.write(props_dir, name, drawing, {**meta, "source": SOURCE, "licence": CC0}))
    out.append(prop.write_set(sets_dir, "office", office(), {"props": list(PROPS), "slots": SLOTS, "source": SOURCE, "licence": CC0}))
    return out


if __name__ == "__main__":
    for d in build_all():
        print("wrote", d)
