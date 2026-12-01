"""Write the starter cast kits next to this file (CC0): blob, robot, fox, person. Re-run after editing a drawing.

    python skills/showhow/assets/cast/make_starters.py

Colours come from the video's theme tokens, so a starter wears the brand kit it is staged with:
body var(--accent), outline var(--ink), face var(--paper), shading a 35% accent tint.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A, I, P = "var(--accent)", "var(--ink)", "var(--paper)"
T = "color-mix(in srgb, var(--accent) 35%, var(--paper))"


def s(fill, outline=True, w=6):
    return f'style="fill:{fill};' + (f'stroke:{I};stroke-width:{w};stroke-linejoin:round;stroke-linecap:round"' if outline else 'stroke:none"')


def line(w=6):
    return f'style="fill:none;stroke:{I};stroke-width:{w};stroke-linecap:round;stroke-linejoin:round"'


def legs(y, xl, xr, h=46, wdt=40):
    return (f'<g id="leg-l"><rect x="{xl}" y="{y}" width="{wdt}" height="{h}" rx="16" {s(A)}/></g>'
            f'<g id="leg-r"><rect x="{xr}" y="{y}" width="{wdt}" height="{h}" rx="16" {s(A)}/></g>')


def eyes(lx, rx, y, r=11):
    return f'<circle cx="{lx}" cy="{y}" r="{r}" {s(I, False)}/><circle cx="{rx}" cy="{y}" r="{r}" {s(I, False)}/>'


KITS = {
    "blob": {
        "concept": "A rounded body with dot eyes; no species or gender. For B2B SaaS, wellbeing, calm finance.",
        "pivots": {"arm-l": "80% 10%", "arm-r": "20% 10%", "leg-l": "50% 0%", "leg-r": "50% 0%", "head": "50% 100%"},
        "svg": legs(330, 96, 164) +
               f'<g id="head"><rect x="40" y="40" width="220" height="300" rx="110" {s(A)}/>'
               f'<ellipse cx="150" cy="300" rx="70" ry="22" {s(T, False)}/>{eyes(116, 184, 150)}'
               f'<path d="M124 196 q26 22 52 0" {line()}/></g>'
               f'<g id="arm-l"><rect x="12" y="170" width="44" height="96" rx="22" {s(A)}/></g>'
               f'<g id="arm-r"><rect x="244" y="170" width="44" height="96" rx="22" {s(A)}/></g>',
    },
    "robot": {
        "concept": "A box head with an antenna and a screen face. For dev tools, automation, back office. A guide, never the product's AI answering.",
        "pivots": {"arm-l": "70% 8%", "arm-r": "30% 8%", "leg-l": "50% 0%", "leg-r": "50% 0%", "antenna": "50% 100%", "head": "50% 100%"},
        "svg": legs(320, 104, 156) +
               f'<rect x="88" y="206" width="124" height="120" rx="18" {s(A)}/><circle cx="150" cy="262" r="16" {s(P)}/>'
               f'<g id="arm-l"><rect x="46" y="214" width="34" height="96" rx="17" {s(A)}/></g>'
               f'<g id="arm-r"><rect x="220" y="214" width="34" height="96" rx="17" {s(A)}/></g>'
               f'<g id="head"><g id="antenna"><path d="M150 64 V22" {line()}/><circle cx="150" cy="18" r="12" {s(A)}/></g>'
               f'<rect x="54" y="62" width="192" height="146" rx="26" {s(A)}/><rect x="76" y="84" width="148" height="100" rx="16" {s(T)}/>'
               f'<rect x="104" y="114" width="20" height="34" rx="8" {s(I, False)}/><rect x="176" y="114" width="20" height="34" rx="8" {s(I, False)}/></g>',
    },
    "fox": {
        "concept": "A small round-headed animal with ears and a tail (here a fox). For consumer apps, education, retail.",
        "pivots": {"arm-l": "70% 8%", "arm-r": "30% 8%", "leg-l": "50% 0%", "leg-r": "50% 0%", "tail": "10% 80%", "ear-l": "70% 100%", "ear-r": "30% 100%", "head": "50% 100%"},
        "svg": f'<g id="tail"><path d="M206 300 q70 -10 74 -90 q-46 10 -60 54 q-10 20 -30 24 z" {s(A)}/><path d="M262 226 q12 -12 18 -16 q-2 22 -12 34 z" {s(P, False)}/></g>' +
               legs(330, 106, 154, 40, 40) +
               f'<path d="M92 222 q-8 116 20 116 h76 q28 0 20 -116 z" {s(A)}/><path d="M118 250 q32 26 64 0 q0 70 -32 74 q-32 -4 -32 -74 z" {s(P, False)}/>'
               f'<g id="arm-l"><rect x="70" y="232" width="32" height="84" rx="16" {s(A)}/></g>'
               f'<g id="arm-r"><rect x="198" y="232" width="32" height="84" rx="16" {s(A)}/></g>'
               f'<g id="head"><g id="ear-l"><path d="M70 106 L84 26 L134 78 z" {s(A)}/><path d="M88 84 L92 50 L114 74 z" {s(T, False)}/></g>'
               f'<g id="ear-r"><path d="M230 106 L216 26 L166 78 z" {s(A)}/><path d="M212 84 L208 50 L186 74 z" {s(T, False)}/></g>'
               f'<circle cx="150" cy="140" r="92" {s(A)}/><ellipse cx="150" cy="186" rx="50" ry="34" {s(P, False)}/>'
               f'{eyes(118, 182, 132)}<ellipse cx="150" cy="172" rx="13" ry="9" {s(I, False)}/><path d="M150 181 v12 M138 196 q12 8 24 0" {line(5)}/></g>',
    },
    "person": {
        "concept": "A plain flat person: round head, hair tuft, bean torso. For training, onboarding, healthcare and education how-tos.",
        "pivots": {"arm-l": "70% 6%", "arm-r": "30% 6%", "leg-l": "50% 0%", "leg-r": "50% 0%", "hair": "50% 100%", "head": "50% 100%"},
        "svg": f'<g id="leg-l"><rect x="112" y="300" width="34" height="80" rx="14" {s(I)}/></g><g id="leg-r"><rect x="154" y="300" width="34" height="80" rx="14" {s(I)}/></g>'
               f'<path d="M96 196 q54 -26 108 0 l10 120 h-128 z" {s(A)}/>'
               f'<g id="arm-l"><rect x="66" y="204" width="32" height="104" rx="16" {s(A)}/><circle cx="82" cy="314" r="14" {s(P)}/></g>'
               f'<g id="arm-r"><rect x="202" y="204" width="32" height="104" rx="16" {s(A)}/><circle cx="218" cy="314" r="14" {s(P)}/></g>'
               f'<g id="head"><circle cx="150" cy="110" r="66" {s(P)}/>'
               f'<g id="hair"><path d="M84 112 q-4 -76 66 -78 q70 2 66 78 q-30 -40 -70 -36 q-30 4 -62 36 z" {s(I)}/></g>'
               f'{eyes(126, 174, 118, 8)}<path d="M134 146 q16 14 32 0" {line(5)}/></g>',
    },
}

for name, k in KITS.items():
    d = HERE / name
    d.mkdir(exist_ok=True)
    (d / "character.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400">\n{k["svg"]}\n</svg>\n', encoding="utf-8")
    meta = {"name": name.capitalize(), "concept": k["concept"], "pivots": k["pivots"],
            "source": "showhow starter cast (docs/research/business-characters.md)", "licence": "CC0 1.0: copy, change and use it as your own"}
    (d / "cast.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("wrote", d)
