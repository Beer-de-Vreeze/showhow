#!/usr/bin/env python3
"""Build a person cast kit from a style, a role and a few looks (references/characters.md, "People").

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/person.py <name> [--style geo|chibi|line] [--role <role>]
      [--skin 1-5] [--hair <colour name>] [--out <cast-dir>]

Writes <cast-dir>/<name>/character.svg and cast.json (default ~/.showhow/cast), ready for cast.py inject and the moves.
A role is a recipe of layers on one base body: a body shape, hair, top, trousers or skirt, accessories and a prop held
in the left hand. Skin, hair and clothes come from the palettes below; the theme's --accent goes on one small thing per role,
and --ink draws every outline. Add a role by adding a ROLES entry, and a layer by adding a function.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import cast

CC0 = "CC0 1.0: copy, change and use it as your own"
# The house palette: theme tokens, so a character wears the brand kit it is staged with (make_starters.py shares it).
A, I, P = "var(--accent)", "var(--ink)", "var(--paper)"
T = "color-mix(in srgb, var(--accent) 35%, var(--paper))"
D = "color-mix(in srgb, var(--accent) 70%, var(--ink))"
SKIN = {1: "#F6D7C3", 2: "#F2C9A6", 3: "#D9A27A", 4: "#A86F4C", 5: "#6E4530"}
HAIR = {"brown": "#4A3426", "black": "#1F1B1A", "blond": "#D8B25A", "red": "#A4492B", "grey": "#9A9690"}
# Clothes keep colours of their own, so a cast reads as people in any brand; the theme accent goes on one small thing each.
CLOTH = {"cream": "#F7F2EC", "mustard": "#D9A441", "sage": "#7A9E7E", "slate": "#55616E", "ceil": "#8FB5C8", "navy": "#2F3B57",
         "plum": "#6E4F6B", "denim": "#3F5B7C", "charcoal": "#3B3A40", "khaki": "#B89F74", "shoe": "#2B2622"}
SECOND = CLOTH["mustard"]  # the one second accent: small props and trims, never the brand accent's job
WHITE = "#FFFFFF"  # the whites of wide eyes: white in any theme, as the owl's are

# One base body per style, in a 300-wide viewBox with the feet on the bottom edge: head (cx, cy, r), the y of the
# shoulders, hips and ankles; k scales the body widths, arm is the arm length as a share of the torso.
STYLES = {
    "geo": dict(w=5, head=(150, 70, 42), shoulder=130, hip=268, ankle=448, height=480, k=1.0, arm=1.0, neck=True),  # about 5 heads tall
    "chibi": dict(w=5.5, head=(150, 134, 86), shoulder=222, hip=318, ankle=388, height=420, k=0.95, arm=0.85, neck=False),  # about 2
    "line": dict(w=3.5, head=(150, 56, 31), shoulder=106, hip=266, ankle=452, height=480, k=0.85, arm=1.0, neck=True),  # about 6.5
}
# Three body shapes: half-widths of shoulders, waist and hips, and the arm and leg widths.
BODIES = {"slim": dict(sw=38, ww=30, hw=34, aw=18, lw=22), "regular": dict(sw=48, ww=40, hw=42, aw=22, lw=26),
          "broad": dict(sw=60, ww=58, hw=56, aw=26, lw=32)}

ROLES = {
    "plain": dict(body="regular", hair="short", top="tee", bottom="denim", shoes="cream", extras=(), prop=None,
                  about="A plain person: the base to dress yourself."),
    "librarian": dict(body="slim", hair="bun", top="cardigan", bottom="skirt", shoes="shoe", extras=("glasses",), prop="books",
                      about="Cardigan, skirt, glasses and a stack of books."),
    "developer": dict(body="broad", hair="curly", top="hoodie", bottom="denim", shoes="cream", extras=(), prop="laptop",
                      about="Hoodie and a laptop."),
    "nurse": dict(body="regular", hair="ponytail", top="scrubs", bottom="ceil", shoes="cream", extras=("stethoscope",), prop="clipboard",
                  about="Scrubs, a stethoscope and a clipboard; no cross symbols (a protected emblem)."),
    "presenter": dict(body="slim", hair="side", top="blazer", bottom="khaki", shoes="shoe", extras=("lanyard",), prop="clicker",
                      about="Blazer, a lanyard badge and a slide clicker."),
}
# top: (body colour, long-sleeve colour, or None for a short sleeve in the body colour)
TOPS = {"tee": (A, None), "cardigan": (CLOTH["cream"], CLOTH["mustard"]), "hoodie": (CLOTH["slate"], CLOTH["slate"]),
        "scrubs": (CLOTH["ceil"], None), "blazer": (CLOTH["cream"], CLOTH["navy"])}
PIVOTS = {"head": "50% 95%", "hair": "50% 100%", "arm-l": "70% 8%", "arm-r": "30% 8%", "leg-l": "50% 0%", "leg-r": "50% 0%"}


def n(v: float) -> str:
    return f"{round(v, 1):g}"


def st(fill: str, w: float) -> str:
    return f'style="fill:{fill};stroke:{I};stroke-width:{w};stroke-linejoin:round;stroke-linecap:round"'


def ln(w: float, c: str = I) -> str:
    return f'style="fill:none;stroke:{c};stroke-width:{w};stroke-linecap:round;stroke-linejoin:round"'


def nf(fill: str) -> str:
    return f'style="fill:{fill};stroke:none"'


def poly(pts, style: str) -> str:
    return f'<path d="M{" L".join(f"{n(x)} {n(y)}" for x, y in pts)} z" {style}/>'


def limb(pts, width: float, fill: str, w: float) -> str:
    """A round-ended limb along pts: an ink stroke under a fill stroke, so every bend reads as a joint."""
    d = "M" + " L".join(f"{n(x)} {n(y)}" for x, y in pts)
    return f'<path d="{d}" {ln(width + 2 * w)}/><path d="{d}" {ln(width, fill)}/>'


HIDE = ' opacity="0"'  # the mouth shapes other than the smile start hidden; showhow-cast.js mouth() swaps them
MOUTH = re.compile(r"M(-?[\d.]+) (-?[\d.]+) q(-?[\d.]+) (-?[\d.]+) (-?[\d.]+) 0$")


def mouths(smile: str, w: float) -> str:
    """The four mouth shapes showhow-cast.js swaps between, built from the drawn smile "M x y q dx k width 0".
    The smile shows at rest; open, flat and frown start hidden."""
    x, y, _, k, mw = (float(v) for v in MOUTH.match(smile).groups())
    return (f'<g id="mouth-smile"><path d="{smile}" {ln(w)}/></g>'
            f'<g id="mouth-open"{HIDE}><ellipse cx="{x + mw / 2:g}" cy="{y + k * 0.45:g}" rx="{mw * 0.3:g}" ry="{mw * 0.36:g}" {st(I, w * 0.6)}/></g>'
            f'<g id="mouth-flat"{HIDE}><path d="M{x + mw * 0.15:g} {y + k * 0.4:g} h{mw * 0.7:g}" {ln(w)}/></g>'
            f'<g id="mouth-frown"{HIDE}><path d="M{x:g} {y + k * 0.75:g} q{mw / 2:g} {-k:g} {mw:g} 0" {ln(w)}/></g>')


def eyes(cx: float, ex: float, ey: float, er: float, w: float) -> str:
    """The "eyes" part (blink and look move it) holding the four eye shapes showhow-cast.js eyes() swaps: dot shows at rest;
    wide (whites, surprise), squint (narrowed: reading close, doubt) and closed (a wince) start hidden. Each is symmetric
    about the eye line, so a blink still closes on it."""
    def dot(x, rr=er):
        return f'<circle cx="{n(x)}" cy="{n(ey)}" r="{n(rr)}" {nf(I)}/>'

    def shape(x, kind):
        if kind == "dot":
            return dot(x)
        if kind == "wide":
            # an upright white oval, no outline (an outline nests into glasses' rims as rings), the pupil in its middle
            return f'<ellipse cx="{n(x)}" cy="{n(ey)}" rx="{n(er * 1.3)}" ry="{n(er * 1.75)}" {nf(WHITE)}/>' + dot(x, er * 0.95)
        if kind == "squint":
            return f'<ellipse cx="{n(x)}" cy="{n(ey)}" rx="{n(er * 1.4)}" ry="{n(er * 0.45)}" {nf(I)}/>'
        return f'<path d="M{n(x - er * 1.3)} {n(ey - er * 0.4)} q{n(er * 1.3)} {n(er * 1.2)} {n(er * 2.6)} 0" {ln(w * 0.8)}/>'
    return '<g id="eyes">' + "".join(
        f'<g id="eyes-{k}"{"" if k == "dot" else HIDE}>' + "".join(shape(cx + sg * ex, k) for sg in (-1, 1)) + "</g>"
        for k in ("dot", "wide", "squint", "closed")) + "</g>"


def brows(cx: float, ex: float, cy: float, hr: float, w: float) -> str:
    """The three brow shapes showhow-cast.js brows() swaps, under the hairline: flat shows at rest; up (raised, surprise)
    and worry (the inner ends raised) start hidden."""
    y, bl = cy - 0.17 * hr, 0.15 * hr

    def both(f):
        return "".join(f(cx + sg * ex, sg) for sg in (-1, 1))
    flat = both(lambda x, sg: f'<path d="M{n(x - bl)} {n(y)} q{n(bl)} {n(-0.05 * hr)} {n(2 * bl)} 0" {ln(w)}/>')
    up = both(lambda x, sg: f'<path d="M{n(x - bl)} {n(y - 0.15 * hr)} q{n(bl)} {n(-0.1 * hr)} {n(2 * bl)} 0" {ln(w * 0.85)}/>')  # a shallow arch lifted clear of glasses' rims, under the fringe (a tight one reads as a frown)
    worry = both(lambda x, sg: f'<path d="M{n(x + sg * bl)} {n(y + 0.02 * hr)} L{n(x - sg * bl)} {n(y - 0.08 * hr)}" {ln(w)}/>')
    return f'<g id="brows-flat">{flat}</g><g id="brows-up"{HIDE}>{up}</g><g id="brows-worry"{HIDE}>{worry}</g>'


def hands(side: str, sg: int, hx: float, hy: float, r: float, skin: str, w: float) -> str:
    """The three hand shapes showhow-cast.js swaps on one arm: open (the round hand, at rest), grip (a fist, its thumb on
    the body side) and point (the index finger out along the arm). Every shape stays inside the open hand's box, so the
    arm's box, which places the arm's pivot and the hand carry() holds a prop in, does not change."""
    grip = (f'<rect x="{n(hx - 0.85 * r)}" y="{n(hy - 0.95 * r)}" width="{n(1.7 * r)}" height="{n(1.6 * r)}" rx="{n(0.55 * r)}" {st(skin, w)}/>'
            f'<path d="M{n(hx - 0.28 * r)} {n(hy - 0.95 * r)} v{n(0.42 * r)} M{n(hx + 0.28 * r)} {n(hy - 0.95 * r)} v{n(0.42 * r)}" {ln(w * 0.7)}/>'
            f'<ellipse cx="{n(hx - sg * 0.5 * r)}" cy="{n(hy + 0.1 * r)}" rx="{n(0.3 * r)}" ry="{n(0.45 * r)}" {st(skin, w * 0.8)}/>')
    fw = 0.42 * r  # the finger's tip, outline included, ends on the open hand's lowest point
    point = (limb([(hx, hy - 0.5 * r), (hx, hy + r - fw / 2 - w)], fw, skin, w)
             + f'<circle cx="{n(hx)}" cy="{n(hy - 0.55 * r)}" r="{n(0.62 * r)}" {st(skin, w)}/>')
    return (f'<g id="hand-{side}-open"><circle cx="{n(hx)}" cy="{n(hy)}" r="{n(r)}" {st(skin, w)}/></g>'
            f'<g id="hand-{side}-grip"{HIDE}>{grip}</g><g id="hand-{side}-point"{HIDE}>{point}</g>')


def frame(style: str, shape: str) -> dict:
    """Every point a layer needs, from the style's proportions and the body shape."""
    s = STYLES[style]
    f = dict(s, **{key: v * s["k"] for key, v in BODIES[shape].items()}, cx=150, r=s["head"][2])
    sy, hy = s["shoulder"], s["hip"]
    f["wy"], reach = sy + (hy - sy) * 0.6, (hy - sy) * s["arm"]
    f["arms"] = {}
    for side, sg in (("l", -1), ("r", 1)):
        sx = 150 + sg * (f["sw"] - f["aw"] * 0.55)
        f["arms"][side] = [(sx, sy + f["aw"] * 0.5), (sx + sg * 11 * s["k"], sy + reach * 0.5), (sx + sg * 3 * s["k"], sy + reach)]
    return f


# ---- layers ----------------------------------------------------------------------------------------------------------
def hair(kind: str, f: dict, colour: str) -> str:
    cx, cy, r = f["head"]
    w = f["w"]
    # the fringe stops above the brows (brows() draws them at 0.17 to 0.3 head radii over the centre), so they show
    fringe = (f"Q{n(cx + 0.1 * r)} {n(cy - 0.95 * r)} {n(cx - 0.86 * r)} {n(cy - 0.2 * r)}" if kind == "side"
              else f"Q{n(cx)} {n(cy - 0.8 * r)} {n(cx - 0.84 * r)} {n(cy - 0.3 * r)}")
    cap = (f'<path d="M{n(cx - r - 2)} {n(cy + 0.2 * r)} A{n(r + 2)} {n(1.3 * r + 2)} 0 1 1 {n(cx + r + 2)} {n(cy + 0.2 * r)} '
           f'L{n(cx + 0.84 * r)} {n(cy - 0.3 * r)} {fringe} z" {st(colour, w)}/>')
    if kind == "short":
        return f'<g id="hair">{cap}</g>'
    if kind == "side":  # a side-parted bob: locks to the jaw over the ears
        locks = "".join(f'<path d="M{n(cx + sg * 0.78 * r)} {n(cy - 0.1 * r)} L{n(cx + sg * (r + 5))} {n(cy - 0.2 * r)} V{n(cy + 0.5 * r)} '
                        f'Q{n(cx + sg * (r + 5))} {n(cy + 0.8 * r)} {n(cx + sg * 0.8 * r)} {n(cy + 0.74 * r)} z" {st(colour, w)}/>' for sg in (-1, 1))
        return f'<g id="hair">{locks}{cap}</g>'
    if kind == "bun":
        return f'<g id="hair"><circle cx="{n(cx)}" cy="{n(cy - 1.08 * r)}" r="{n(0.4 * r)}" {st(colour, w)}/>{cap}</g>'
    if kind == "ponytail":
        tail = (f'<path d="M{n(cx + 0.6 * r)} {n(cy - 0.7 * r)} q{n(0.9 * r)} {n(0.1 * r)} {n(0.75 * r)} {n(1.5 * r)} '
                f'q{n(-0.2 * r)} {n(-0.7 * r)} {n(-0.55 * r)} {n(-1.0 * r)} z" {st(colour, w)}/>')
        return f'<g id="hair">{tail}{cap}</g>'
    if kind == "curly":  # a cloud of curls: outlines first, fills on top, so only the outer edge shows
        curls = [(cx + r * c, cy + r * s) for c, s in ((-0.98, 0.0), (-0.85, -0.5), (-0.5, -0.86), (0.0, -1.0), (0.5, -0.86), (0.85, -0.5), (0.98, 0.0))]
        under = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(0.36 * r)}" {st(I, 2 * w)}/>' for x, y in curls)
        over = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(0.36 * r)}" {nf(colour)}/>' for x, y in curls)
        fill_only = cap.replace(st(colour, w), nf(colour))
        edge = f'<path d="M{n(cx + 0.84 * r)} {n(cy - 0.3 * r)} {fringe}" {ln(w)}/>'
        return f'<g id="hair">{under}{over}{fill_only}{edge}</g>'
    raise ValueError(kind)


def torso(f: dict, colour: str, drop: float = 0) -> str:
    cx, sy, hy, wy, sw, ww, hw = f["cx"], f["shoulder"], f["hip"] + drop, f["wy"], f["sw"], f["ww"], f["hw"]
    c = 14 * f["k"]
    d = (f"M{n(cx - sw)} {n(sy + c)} Q{n(cx - sw)} {n(sy)} {n(cx - sw + c)} {n(sy - 2)} H{n(cx + sw - c)} Q{n(cx + sw)} {n(sy)} {n(cx + sw)} {n(sy + c)} "
         f"Q{n(cx + ww)} {n(wy)} {n(cx + hw)} {n(hy)} H{n(cx - hw)} Q{n(cx - ww)} {n(wy)} {n(cx - sw)} {n(sy + c)} z")
    return f'<path d="{d}" {st(colour, f["w"])}/>'


def top(kind: str, f: dict) -> str:
    cx, sy, hy, sw, hw, w, k = f["cx"], f["shoulder"], f["hip"], f["sw"], f["hw"], f["w"], f["k"]
    nr = f["r"] * 0.3  # half the neck opening
    colour = TOPS[kind][0]
    if kind == "tee":
        return torso(f, colour) + f'<path d="M{n(cx - nr)} {n(sy - 2)} q{n(nr)} {n(nr * 1.1)} {n(2 * nr)} 0" {ln(w)}/>'
    if kind == "scrubs":
        v = poly([(cx - nr * 1.2, sy - 2), (cx, sy + nr * 2.6), (cx + nr * 1.2, sy - 2)], st(f["skin"], w))
        pen = f'<rect x="{n(cx + sw * 0.36)}" y="{n(sy + 26 * k)}" width="{n(w * 1.4)}" height="{n(sw * 0.36)}" rx="{n(w * 0.7)}" {st(A, w)}/>'
        pocket = f'<rect x="{n(cx + sw * 0.25)}" y="{n(sy + 34 * k)}" width="{n(sw * 0.5)}" height="{n(sw * 0.42)}" rx="3" {st(colour, w)}/>'
        return torso(f, colour) + v + pen + pocket
    if kind == "cardigan":
        def side(sg):
            return poly([(cx + sg * sw, sy + 10 * k), (cx + sg * (sw - 10), sy - 2), (cx + sg * nr * 0.6, sy - 2),
                         (cx + sg * 4, hy - 30 * k), (cx + sg * 4, hy), (cx + sg * hw, hy)], st(TOPS["cardigan"][1], w))  # the fronts match the sleeves
        buttons = "".join(f'<circle cx="{n(cx - 10)}" cy="{n(sy + (hy - sy) * t)}" r="{n(w * 0.7)}" {nf(I)}/>' for t in (0.55, 0.72, 0.89))
        return torso(f, colour) + side(-1) + side(1) + buttons
    if kind == "hoodie":
        hood = (f'<path d="M{n(cx - nr * 2.3)} {n(sy + 4)} q-4 {n(-16 * k)} {n(nr * 0.8)} {n(-18 * k)} '
                f'q{n(nr * 1.5)} {n(nr * 2.4)} {n(nr * 3)} 0 q{n(nr * 1.2)} 2 {n(nr * 0.8)} {n(18 * k)} '
                f'q{n(-nr * 2.3)} {n(nr * 1.4)} {n(-nr * 4.6)} 0 z" {st(colour, w)}/>')
        strings = f'<path d="M{n(cx - 8)} {n(sy + 8)} v{n(30 * k)} M{n(cx + 8)} {n(sy + 8)} v{n(30 * k)}" {ln(w, CLOTH["cream"])}/>'
        pocket = poly([(cx - hw * 0.55, hy - 2), (cx - hw * 0.4, hy - 44 * k), (cx + hw * 0.4, hy - 44 * k), (cx + hw * 0.55, hy - 2)], st(colour, w))
        return torso(f, colour, 10 * k) + pocket + hood + strings
    if kind == "blazer":
        def side(sg):
            return poly([(cx + sg * sw, sy + 10 * k), (cx + sg * (sw - 10), sy - 2), (cx + sg * nr * 1.1, sy - 2),
                         (cx + sg * nr * 1.8, sy + 18 * k), (cx + sg * nr * 1.1, sy + 26 * k), (cx + sg * 3, sy + (hy - sy) * 0.62),
                         (cx + sg * 3, hy + 8 * k), (cx + sg * (hw + 2), hy + 8 * k)], st(CLOTH["navy"], w))
        return torso(f, colour) + side(-1) + side(1)
    raise ValueError(kind)


def bottom(kind: str, f: dict, shoes: str) -> tuple[list[str], str]:
    """The two legs (trousers, or tights under a skirt, each with a shoe), and the skirt drawn over them."""
    cx, hy, ay, hw, lw, w, k = f["cx"], f["hip"], f["ankle"], f["hw"], f["lw"], f["w"], f["k"]
    legs = []
    for side, sg in (("l", -1), ("r", 1)):
        foot = cx + sg * (lw / 2 + 6 * k)
        if kind == "skirt":
            leg = limb([(foot, hy), (foot, ay)], lw * 0.75, CLOTH["charcoal"], w)
        else:
            leg = poly([(cx + sg * hw, hy - 16), (cx + sg * 2, hy - 16), (cx + sg * 5 * k, ay), (cx + sg * (lw + 5 * k), ay)], st(CLOTH[kind], w))
        shoe = (f'<path d="M{n(foot - lw * 0.62)} {n(ay + 20 * k)} q0 {n(-18 * k)} {n(lw * 0.62 + sg * 4 * k)} {n(-20 * k)} '
                f'q{n(lw * 0.7)} 0 {n(lw * 0.68 - sg * 4 * k)} {n(20 * k)} z" {st(CLOTH[shoes], w)}/>')
        legs.append(f'<g id="leg-{side}">{leg}{shoe}</g>')
    skirt = "" if kind != "skirt" else poly(
        [(cx - hw, hy - 30 * k), (cx + hw, hy - 30 * k), (cx + hw + 18 * k, hy + (ay - hy) * 0.5), (cx - hw - 18 * k, hy + (ay - hy) * 0.5)], st(CLOTH["plum"], w))
    return legs, skirt


def extras(names: tuple, f: dict) -> str:
    out = []
    cx, cy, r = f["head"]
    sy, w, k = f["shoulder"], f["w"], f["k"]
    for name in names:
        if name == "glasses":
            gr, ex, ey = r * 0.22, r * 0.36, cy + 0.08 * r
            out.append(f'<g id="glasses"><circle cx="{n(cx - ex)}" cy="{n(ey)}" r="{n(gr)}" {ln(w)}/><circle cx="{n(cx + ex)}" cy="{n(ey)}" r="{n(gr)}" {ln(w)}/>'
                       f'<path d="M{n(cx - ex + gr)} {n(ey)} H{n(cx + ex - gr)}" {ln(w)}/></g>')
        elif name == "stethoscope":
            out.append(f'<path d="M{n(cx - 22 * k)} {n(sy - 2)} q-4 {n(44 * k)} {n(16 * k)} {n(58 * k)} M{n(cx + 22 * k)} {n(sy - 2)} q6 {n(36 * k)} -2 {n(54 * k)}" {ln(w)}/>'
                       f'<circle cx="{n(cx + 18 * k)}" cy="{n(sy + 58 * k)}" r="{n(w * 1.5)}" {st(CLOTH["cream"], w)}/>')
        elif name == "lanyard":
            out.append(f'<path d="M{n(cx - 12 * k)} {n(sy - 2)} L{n(cx)} {n(sy + 50 * k)} L{n(cx + 12 * k)} {n(sy - 2)}" {ln(w, A)}/>'
                       f'<rect x="{n(cx - 13 * k)}" y="{n(sy + 48 * k)}" width="{n(26 * k)}" height="{n(32 * k)}" rx="4" {st(CLOTH["cream"], w)}/>'
                       f'<rect x="{n(cx - 7 * k)}" y="{n(sy + 56 * k)}" width="{n(14 * k)}" height="{n(5 * k)}" {nf(A)}/>')
    return "".join(out)


def prop(kind: str | None, hx: float, hy: float, w: float, k: float) -> str:
    """A prop held in the left hand at (hx, hy), drawn before the hand so the fingers sit over it."""
    def box(x, y, bw, bh, fill, rx=3, sw=w):
        return f'<rect x="{n(hx + x * k)}" y="{n(hy + y * k)}" width="{n(bw * k)}" height="{n(bh * k)}" rx="{rx}" {st(fill, sw)}/>'
    if kind == "books":
        return box(-12, -38, 50, 14, "#7A9E7E") + box(-8, -24, 46, 14, D) + box(-14, -10, 54, 14, SECOND)
    if kind == "laptop":
        return box(-10, -42, 64, 44, "#C9C4BA", 5) + f'<circle cx="{n(hx + 22 * k)}" cy="{n(hy - 20 * k)}" r="{n(w * 1.3)}" {nf(A)}/>'
    if kind == "clipboard":
        return box(-8, -54, 44, 58, SECOND, 4) + box(-2, -44, 32, 40, CLOTH["cream"], 0) + box(6, -59, 16, 10, I, 2)
    if kind == "clicker":
        return box(-5, -30, 13, 30, I, 5) + f'<circle cx="{n(hx + 1.5 * k)}" cy="{n(hy - 22 * k)}" r="{n(w * 0.7)}" {nf(A)}/>'
    return ""


def build(style: str = "geo", role: str = "plain", skin: int = 2, hair_colour: str = "brown") -> str:
    r = ROLES[role]
    f = frame(style, r["body"])
    f["skin"] = sk = SKIN[skin]
    w, cx, (_, cy, hr) = f["w"], f["cx"], f["head"]
    legs, skirt = bottom(r["bottom"], f, r["shoes"])
    out = list(legs)
    if f["neck"]:
        out.append(f'<rect x="{n(cx - hr * 0.25)}" y="{n(cy + hr * 0.7)}" width="{n(hr * 0.5)}" height="{n(f["shoulder"] - cy - hr * 0.7 + 6)}" {st(sk, w)}/>')
    out += [skirt, top(r["top"], f), extras(tuple(e for e in r["extras"] if e != "glasses"), f)]
    body_colour, sleeve = TOPS[r["top"]]
    for side in "lr":
        pts = f["arms"][side]
        (sx, sy), (ex, ey), (wx, wy) = pts
        if sleeve:
            arm = limb(pts, f["aw"], sleeve, w)
        else:  # a short sleeve over the upper arm, skin below it: a round cap on the shoulder joint, so a raised arm turns
            # inside it instead of swinging a square end out of the shoulder; outlines first, fills over them, no inner seam
            ux, uy, half = ex - sx, ey - sy, f["aw"] * 0.5 + 4 * f["k"]
            size = (ux * ux + uy * uy) ** 0.5
            px, py = -uy / size * half, ux / size * half
            b = (sx + ux * 0.55, sy + uy * 0.55)
            quad = [(sx + px, sy + py), (b[0] + px, b[1] + py), (b[0] - px, b[1] - py), (sx - px, sy - py)]
            cap = f'<circle cx="{n(sx)}" cy="{n(sy)}" r="{n(half)}" '
            arm = (limb(pts, f["aw"], sk, w) + cap + st(body_colour, 2 * w) + "/>" + poly(quad, st(body_colour, 2 * w))
                   + cap + nf(body_colour) + "/>" + poly(quad, nf(body_colour)))
        hx, hy = wx, wy + f["aw"] * 0.3
        held = prop(r["prop"], hx, hy, w, f["k"]) if side == "l" else ""
        out.append(f'<g id="arm-{side}">{arm}{held}{hands(side, -1 if side == "l" else 1, hx, hy, f["aw"] * 0.58, sk, w)}</g>')
    ex, ey, er = hr * 0.36, cy + 0.08 * hr, max(2.5, hr * (0.12 if style == "chibi" else 0.1))
    ears = "".join(f'<circle cx="{n(cx + sg * hr)}" cy="{n(cy + 0.12 * hr)}" r="{n(hr * 0.18)}" {st(sk, w)}/>' for sg in (-1, 1))
    face = eyes(cx, ex, ey, er, w) + brows(cx, ex, cy, hr, w)
    mw = hr * 0.42
    smile = f"M{n(cx - mw / 2)} {n(cy + 0.42 * hr)} q{n(mw / 2)} {n(mw * 0.4)} {n(mw)} 0"
    head = (f'{ears}<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(hr)}" {st(sk, w)}/>{face}{mouths(smile, w)}'
            f'{hair(r["hair"], f, HAIR[hair_colour])}{extras(("glasses",) if "glasses" in r["extras"] else (), f)}')
    out.append(f'<g id="head">{head}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 {f["height"]}">\n' + "\n".join(o for o in out if o) + "\n</svg>\n"


def write(cast_dir: Path, name: str, style: str, role: str, skin: int, hair_colour: str) -> Path:
    meta = {"style": style, "role": role, "skin": skin, "hair": hair_colour, "concept": ROLES[role]["about"], "pivots": PIVOTS,
            "source": f"showhow person.py, style {style}, role {role}", "licence": CC0}
    return cast.write(cast_dir, name, build(style, role, skin, hair_colour), meta)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name")
    p.add_argument("--style", choices=sorted(STYLES), default="geo")
    p.add_argument("--role", choices=sorted(ROLES), default="plain")
    p.add_argument("--skin", type=int, choices=sorted(SKIN), default=2)
    p.add_argument("--hair", choices=sorted(HAIR), default="brown")
    p.add_argument("--out", type=Path, default=Path.home() / ".showhow" / "cast")
    a = p.parse_args(argv)
    print(f"wrote {write(a.out, a.name, a.style, a.role, a.skin, a.hair)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
