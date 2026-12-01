#!/usr/bin/env python3
"""Build a person cast kit from a style, a role and a few looks (references/characters.md, "People").

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/person.py <name> [--style geo|chibi|line] [--role <role>]
      [--skin 1-5] [--hair <colour name>] [--out <cast-dir>]

Writes <cast-dir>/<name>/character.svg and cast.json (default ~/.showhow/cast), ready for cast.py inject and the moves.
A role is a recipe of layers on one base body: hair, top, accessories and a prop held in the left hand.
Clothes take the video's theme (--accent, a tint, --ink, --paper), so a person wears the brand kit it is staged with;
skin and hair come from the small palettes below. Add a role by adding a ROLES entry, and a layer by adding a function.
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

# One base body per style. Coordinates are in a 300-wide viewBox, feet on the bottom edge.
STYLES = {
    "geo": dict(  # Geometric, the default: about 3 heads tall, circles, rounded rects and pill limbs
        w=5, head=(150, 96, 56), neck=(136, 146, 28, 26), torso=(100, 200, 166, 306), torso_d="M100 166 q50 -16 100 0 l8 140 h-116 z", panel=40,
        arm_l="M100 172 q-22 4 -24 28 l-6 100 q0 16 16 16 q14 0 16 -16 l10 -96 z", hand_l=(86, 324, 15),
        arm_r="M200 172 q22 4 24 28 l6 100 q0 16 -16 16 q-14 0 -16 -16 l-10 -96 z", hand_r=(214, 324, 15),
        legs=((112, 300, 36, 132), (152, 300, 36, 132)), shoes=((126, 436, 26, 12), (172, 436, 26, 12)),
        eyes=((130, 96), (170, 96)), eye_r=6, mouth="M136 120 q14 12 28 0", height=470),
    "chibi": dict(  # Chibi: about 2 heads tall, the most readable small, the most mascot-like
        w=5.5, head=(150, 134, 86), neck=None, torso=(108, 192, 216, 328), torso_d="M108 216 q42 -14 84 0 l10 112 h-104 z", panel=40,
        arm_l="M108 222 q-24 4 -28 30 l-6 56 q0 14 14 14 q12 0 14 -14 l10 -52 z", hand_l=(88, 322, 13),
        arm_r="M192 222 q24 4 28 30 l6 56 q0 14 -14 14 q-12 0 -14 -14 l-10 -52 z", hand_r=(212, 322, 13),
        legs=((116, 322, 32, 70), (152, 322, 32, 70)), shoes=((130, 396, 24, 11), (170, 396, 24, 11)),
        eyes=((124, 142), (176, 142)), eye_r=10, mouth="M136 174 q14 12 28 0", height=420),
    "line": dict(  # Editorial line: about 5 heads tall, thin line, calm and corporate
        w=3.5, head=(150, 72, 38), neck=(141, 104, 18, 20), torso=(112, 188, 122, 292), torso_d="M112 122 q38 -12 76 0 l12 170 h-100 z", panel=36,
        arm_l="M112 128 q-16 4 -18 22 l-10 130 q0 10 10 10 q10 0 12 -10 l14 -126 z", hand_l=(98, 296, 10),
        arm_r="M188 128 q16 4 18 22 l10 130 q0 10 -10 10 q-10 0 -12 -10 l-14 -126 z", hand_r=(202, 296, 10),
        legs=((116, 286, 30, 168), (154, 286, 30, 168)), shoes=((128, 458, 22, 9), (172, 458, 22, 9)),
        eyes=((137, 72), (163, 72)), eye_r=4, mouth="M140 88 q10 8 20 0", height=480),
}

ROLES = {
    "plain": dict(hair="short", top="tee", extras=(), prop=None, about="A plain person: the base to dress yourself."),
    "librarian": dict(hair="bun", top="cardigan", extras=("glasses",), prop="books", about="Cardigan, glasses and a stack of books."),
    "developer": dict(hair="messy", top="hoodie", extras=(), prop="laptop", about="Hoodie and a laptop."),
    "nurse": dict(hair="bun", top="scrubs", extras=("stethoscope",), prop="clipboard", about="Scrubs, a stethoscope and a clipboard; no cross symbols (a protected emblem)."),
    "presenter": dict(hair="side", top="blazer", extras=("lanyard",), prop="clicker", about="Blazer, a lanyard badge and a slide clicker."),
}
PIVOTS = {"head": "50% 95%", "hair": "50% 100%", "arm-l": "70% 8%", "arm-r": "30% 8%", "leg-l": "50% 0%", "leg-r": "50% 0%"}


def st(fill: str, w: float) -> str:
    return f'style="fill:{fill};stroke:{I};stroke-width:{w};stroke-linejoin:round;stroke-linecap:round"'


def ln(w: float, c: str = I) -> str:
    return f'style="fill:none;stroke:{c};stroke-width:{w};stroke-linecap:round;stroke-linejoin:round"'


def nf(fill: str) -> str:
    return f'style="fill:{fill};stroke:none"'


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


# ---- layers ----------------------------------------------------------------------------------------------------------
def hair(kind: str, s: dict, colour: str) -> str:
    hx, hy, r = s["head"]
    w = s["w"]
    cap = f'M{hx - r - 3} {hy + 4} q-5 -{r + 20} {r + 3} -{r + 20} q{r + 8} 0 {r + 3} {r + 20} q-{r // 2} -{r // 2} -{r + 3} -{r // 2} q-{r // 2} 0 -{r + 3} {r // 2} z'
    shape = {
        "short": f'<path d="{cap}" {st(colour, w)}/>',
        "bun": f'<circle cx="{hx}" cy="{hy - r - 10}" r="{r * 0.36:.0f}" {st(colour, w)}/><path d="{cap}" {st(colour, w)}/>',
        "messy": f'<path d="{cap}" {st(colour, w)}/><path d="M{hx - r * 0.5:.0f} {hy - r - 12} l{r * 0.2:.0f} -{r * 0.35:.0f} l{r * 0.2:.0f} {r * 0.3:.0f} l{r * 0.25:.0f} -{r * 0.4:.0f} l{r * 0.2:.0f} {r * 0.4:.0f}" {st(colour, w)}/>',
        "side": f'<path d="{cap}" {st(colour, w)}/><path d="M{hx - r * 0.2:.0f} {hy - r - 16} q{r * 0.9:.0f} {r * 0.1:.0f} {r * 1.05:.0f} {r * 0.75:.0f}" {ln(w * 0.7, P)}/>',
    }[kind]
    return f'<g id="hair">{shape}</g>'


def top(kind: str, s: dict) -> str:
    x0, x1, y0, y1 = s["torso"]
    w, pw, d = s["w"], s["panel"], s["torso_d"]
    def fronts(colour: str) -> str:
        h = y1 - y0
        return (f'<path d="M{x0} {y0} q22 -6 36 -4 l-4 {h} h-{pw} z" {st(colour, w)}/>'
                f'<path d="M{x1} {y0} q-22 -6 -36 -4 l4 {h} h{pw} z" {st(colour, w)}/>')
    cx = (x0 + x1) / 2
    if kind == "tee":
        return f'<path d="{d}" {st(A, w)}/>'
    if kind == "cardigan":
        buttons = "".join(f'<circle cx="{x0 + 42}" cy="{y0 + 30 + k * (y1 - y0 - 50) / 2:.0f}" r="{w * 0.8:.1f}" {nf(I)}/>' for k in range(3))
        return f'<path d="{d}" {st("#F7F2EC", w)}/>{fronts(A)}{buttons}'
    if kind == "hoodie":
        strings = f'<path d="M{cx - 10} {y0 + 4} v{(y1 - y0) * 0.3:.0f} M{cx + 10} {y0 + 4} v{(y1 - y0) * 0.3:.0f}" {ln(w * 0.7, P)}/>'
        pocket = f'<path d="M{cx - 30} {y1 - 44} h60 l8 30 h-76 z" {st(D, w * 0.8)}/>'
        hood = f'<path d="M{cx - 42} {y0 + 2} q42 26 84 0" {st(D, w)}/>'
        return f'<path d="{d}" {st(A, w)}/>{hood}{pocket}{strings}'
    if kind == "scrubs":
        v = f'<path d="M{cx - 18} {y0 - 2} L{cx} {y0 + 30} L{cx + 18} {y0 - 2} z" {st(P, w * 0.8)}/>'
        pocket = f'<rect x="{x1 - 40}" y="{y0 + 40}" width="24" height="22" rx="3" {st(T, w * 0.8)}/>'
        return f'<path d="{d}" {st(T, w)}/>{v}{pocket}'
    if kind == "blazer":
        return f'<path d="{d}" {st("#F7F2EC", w)}/>{fronts(D)}'
    raise ValueError(kind)


def extras(names: tuple, s: dict) -> str:
    out = []
    hx, hy, r = s["head"]
    x0, x1, y0, y1 = s["torso"]
    w = s["w"]
    (ex0, ey), (ex1, _) = s["eyes"]
    for name in names:
        if name == "glasses":
            gr = s["eye_r"] * 2.4
            out.append(f'<g id="glasses"><circle cx="{ex0}" cy="{ey}" r="{gr:.0f}" {ln(w * 0.8)}/><circle cx="{ex1}" cy="{ey}" r="{gr:.0f}" {ln(w * 0.8)}/>'
                       f'<path d="M{ex0 + gr:.0f} {ey} H{ex1 - gr:.0f}" {ln(w * 0.8)}/></g>')
        elif name == "stethoscope":
            cx = (x0 + x1) / 2
            out.append(f'<path d="M{cx - 26} {y0 + 2} q-6 40 14 56 M{cx + 26} {y0 + 2} q8 34 -4 52" {ln(w * 0.8)}/><circle cx="{cx + 22}" cy="{y0 + 58}" r="{w * 1.6:.0f}" {st(P, w * 0.7)}/>')
        elif name == "lanyard":
            cx = (x0 + x1) / 2
            out.append(f'<path d="M{cx - 14} {y0} L{cx} {y0 + 46} L{cx + 14} {y0}" {ln(w * 0.7, A)}/><rect x="{cx - 14}" y="{y0 + 44}" width="28" height="34" rx="4" {st(P, w * 0.8)}/>'
                       f'<rect x="{cx - 8}" y="{y0 + 52}" width="16" height="5" {nf(A)}/>')
    return "".join(out)


def prop(kind: str | None, hx: float, hy: float, w: float) -> str:
    if kind == "books":
        return (f'<rect x="{hx - 14}" y="{hy - 40}" width="62" height="16" rx="3" {st("#7A9E7E", w)}/>'
                f'<rect x="{hx - 10}" y="{hy - 24}" width="58" height="16" rx="3" {st(D, w)}/>'
                f'<rect x="{hx - 16}" y="{hy - 8}" width="66" height="16" rx="3" {st("#C9A04A", w)}/>')
    if kind == "laptop":
        return f'<rect x="{hx - 16}" y="{hy - 44}" width="66" height="46" rx="6" {st("#C9C4BA", w)}/><circle cx="{hx + 17}" cy="{hy - 21}" r="{w * 1.2:.0f}" {nf(A)}/>'
    if kind == "clipboard":
        return (f'<rect x="{hx - 10}" y="{hy - 52}" width="48" height="62" rx="4" {st("#C9A04A", w)}/><rect x="{hx - 4}" y="{hy - 42}" width="36" height="44" {st(P, w * 0.6)}/>'
                f'<rect x="{hx + 6}" y="{hy - 58}" width="16" height="10" rx="2" {st(I, w * 0.6)}/>')
    if kind == "clicker":
        return f'<rect x="{hx - 6}" y="{hy - 30}" width="14" height="30" rx="5" {st(I, w)}/><circle cx="{hx + 1}" cy="{hy - 22}" r="{w * 0.7:.1f}" {nf(A)}/>'
    return ""


def build(style: str = "geo", role: str = "plain", skin: int = 2, hair_colour: str = "brown") -> str:
    s, r = STYLES[style], ROLES[role]
    w, sk, hc = s["w"], SKIN[skin], HAIR[hair_colour]
    out = []
    for side, (x, y, lw, lh), (sx, sy, srx, sry) in zip("lr", s["legs"], s["shoes"]):
        out.append(f'<g id="leg-{side}"><rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="{min(16, lw / 2)}" {st(I if style != "chibi" else A, w)}/>'
                   f'<ellipse cx="{sx}" cy="{sy}" rx="{srx}" ry="{sry}" {st(I, w)}/></g>')
    if s["neck"]:
        x, y, nw, nh = s["neck"]
        out.append(f'<rect x="{x}" y="{y}" width="{nw}" height="{nh}" {st(sk, w)}/>')
    out.append(top(r["top"], s))
    out.append(extras(tuple(e for e in r["extras"] if e != "glasses"), s))
    sleeve = D if r["top"] == "blazer" else (T if r["top"] == "scrubs" else A)
    for side in "lr":
        hx, hy, hr = s[f"hand_{side}"]
        held = prop(r["prop"], hx, hy, w) if side == "l" else ""
        out.append(f'<g id="arm-{side}"><path d="{s[f"arm_{side}"]}" {st(sleeve, w)}/>{held}<circle cx="{hx}" cy="{hy}" r="{hr}" {st(sk, w)}/></g>')
    hx, hy, hr = s["head"]
    face = '<g id="eyes">' + "".join(f'<circle cx="{ex}" cy="{ey}" r="{s["eye_r"]}" {nf(I)}/>' for ex, ey in s["eyes"]) + "</g>"
    head = (f'<circle cx="{hx}" cy="{hy}" r="{hr}" {st(sk, w)}/>{face}{mouths(s["mouth"], w)}'
            f'{hair(r["hair"], s, hc)}{extras(("glasses",) if "glasses" in r["extras"] else (), s)}')
    out.append(f'<g id="head">{head}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 {s["height"]}">\n' + "\n".join(out) + "\n</svg>\n"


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
