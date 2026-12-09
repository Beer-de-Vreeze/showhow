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
    out.append(path(f"M{sx1 - 120} {sy0} H{sx1 - 70} L{sx1 - 150} {sy1} H{sx1 - 200} z", nf(P), extra=' opacity="0.12"'))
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


SILVER, SILVER_LIGHT, SILVER_DARK = mix("muted", 30, "paper"), mix("muted", 14, "paper"), mix("muted", 58, "paper")
TEXT = mix("muted", 45, "paper")  # grey lines of text, as on the monitor


def sheen(x0, y0, x1, y1, k=0.12):
    """One soft diagonal glass sheen across a screen, as on the monitor."""
    wd = (x1 - x0) * 0.16
    return path(f"M{n(x1 - wd * 3)} {n(y0)} H{n(x1 - wd * 2)} L{n(x1 - wd * 3.6)} {n(y1)} H{n(x1 - wd * 4.6)} z", nf(P), f' opacity="{k}"')


# ---- the laptop: open shows a screen and the keyboard deck, closed is the shut lid lying flat -------------------------
def laptop():
    w, base = 240, 184
    cx = w / 2
    sx0, sx1, sy0, sy1 = 36, 204, 30, 138  # the screen
    out = [shadow(cx, base, 112, 10)]
    o = [rect(24, 18, 192, 132, st(DARK, W), 10),
         rect(sx0, sy0, sx1 - sx0, sy1 - sy0, nf(TINT_LIGHT), 4),
         rect(sx0, sy0, sx1 - sx0, 16, nf(A), 4), rect(sx0, sy0 + 8, sx1 - sx0, 8, nf(A)),
         rect(sx0 + 10, sy0 + 26, 72, 70, nf(P), 5),
         *(rect(sx0 + 18, sy0 + 38 + i * 14, 56 * k, 6, nf(TEXT), 3) for i, k in enumerate((0.9, 0.6, 0.8, 0.5))),
         rect(sx0 + 90, sy0 + 26, 68, 70, nf(P), 5),
         ellipse(sx0 + 124, sy0 + 54, 18, 18, nf(TINT_DEEP)),
         path(f"M{sx0 + 124} {sy0 + 54} V{sy0 + 36} A18 18 0 0 1 {sx0 + 142} {sy0 + 54} z", nf(A)),
         ellipse(sx0 + 124, sy0 + 54, 8, 8, nf(P)),
         rect(sx0 + 104, sy0 + 80, 40, 6, nf(TEXT), 3),
         sheen(sx0, sy0, sx1, sy1),
         rect(30, 146, 180, 6, nf(I), extra=' opacity="0.3"'),  # the hinge's shade
         # the deck seen from a little above, its keyboard and trackpad, and the front lip
         path(f"M10 {base - 8} L26 150 H214 L230 {base - 8} z", st(SILVER, W)),
         path(f"M50 166 L58 155 H182 L190 166 z", nf(SILVER_DARK)),
         *(rect(58 - k * 4, 158 + k * 4, 124 + k * 8, 1.6, nf(SILVER_LIGHT)) for k in range(2)),
         rect(102, 168, 36, 6, nf(SILVER_DARK), 2),
         rect(8, base - 10, 224, 10, st(SILVER_DARK, W), 4)]
    out.append('<g id="state-open">' + "".join(o) + "</g>")
    # closed: the shut lid, seen from a little above, a mark on it and a highlight along its edge
    c = [path(f"M12 {base - 8} L30 {base - 30} H210 L228 {base - 8} z", st(SILVER_LIGHT, W)),
         ellipse(cx, base - 19, 10, 4.5, nf(A)),
         rect(40, base - 26, 110, 2.5, nf(P), extra=' opacity="0.8"'),
         rect(8, base - 10, 224, 10, st(SILVER, W), 4)]
    out.append('<g id="state-closed" opacity="0">' + "".join(c) + "</g>")
    return svg(w, base + 12, "\n".join(out)), {"states": ["open", "closed"], "anchors": {"rest": [cx, base], "hold": [cx, base - 6]}}


# ---- papers: loose sheets spread across the desk, or squared into a clipped stack -----------------------------------
def sheet(x, y, sw, sh, rot, head=False):
    """A sheet lying on the desk, seen from a little above: a flat parallelogram with lines of text."""
    lines = "".join(rect(x + 12 + k * 0.6, y + 6 + k * 6, (sw - 28) * (0.9 - 0.15 * (k % 3)), 2.6, nf(A if head and k == 0 else TEXT), 1.3)
                    for k in range(int((sh - 8) // 6)))
    return (f'<g transform="rotate({rot} {n(x + sw / 2)} {n(y + sh / 2)})">'
            + path(f"M{n(x + 6)} {n(y)} H{n(x + sw + 6)} L{n(x + sw)} {n(y + sh)} H{n(x)} z", st(P, W * 0.7)) + lines + "</g>")


def papers():
    w, base = 250, 70
    cx = w / 2
    out = [shadow(cx, base - 2, 114, 7)]
    loose = [sheet(8, 36, 104, 26, -7), sheet(126, 38, 110, 26, 6), sheet(66, 30, 112, 28, -2, head=True),
             # one sheet lifting off the pile, curled up at its front corner
             f'<g transform="rotate(-14 190 40)">' + path("M150 16 H226 L232 54 Q200 50 156 60 z", st(P, W * 0.7))
             + "".join(rect(162, 24 + k * 8, 50 - k * 6, 3, nf(TEXT), 1.5) for k in range(3)) + "</g>"]
    out.append('<g id="state-loose">' + "".join(loose) + "</g>")
    sx0, sx1 = cx - 64, cx + 64
    stack = [rect(sx0, base - 30, sx1 - sx0, 26, st(P, W * 0.8), 2),
             *(rect(sx0 + 3, base - 25 + k * 4.4, sx1 - sx0 - 6, 1.6, nf(SILVER)) for k in range(5)),
             path(f"M{sx0 + 8} {base - 48} H{sx1 + 8} L{sx1} {base - 30} H{sx0} z", st(P, W * 0.8)),
             rect(sx0 + 22, base - 44, 70, 3, nf(A), 1.5), rect(sx0 + 20, base - 38, 84, 2.6, nf(TEXT), 1.3),
             # a binder clip on the front edge
             path(f"M{cx - 16} {base - 62} H{cx - 11} L{cx - 17} {base - 40} H{cx - 22} z M{cx + 11} {base - 62} H{cx + 16} L{cx + 22} {base - 40} H{cx + 17} z", st(DARK, W * 0.4)),
             rect(cx - 20, base - 40, 40, 18, st(A, W * 0.7), 3), rect(cx - 16, base - 37, 32, 3, nf(P), extra=' opacity="0.5"')]
    out.append('<g id="state-stacked" opacity="0">' + "".join(stack) + "</g>")
    return svg(w, base + 8, "\n".join(out)), {"states": ["loose", "stacked"], "anchors": {"rest": [cx, base - 2], "hold": [cx, base - 30]}}


# ---- the drawer: the desk's top pedestal drawer, drawn over it; pulled out, shut, or shut with a padlock -------------
PED = 270  # the pedestal's width, as desk() draws it
# the top drawer's front in desk pixels (x, y, w, h), as desk() draws it, so the drawer covers it exactly in its slot
DRAWER = (20 + DESK_W - PED + 14, 10 + SURFACE + 26, PED - 42, (DESK_H - SURFACE - 52) / 3 - 10)


def drawer():
    fw, fh = DRAWER[2], DRAWER[3]
    m, top = 16, 10
    x0, y0, x1, y1 = m, top, m + fw, top + fh
    w, h, cx = fw + 2 * m, y1 + 46, m + fw / 2

    def front(a, b, c, d):
        hx = (a + c) / 2
        return (rect(a, b, c - a, d - b, st(WOOD_LIGHT, W * 0.8), 6) + rect(a, d - 12, c - a, 12, nf(WOOD), extra=' opacity="0.6"')
                + rect(hx - 34, b + 16, 68, 12, st(WOOD_SHADE, W * 0.6), 6))

    def lock(lx, ly):
        return ellipse(lx, ly, 7, 7, nf(WOOD_SHADE)) + rect(lx - 2, ly + 2, 4, 10, nf(WOOD_SHADE))

    lx, ly = x0 + 204, y0 + 14  # the desk's lock, on the top drawer
    out = [shadow(cx, y1 + 3, fw / 2, 4)]
    # open: the dark slot it came out of, the inside of the drawer seen from above with papers and a pen, the front forward
    o = [rect(x0, y0, fw, fh, nf(mix("muted", 70, "ink")), 4),
         path(f"M{x0 + 4} {y0 + 8} H{x1 - 4} L{x1 + 6} {y0 + 36} H{x0 - 6} z", st(WOOD_DARK, W * 0.8)),
         path(f"M{x0 + 14} {y0 + 14} H{x1 - 14} L{x1 - 8} {y0 + 32} H{x0 + 8} z", nf(WOOD_SHADE), extra=' opacity="0.45"'),
         path(f"M{x0 + 30} {y0 + 12} H{x0 + 110} L{x0 + 104} {y0 + 32} H{x0 + 22} z", st(P, W * 0.5)),
         rect(x0 + 34, y0 + 17, 50, 2.6, nf(TEXT), 1.3), rect(x0 + 32, y0 + 23, 60, 2.6, nf(TEXT), 1.3),
         f'<g transform="rotate(-8 {n(x0 + 160)} {n(y0 + 22)})">' + rect(x0 + 128, y0 + 19, 64, 7, st(A, W * 0.5), 3.5) + "</g>",
         front(x0 - 8, y0 + 30, x1 + 8, y1 + 38), lock(lx + 8, ly + 32)]
    out.append('<g id="state-open">' + "".join(o) + "</g>")
    out.append('<g id="state-closed" opacity="0">' + front(x0, y0, x1, y1) + lock(lx, ly) + "</g>")
    # locked: shut, the key turned in its lock and a padlock hung through the handle
    s0 = y0 + 6
    lk = [front(x0, y0, x1, y1),
          ellipse(lx, ly, 9, 9, st(A, W * 0.5)), ellipse(lx, ly - 13, 6, 9, st(A, W * 0.5)), ellipse(lx, ly - 15, 2.4, 2.4, nf(WOOD_LIGHT)),
          path(f"M{cx - 13} {s0 + 28} V{s0 + 13} A13 13 0 0 1 {cx + 13} {s0 + 13} V{s0 + 28} H{cx + 7} V{s0 + 13} A7 7 0 0 0 {cx - 7} {s0 + 13} V{s0 + 28} z",
               st(SILVER_DARK, W * 0.6)),
          rect(cx - 19, s0 + 24, 38, 30, st(A, W * 0.8), 6), rect(cx - 15, s0 + 27, 30, 4, nf(P), extra=' opacity="0.35"'),
          ellipse(cx, s0 + 37, 4, 4, nf(I)), rect(cx - 1.6, s0 + 38, 3.2, 9, nf(I), 1)]
    out.append('<g id="state-locked" opacity="0">' + "".join(lk) + "</g>")
    return svg(w, h, "\n".join(out)), {"states": ["open", "closed", "locked"], "anchors": {"rest": [cx, y1], "hold": [cx, y0 + 22]}}


def small(k, w, h, out, anchors):
    """A single-state prop drawn large for detail, scaled by k to sit in scale with the laptop and the monitor."""
    return (svg(n(w * k), n(h * k), f'<g transform="scale({k})">\n' + "\n".join(out) + "\n</g>"),
            {"states": ["default"], "anchors": {a: [round(x * k, 1), round(y * k, 1)] for a, (x, y) in anchors.items()}})


# ---- the phone: a smartphone propped on the desk, a message on its lock screen -------------------------------------
def phone():
    w, base = 80, 132
    cx = w / 2
    x0, x1, y0 = cx - 27, cx + 27, base - 118
    sx0, sx1, sy0, sy1 = x0 + 5, x1 - 5, y0 + 10, base - 10
    out = [shadow(cx, base, 36, 5), '<g id="state-default">', f'<g transform="rotate(-6 {n(cx)} {n(base)})">',
           rect(x1 - 2, y0 + 26, 5, 18, nf(DARK), 2),
           rect(x0, y0, x1 - x0, base - y0, st(DARK, W), 11),
           rect(sx0, sy0, sx1 - sx0, sy1 - sy0, nf(TINT), 5),
           rect(sx0, sy0 + 38, sx1 - sx0, sy1 - sy0 - 38, nf(TINT_LIGHT), 5),
           rect(cx - 9, y0 + 3.5, 18, 4, nf(I), 2),
           rect(cx - 14, sy0 + 8, 28, 9, nf(P), 3), rect(cx - 9, sy0 + 21, 18, 3, nf(P), 1.5),
           rect(sx0 + 3, sy0 + 44, sx1 - sx0 - 6, 22, nf(P), 4), ellipse(sx0 + 10, sy0 + 55, 4, 4, nf(A)),
           rect(sx0 + 17, sy0 + 50, 20, 3, nf(I), 1.5), rect(sx0 + 17, sy0 + 57, 16, 3, nf(TEXT), 1.5),
           *(rect(sx0 + 4 + c * 12, sy0 + 74 + r * 11, 8, 8, nf((A, TINT_DEEP, P)[(r + c) % 3]), 2) for r in range(2) for c in range(3)),
           rect(cx - 10, sy1 - 5, 20, 2.5, nf(I), 1.2),
           sheen(sx0, sy0, sx1, sy1, 0.16), "</g></g>"]
    return small(0.72, w, base + 8, out, {"rest": [cx, base], "hold": [cx, base - 50]})


# ---- the badge: an ID card in front of its lanyard, coiled on the desk ---------------------------------------------
def badge():
    w, base = 120, 104
    cx = w / 2
    lan = (f"M{cx - 50} {base - 14} A50 16 0 1 1 {cx + 50} {base - 14} A50 16 0 1 1 {cx - 50} {base - 14} z "
           f"M{cx - 40} {base - 14} A40 9 0 1 0 {cx + 40} {base - 14} A40 9 0 1 0 {cx - 40} {base - 14} z")
    k0, k1, ky = cx - 30, cx + 30, base - 84  # the card
    out = [shadow(cx, base - 2, 56, 6), '<g id="state-default">',
           path(lan, st(A, W * 0.6), ' fill-rule="evenodd"'),
           path(f"M{cx - 5} {base - 26} L{cx - 9} {ky - 12} H{cx + 9} L{cx + 5} {base - 26} z", st(A, W * 0.6)),  # the strap up to the clip
           f'<g transform="rotate(-5 {n(cx)} {n(base)})">',
           rect(cx - 7, ky - 14, 14, 18, st(SILVER, W * 0.6), 3),
           rect(k0, ky, k1 - k0, base - ky, st(P, W * 0.8), 7),
           rect(cx - 9, ky + 6, 18, 4, nf(SILVER_DARK), 2),
           rect(k0 + 3, ky + 14, k1 - k0 - 6, 11, nf(A)),
           rect(k0 + 7, ky + 31, 22, 26, nf(TINT_LIGHT), 3), ellipse(k0 + 18, ky + 41, 5.5, 5.5, nf(TINT_DEEP)),
           path(f"M{k0 + 9} {ky + 57} Q{k0 + 18} {ky + 45} {k0 + 27} {ky + 57} z", nf(TINT_DEEP)),
           rect(k0 + 33, ky + 34, 22, 5, nf(I), 2.5), rect(k0 + 33, ky + 44, 18, 3.5, nf(TEXT), 1.7), rect(k0 + 33, ky + 51, 20, 3.5, nf(TEXT), 1.7),
           *(rect(k0 + 8 + i * 4.6, ky + 66, 2.6 if i % 3 else 1.4, 10, nf(I)) for i in range(10)),
           "</g></g>"]
    return small(0.75, w, base + 8, out, {"rest": [cx, base - 2], "hold": [cx, ky - 10]})


# ---- the printer: an office printer, its output tray empty or holding a page left behind ----------------------------
def printer():
    w, base = 270, 196
    cx = w / 2
    body = mix("muted", 22, "paper")
    out = [shadow(cx, base, 126, 10),
           rect(18, 84, 234, base - 84, st(body, W), 12),
           rect(34, 148, 202, 36, st(SILVER_LIGHT, W * 0.8), 6), rect(cx - 30, 159, 60, 10, st(SILVER_DARK, W * 0.6), 5),
           rect(34, 176, 202, 8, nf(SILVER), extra=' opacity="0.6"'),
           # the output bay: a recess under the scanner, the slot the pages come out of, and its tray
           rect(40, 92, 190, 48, nf(SILVER_DARK), 6), rect(52, 95, 166, 8, nf(I), extra=' opacity="0.6"'),
           path("M44 138 L56 110 H214 L226 138 z", nf(SILVER)),
           # the scanner on top, its lid edge, and the control panel
           rect(26, 32, 218, 56, st(SILVER_LIGHT, W), 10), rect(36, 39, 150, 6, nf(P), extra=' opacity="0.7"'),
           rect(26, 70, 218, 6, nf(SILVER), extra=' opacity="0.6"'),
           rect(168, 48, 60, 28, st(DARK, W * 0.6), 5)]
    # empty: the panel's screen idle
    out.append('<g id="state-empty">' + rect(173, 53, 32, 18, nf(TINT_DEEP), 3) + ellipse(217, 62, 4, 4, nf(SILVER)) + "</g>")
    # page left: a printed page waits in the tray, and the panel says so
    pg = [path("M66 140 L76 98 H194 L204 140 z", st(P, W * 0.7)),
          rect(84, 106, 60, 5, nf(A), 2.5),
          *(rect(82 - k * 1.6, 116 + k * 6.5, (100 - 18 * (k % 2)), 3, nf(TEXT), 1.5) for k in range(3)),
          rect(66, 138, 138, 10, st(P, W * 0.7), 2),
          rect(173, 53, 32, 18, nf(A), 3), path("M183 56 H192 L196 60 V68 H183 z", nf(P)), ellipse(217, 62, 4, 4, nf(A))]
    out.append('<g id="state-page-left" opacity="0">' + "".join(pg) + "</g>")
    return svg(w, base + 12, "\n".join(out)), {"states": ["empty", "page-left"], "anchors": {"rest": [cx, base], "hold": [cx, 120]}}


# ---- the shredder bin: a shredder head on a bin, a page going in, strips showing through the window -----------------
def shredder_bin():
    w, base = 180, 226
    cx = w / 2
    out = [shadow(cx, base, 78, 9), '<g id="state-default">',
           # a page going into the slot
           path(f"M{cx - 30} 8 H{cx + 30} L{cx + 32} 54 H{cx - 32} z", st(P, W * 0.7)),
           *(rect(cx - 22, 18 + k * 8, 44 - 10 * (k % 2), 3, nf(TEXT), 1.5) for k in range(3)),
           # the bin, narrowing to its foot, a window onto the strips
           path(f"M26 72 H{w - 26} L{w - 36} {base} H36 z", st(SILVER, W)),
           path(f"M34 74 H48 L50 {base - 4} H42 z", nf(P), extra=' opacity="0.3"'),
           rect(54, 104, w - 108, base - 130, st(TINT_LIGHT, W * 0.6), 8),
           path(f"M57 {base - 29} V{base - 50} Q{cx} {base - 74} {w - 57} {base - 52} V{base - 29} z", nf(mix("muted", 22, "paper"))),
           *(f'<g transform="rotate({(-14, 9, -4, 16, -10, 5, -18, 11)[i]} {54 + 9 + i * 9} {base - 40})">'
             + rect(54 + 6 + i * 9, base - 66 + (i % 3) * 6, 5, 40, nf((P, TINT, P, TEXT)[i % 4]), 2.5) + "</g>" for i in range(8)),
           rect(60, 110, 14, base - 146, nf(P), extra=' opacity="0.35"'),
           # the shredder head on top: its slot, a light and a switch
           rect(12, 44, w - 24, 38, st(DARK, W), 10),
           rect(cx - 42, 46, 84, 8, nf(I)),
           rect(20, 50, w - 40, 4, nf(P), extra=' opacity="0.15"'),
           ellipse(w - 36, 68, 5, 5, nf(A)), rect(28, 62, 22, 10, nf(mix("ink", 60, "muted")), 4),
           "</g>"]
    return svg(w, base + 12, "\n".join(out)), {"states": ["default"], "anchors": {"rest": [cx, base], "hold": [cx, 50]}}


# ---- the whiteboard: on the wall, written on with a diagram and a list, or wiped clean ------------------------------
def whiteboard():
    w, h = 470, 300
    x0, y0, x1, y1 = 12, 12, w - 12, h - 34  # the frame
    bx0, by0, bx1, by1 = x0 + 12, y0 + 12, x1 - 12, y1 - 12  # the board
    rest = [w / 2, h - 12]
    # its shadow on the wall, offset down and right like the pinboard's
    out = [f'<g id="shadow">{rect(x0 + 8, y0 + 10, x1 - x0, y1 - y0, nf(I), extra=' opacity="0.08"')}</g>',
           rect(x0, y0, x1 - x0, y1 - y0, st(SILVER, W), 8),
           rect(bx0, by0, bx1 - bx0, by1 - by0, nf(P), 3),
           # the tray with two markers and an eraser
           rect(x0 + 40, y1 - 4, x1 - x0 - 80, 16, st(SILVER_LIGHT, W * 0.8), 4),
           rect(x0 + 80, y1 - 12, 44, 10, st(A, W * 0.5), 4), rect(x0 + 132, y1 - 12, 44, 10, st(DARK, W * 0.5), 4),
           rect(x1 - 150, y1 - 22, 70, 20, st(DARK, W * 0.6), 4), rect(x1 - 146, y1 - 8, 62, 6, nf(TINT_DEEP))]
    marker, ink = mix("accent", 85, "ink"), mix("ink", 85, "accent")
    # written: a title, three boxes with arrows between them, a ticked list and a circled word
    wr = [rect(bx0 + 22, by0 + 20, 170, 9, nf(marker), 4.5), rect(bx0 + 22, by0 + 35, 110, 5, nf(marker), 2.5)]
    for i in range(3):
        x = bx0 + 22 + i * 92
        wr += [rect(x, by0 + 62, 64, 44, st(TINT_LIGHT, W * 0.7), 6), rect(x + 12, by0 + 76, 40, 4, nf(ink), 2), rect(x + 12, by0 + 86, 28, 4, nf(ink), 2)]
        if i < 2:
            wr.append(path(f"M{x + 68} {by0 + 81} H{x + 80} V{by0 + 76} L{x + 89} {by0 + 84} L{x + 80} {by0 + 92} V{by0 + 87} H{x + 68} z", nf(marker)))
    for k in range(3):
        y = by0 + 128 + k * 24
        wr += [path(f"M{bx0 + 24} {y + 4} L{bx0 + 29} {y + 9} L{bx0 + 38} {y - 3} L{bx0 + 41} {y} L{bx0 + 29} {y + 14} L{bx0 + 21} {y + 7} z", nf(marker)),
               rect(bx0 + 50, y + 1, (150, 120, 170)[k], 5, nf(ink), 2.5)]
    wr += [path(f"M{bx1 - 120} {by0 + 150} a46 26 0 1 1 92 0 a46 26 0 1 1 -92 0 z m8 0 a38 19 0 1 0 76 0 a38 19 0 1 0 -76 0 z", nf(marker), ' fill-rule="evenodd"'),
           rect(bx1 - 98, by0 + 146, 48, 7, nf(ink), 3.5),
           rect(bx1 - 120, by0 + 30, 80, 60, st(TINT_LIGHT, W * 0.6), 4),
           *(rect(bx1 - 110 + i * 18, by0 + 80 - hh, 12, hh, nf(marker if i == 3 else TINT_DEEP), 2) for i, hh in enumerate((16, 28, 22, 40)))]
    out.append('<g id="state-written">' + "".join(wr) + "</g>")
    # wiped: only the ghost smears of what was there, and the sheen of a clean board
    wp = [ellipse(bx0 + 120, by0 + 40, 100, 14, nf(TEXT), extra=' opacity="0.18"'),
          ellipse(bx0 + 150, by0 + 90, 140, 20, nf(TEXT), extra=' opacity="0.14"'),
          ellipse(bx0 + 110, by0 + 160, 90, 26, nf(TEXT), extra=' opacity="0.12"'),
          ellipse(bx1 - 76, by0 + 150, 44, 22, nf(TEXT), extra=' opacity="0.12"')]
    out.append('<g id="state-wiped" opacity="0">' + "".join(wp) + "</g>")
    out.append(path(f"M{bx1 - 150} {by0} H{bx1 - 100} L{bx1 - 170} {by1} H{bx1 - 220} z", nf(SILVER_LIGHT), extra=' opacity="0.5"'))
    return svg(w, h, "\n".join(out)), {"states": ["written", "wiped"], "anchors": {"rest": rest}}


# ---- the door: in the back wall, shut, or open onto a lit corridor with the door swung in ---------------------------
def door():
    w, h = 320, 750  # the opening a head taller than a person (the starter people are about 560px)
    x0, y0, x1 = 30, 30, w - 30  # the opening; its foot is the floor line
    foot, cx = h - 10, w / 2
    hy = foot - 330  # the handle, at a hand's height
    out = [shadow(cx, foot, 140, 8),
           rect(10, 10, w - 20, foot - 10, st(mix("muted", 20, "paper"), W), 4),
           rect(16, 16, 6, foot - 22, nf(P), extra=' opacity="0.5"')]
    # closed: a wooden door with two recessed panels, a lever handle and a kick plate
    c = [rect(x0, y0, x1 - x0, foot - y0, st(WOOD, W), 2)]
    for py0, py1 in ((y0 + 36, hy - 40), (hy + 30, foot - 70)):
        c += [rect(x0 + 32, py0, x1 - x0 - 64, py1 - py0, st(WOOD_LIGHT, W * 0.6), 4),
              rect(x0 + 32, py0, x1 - x0 - 64, 10, nf(WOOD_DARK), extra=' opacity="0.5"')]
    c += [rect(x0 + 6, y0 + 6, 8, foot - y0 - 12, nf(WOOD_LIGHT), extra=' opacity="0.6"'),
          rect(x1 - 40, hy - 18, 22, 48, st(DARK, W * 0.5), 6), rect(x1 - 62, hy - 10, 44, 12, st(DARK, W * 0.5), 6),
          rect(x0 + 10, foot - 44, x1 - x0 - 20, 34, st(SILVER, W * 0.6), 3)]
    out.append('<g id="state-closed">' + "".join(c) + "</g>")
    # open: the corridor beyond (its wall, a light, the floor and the light it throws), the door swung in on its hinge
    hall, hall_floor = mix("accent", 18, "paper"), mix("muted", 46, "paper")
    o = [rect(x0, y0, x1 - x0, foot - y0, nf(hall)),
         rect(x0, y0, x1 - x0, 40, nf(mix("accent", 30, "paper"))),
         ellipse(cx + 30, y0 + 26, 44, 8, nf(P)),
         rect(x0, foot - 150, x1 - x0, 12, nf(mix("muted", 30, "paper"))),
         path(f"M{x0} {foot - 138} H{x1} V{foot} H{x0} z", nf(hall_floor)),
         path(f"M{x0 + 70} {foot - 138} H{x1 - 20} L{x1} {foot} H{x0 + 40} z", nf(P), extra=' opacity="0.35"'),
         rect(x1 - 70, hy - 150, 50, 70, st(TINT, W * 0.5), 3),  # a notice on the far wall
         rect(x1 - 62, hy - 136, 34, 4, nf(P), 2), rect(x1 - 62, hy - 126, 26, 4, nf(P), 2),
         path(f"M{x0} {y0} L{x0 + 58} {y0 + 30} V{foot - 26} L{x0} {foot} z", st(WOOD, W)),
         path(f"M{x0 + 10} {y0 + 30} L{x0 + 44} {y0 + 48} V{foot - 44} L{x0 + 10} {foot - 28} z", nf(WOOD_LIGHT), extra=' opacity="0.7"'),
         rect(x0 + 44, hy - 10, 10, 30, st(DARK, W * 0.5), 4)]
    out.append('<g id="state-open" opacity="0">' + "".join(o) + "</g>")
    return svg(w, h, "\n".join(out)), {"states": ["open", "closed"], "anchors": {"rest": [cx, foot]}}


PROPS = {"desk": desk, "monitor": monitor, "sticky-note": sticky_note, "laptop": laptop, "papers": papers, "drawer": drawer,
         "phone": phone, "badge": badge, "printer": printer, "shredder-bin": shredder_bin, "whiteboard": whiteboard, "door": door}

# ---- the office set: back wall and floor behind, a plant in front; slots in set pixels ------------------------------
SW, SH = 1920, 1080
SEAM, FLOOR = 840, 968  # where wall meets floor; the floor line the desk stands on
DESK_X = 1120  # the desk's centre
DESK_TOP = FLOOR - DESK_H + SURFACE * 0.55  # a prop rests a little behind the front edge of the desk top
DESK_FRONT = FLOOR - DESK_H + SURFACE + 2  # a prop on the front edge of the desk top, in front of the ones behind
CAB_X0, CAB_X1, CAB_TOP, CAB_FEET = 370, 700, 646, 880  # the low cabinet the printer stands on
SLOTS = {"desk": [DESK_X, FLOOR], "desk-left": [DESK_X - 260, DESK_TOP], "desk-centre": [DESK_X - 20, DESK_TOP],
         "desk-right": [DESK_X + 250, DESK_TOP],
         "desk-front-left": [DESK_X - 120, DESK_FRONT], "desk-front": [DESK_X + 80, DESK_FRONT], "desk-front-right": [DESK_X + 340, DESK_FRONT],
         "desk-drawer": [DESK_X - (20 + DESK_W / 2) + DRAWER[0] + DRAWER[2] / 2, FLOOR - (10 + DESK_H) + DRAWER[1] + DRAWER[3]],
         "under-desk": [DESK_X - 120, FLOOR - 2], "cabinet": [(CAB_X0 + CAB_X1) / 2, CAB_TOP + 14],
         "wall-door": [200, SEAM], "wall-board": [1610, 470],
         # a note stuck on the lower right corner of the monitor's bezel, with the monitor on desk-centre
         "monitor-corner": [DESK_X + 142, round(DESK_TOP - 42.3, 1)]}
WINDOW, CLOCK, BOARD, BOARD_SHIFT = (400, 110, 740, 440), (860, 210), (1500, 200, 1800, 460), (-480, -72)
# The set's wall features as [x0, y0, x1, y1] in set pixels, shadows and sills included, so a push-in can list one to keep
# it whole (references/scenario.md, "Camera"): the plant is cut by the frame on purpose and is not one.
FEATURES = {"window": [WINDOW[0] - 26, WINDOW[1], WINDOW[2] + 26, WINDOW[3] + 30],
            "clock": [CLOCK[0] - 64, CLOCK[1] - 64, CLOCK[0] + 72, CLOCK[1] + 74],
            "pinboard": [BOARD[0] + BOARD_SHIFT[0], BOARD[1] + BOARD_SHIFT[1], BOARD[2] + BOARD_SHIFT[0] + 8, BOARD[3] + BOARD_SHIFT[1] + 10],
            "cabinet": [round((CAB_X0 + CAB_X1) / 2 - (CAB_X1 - CAB_X0) * 0.54, 1), CAB_TOP, round((CAB_X0 + CAB_X1) / 2 + (CAB_X1 - CAB_X0) * 0.54, 1), CAB_FEET + 11]}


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
    # the window: sky, a distant skyline, a sheen, mullions and a sill (between the door and the clock)
    wx0, wy0, wx1, wy1 = WINDOW
    b += [rect(wx0, wy0, wx1 - wx0, wy1 - wy0, st(P, W), 6),
          rect(wx0 + 18, wy0 + 18, wx1 - wx0 - 36, wy1 - wy0 - 36, nf(mix("accent", 26, "paper")))]
    bx = wx0 + 24
    for bw, bh in ((56, 120), (76, 190), (48, 90), (84, 150), (64, 230), (40, 110)):
        if bx + bw > wx1 - 18:  # only what fits inside the glass
            break
        b.append(rect(bx, wy1 - 18 - bh, bw, bh, nf(mix("accent", 44, "paper"))))
        b += [rect(bx + 12, wy1 - bh + 2 + k * 28, bw - 24, 8, nf(mix("accent", 26, "paper")), extra=' opacity="0.8"') for k in range(max(1, bh // 40))]
        bx += bw + 8
    b += [path(f"M{wx0 + 60} {wy1 - 18} L{wx0 + 220} {wy0 + 18} H{wx0 + 290} L{wx0 + 130} {wy1 - 18} z", nf(P), extra=' opacity="0.22"'),
          rect((wx0 + wx1) / 2 - 9, wy0 + 10, 18, wy1 - wy0 - 20, st(P, W * 0.6)),
          rect(wx0 + 10, (wy0 + wy1) / 2 - 9, wx1 - wx0 - 20, 18, st(P, W * 0.6)),
          rect(wx0 - 26, wy1 - 6, wx1 - wx0 + 52, 26, st(P, W), 4),
          rect(wx0 - 18, wy1 + 20, wx1 - wx0 + 36, 10, nf(I), extra=' opacity="0.08"')]
    # a wall clock
    cx, cy = CLOCK
    b += [ellipse(cx + 6, cy + 8, 66, 66, nf(I), extra=' opacity="0.07"'), ellipse(cx, cy, 64, 64, st(DARK, W)), ellipse(cx, cy, 50, 50, nf(P)),
          *(f'<g transform="rotate({k * 30} {cx} {cy})">' + rect(cx - 2.5, cy - 46, 5, 10 if k % 3 else 14, nf(I)) + "</g>" for k in range(12)),
          f'<g transform="rotate(-50 {cx} {cy})">' + rect(cx - 4, cy - 30, 8, 34, nf(I), 4) + "</g>",
          f'<g transform="rotate(75 {cx} {cy})">' + rect(cx - 3, cy - 42, 6, 46, nf(I), 3) + "</g>",
          ellipse(cx, cy, 8, 8, nf(A))]
    # a pinboard with notes and a chart, moved over the desk to leave the right of the wall to the whiteboard
    b.append(f'<g transform="translate({BOARD_SHIFT[0]} {BOARD_SHIFT[1]})">')
    px0, py0, px1, py1 = BOARD
    b += [rect(px0 + 8, py0 + 10, px1 - px0, py1 - py0, nf(I), extra=' opacity="0.07"'),
          rect(px0, py0, px1 - px0, py1 - py0, st(WOOD_DARK, W), 6), rect(px0 + 16, py0 + 16, px1 - px0 - 32, py1 - py0 - 32, nf(WOOD_LIGHT), 3)]
    for x, y, w, h, fill, rot in ((1532, 236, 100, 76, P, -4), (1652, 228, 110, 120, P, 3), (1540, 340, 80, 80, TINT, 5), (1640, 372, 120, 62, TINT_LIGHT, -3)):
        b.append(f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})">' + rect(x, y, w, h, st(fill, W * 0.6), 3)
                 + "".join(rect(x + 12, y + 18 + k * 14, (w - 24) * (0.9 - 0.2 * k), 6, nf(mix("muted", 40, "paper")), 3) for k in range(min(3, int(h // 28))))
                 + ellipse(x + w / 2, y + 6, 7, 7, nf(A)) + "</g>")
    b.append("</g>")
    # a low cabinet against the wall, left of the desk, for the printer: a top seen from a little above, two doors, a plinth
    x0, x1, top, feet = CAB_X0, CAB_X1, CAB_TOP, CAB_FEET
    edge, mid = top + 18, (CAB_X0 + CAB_X1) / 2
    b += [*(ellipse(mid, feet, (x1 - x0) / 2 * k, 10 * k, nf(I), extra=f' opacity="{o}"') for k, o in ((1.08, 0.06), (0.86, 0.08))),
          rect(x0 + 8, edge + 18, x1 - x0 - 16, feet - edge - 18, st(WOOD, W), 4),
          *(rect(x, edge + 30, (x1 - x0 - 46) / 2, feet - edge - 62, st(WOOD_LIGHT, W * 0.8), 6) for x in (x0 + 18, mid + 5)),
          *(rect(x, edge + 70, 10, 44, st(WOOD_SHADE, W * 0.6), 5) for x in (mid - 22, mid + 12)),
          rect(x0 + 14, feet - 16, x1 - x0 - 28, 16, nf(WOOD_SHADE), 3),
          rect(x0 + 30, edge + 18, x1 - x0 - 60, 12, nf(WOOD_SHADE), extra=' opacity="0.3"'),
          path(f"M{x0 + 8} {edge} L{x0 + 24} {top} H{x1 - 24} L{x1 - 8} {edge} z", st(WOOD_LIGHT, W)),
          rect(x0, edge, x1 - x0, 22, st(WOOD, W), 5), rect(x0 + 10, edge + 5, x1 - x0 - 20, 5, nf(WOOD_LIGHT), 2.5)]
    # front: a tall plant in a pot at the bottom right, cut by the frame, in front of everything
    pot = mix("muted", 70, "ink")
    f = [ellipse(1790, 1076, 150, 14, nf(I), extra=' opacity="0.12"')]
    for x, y, L, ang, fill in ((1790, 900, 250, -150, mix("accent", 82, "ink")), (1790, 900, 300, -118, mix("accent", 70, "ink")),
                               (1800, 900, 280, -86, mix("accent", 82, "ink")), (1800, 900, 230, -58, mix("accent", 64, "paper")),
                               (1780, 905, 210, -172, mix("accent", 64, "paper")), (1800, 905, 250, -28, mix("accent", 70, "ink")),
                               (1790, 900, 200, -104, mix("accent", 55, "paper"))):
        f.append(leaf(x, y, L, ang, fill, mix("accent", 40, "ink")))
    f += [path("M1676 896 H1924 L1900 1080 H1700 z", st(pot, W)), rect(1664, 884, 272, 34, st(mix("muted", 55, "ink"), W), 8),
          path("M1700 930 H1760 L1748 1080 H1716 z", nf(P), extra=' opacity="0.1"')]
    body = f'<g id="back">\n{"".join(b)}\n</g>\n<g id="front">\n{"".join(f)}\n</g>'
    return svg(SW, SH, body)


# The names a narration may call a prop besides its own (prop.json "spoken", P-described's focus check): only where
# people would say another word ("lock your screen", "the documents", "the confidential waste", "your mobile").
SPOKEN = {"monitor": ["screen"], "papers": ["documents"], "shredder-bin": ["confidential waste"], "phone": ["mobile"]}


def build_all(props_dir: Path = HERE, sets_dir: Path = HERE.parent / "sets") -> list[Path]:
    out = []
    for name, draw in PROPS.items():
        drawing, meta = draw()
        spoken = {"spoken": SPOKEN[name]} if name in SPOKEN else {}
        out.append(prop.write(props_dir, name, drawing, {**meta, **spoken, "source": SOURCE, "licence": CC0}))
    out.append(prop.write_set(sets_dir, "office", office(), {"props": list(PROPS), "slots": SLOTS, "features": FEATURES, "source": SOURCE, "licence": CC0}))
    return out


if __name__ == "__main__":
    for d in build_all():
        print("wrote", d)
