"""Write every starter cast kit next to this file (CC0): blob, robot, fox, bear, owl, and the Geometric people
(person, librarian, developer, nurse, presenter) from scripts/person.py. Re-run after editing a drawing or a role;
test_person.py fails when the committed kits differ from a fresh build.

    python skills/showhow/assets/cast/make_starters.py

The mascots' colours come from the video's theme tokens in person.py, so they wear the brand kit they are staged with:
body var(--accent), outline var(--ink), face var(--paper), shading a 35% accent tint. The people keep person.py's palette.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import cast  # noqa: E402
import person  # noqa: E402
from person import A, CC0, HIDE, I, P, T, ln, mouths, nf, st  # noqa: E402

# name: (role, skin, hair), so the starter people differ in skin and hair as well as in shape and clothes
PEOPLE = {"person": ("plain", 3, "brown"), "librarian": ("librarian", 1, "grey"), "developer": ("developer", 2, "red"),
          "nurse": ("nurse", 5, "black"), "presenter": ("presenter", 4, "black")}


def s(fill, outline=True, w=6):
    return st(fill, w) if outline else nf(fill)


def line(w=6):
    return ln(w)


def legs(y, xl, xr, h=46, wdt=40):
    return (f'<g id="leg-l"><rect x="{xl}" y="{y}" width="{wdt}" height="{h}" rx="16" {s(A)}/></g>'
            f'<g id="leg-r"><rect x="{xr}" y="{y}" width="{wdt}" height="{h}" rx="16" {s(A)}/></g>')


def eyes(lx, rx, y, r=11):
    return f'<g id="eyes"><circle cx="{lx}" cy="{y}" r="{r}" {s(I, False)}/><circle cx="{rx}" cy="{y}" r="{r}" {s(I, False)}/></g>'


BROWN, EAR, MUZZLE, BLUSH = "#B07A4F", "#D9A97B", "#F3E2CC", "#F2A0A0"  # the mascots' own fur, so they stay themselves in any brand
FEATHER, WING, BELLY, BEAK = "#8C6F5A", "#6E5546", "#EADCC4", "#E8A93A"

KITS = {
    "blob": {
        "concept": "A rounded body with dot eyes; no species or gender. For B2B SaaS, wellbeing, calm finance.",
        "pivots": {"arm-l": "80% 10%", "arm-r": "20% 10%", "leg-l": "50% 0%", "leg-r": "50% 0%", "head": "50% 100%"},
        "svg": legs(330, 96, 164) +
               f'<g id="head"><rect x="40" y="40" width="220" height="300" rx="110" {s(A)}/>'
               f'<ellipse cx="150" cy="300" rx="70" ry="22" {s(T, False)}/>{eyes(116, 184, 150)}'
               f'{mouths("M124 196 q26 22 52 0", 6)}</g>'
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
               f'<g id="eyes"><rect x="104" y="114" width="20" height="34" rx="8" {s(I, False)}/><rect x="176" y="114" width="20" height="34" rx="8" {s(I, False)}/></g>'
               f'{mouths("M134 164 q16 10 32 0", 5)}</g>',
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
               f'{eyes(118, 182, 132)}<ellipse cx="150" cy="172" rx="13" ry="9" {s(I, False)}/><path d="M150 181 v12" {line(5)}/>{mouths("M138 196 q12 8 24 0", 5)}</g>',
    },
    # showhow's own chibi mascots: warm fur of their own, the brand accent on what they wear
    "bear": {
        "concept": "showhow's chibi bear: a big round head, small body, a neckerchief in the brand accent. Friendly guide for any video.",
        "pivots": {"head": "50% 95%", "ear-l": "70% 80%", "ear-r": "30% 80%", "arm-l": "70% 10%", "arm-r": "30% 10%", "leg-l": "50% 0%", "leg-r": "50% 0%", "kerchief": "50% 0%"},
        "svg": f'<g id="leg-l"><rect x="104" y="330" width="40" height="52" rx="18" {s(BROWN)}/><ellipse cx="124" cy="374" rx="16" ry="8" {s(MUZZLE, False)}/></g>'
               f'<g id="leg-r"><rect x="156" y="330" width="40" height="52" rx="18" {s(BROWN)}/><ellipse cx="176" cy="374" rx="16" ry="8" {s(MUZZLE, False)}/></g>'
               f'<path d="M98 236 q-14 104 22 106 h60 q36 -2 22 -106 z" {s(BROWN)}/><ellipse cx="150" cy="298" rx="36" ry="34" {s(MUZZLE, False)}/>'
               f'<g id="arm-l"><path d="M100 248 q-30 6 -36 44 q-4 22 14 24 q16 0 20 -20 l12 -32 z" {s(BROWN)}/></g>'
               f'<g id="arm-r"><path d="M200 248 q30 6 36 44 q4 22 -14 24 q-16 0 -20 -20 l-12 -32 z" {s(BROWN)}/></g>'
               f'<g id="kerchief"><path d="M104 232 q46 18 92 0 l-46 52 z" {s(A)}/></g>'
               f'<g id="head"><g id="ear-l"><circle cx="72" cy="64" r="36" {s(BROWN)}/><circle cx="76" cy="68" r="19" {s(EAR, False)}/></g>'
               f'<g id="ear-r"><circle cx="228" cy="64" r="36" {s(BROWN)}/><circle cx="224" cy="68" r="19" {s(EAR, False)}/></g>'
               f'<ellipse cx="150" cy="138" rx="104" ry="96" {s(BROWN)}/>'
               f'<ellipse cx="96" cy="164" rx="15" ry="9" {s(BLUSH, False)}/><ellipse cx="204" cy="164" rx="15" ry="9" {s(BLUSH, False)}/>'
               f'<g id="eyes"><circle cx="112" cy="132" r="13" {s(I, False)}/><circle cx="188" cy="132" r="13" {s(I, False)}/><circle cx="108" cy="127" r="4.5" {s("#FFFFFF", False)}/><circle cx="184" cy="127" r="4.5" {s("#FFFFFF", False)}/></g>'
               f'<ellipse cx="150" cy="176" rx="38" ry="28" {s(MUZZLE, False)}/><ellipse cx="150" cy="164" rx="13" ry="9" {s(I, False)}/>'
               f'<path d="M150 173 v8" {line(5)}/>{mouths("M138 186 q12 8 24 0", 5)}</g>',
    },
    "owl": {
        "concept": "showhow's chibi owl, the teacher: ear tufts, big round eyes, wings that point, a bow tie in the brand accent.",
        "pivots": {"head": "50% 100%", "ear-l": "80% 100%", "ear-r": "20% 100%", "arm-l": "80% 10%", "arm-r": "20% 10%", "leg-l": "50% 0%", "leg-r": "50% 0%", "bowtie": "50% 50%"},
        "svg": f'<g id="leg-l"><path d="M100 380 q4 -22 24 -22 q20 0 24 22 z" {s(BEAK)}/></g>'
               f'<g id="leg-r"><path d="M152 380 q4 -22 24 -22 q20 0 24 22 z" {s(BEAK)}/></g>'
               f'<path d="M150 52 C246 52 262 170 256 246 C250 326 212 366 150 366 C88 366 50 326 44 246 C38 170 54 52 150 52 z" {s(FEATHER)}/>'
               f'<ellipse cx="150" cy="286" rx="72" ry="68" {s(BELLY, False)}/>'
               + "".join(f'<path d="M{x} {y} q8 8 16 0" {line(4)}/>' for x, y in ((116, 262), (142, 262), (168, 262), (128, 288), (154, 288), (142, 314)))
               + f'<g id="arm-l"><path d="M54 190 q-38 54 -16 128 q30 -12 48 -60 z" {s(WING)}/></g>'
               f'<g id="arm-r"><path d="M246 190 q38 54 16 128 q-30 -12 -48 -60 z" {s(WING)}/></g>'
               f'<g id="bowtie"><path d="M150 228 l-30 -16 v32 z M150 228 l30 -16 v32 z" {s(A)}/><circle cx="150" cy="228" r="8" {s(A)}/></g>'
               f'<g id="head"><g id="ear-l"><path d="M70 84 L58 22 L114 62 z" {s(FEATHER)}/></g><g id="ear-r"><path d="M230 84 L242 22 L186 62 z" {s(FEATHER)}/></g>'
               f'<circle cx="106" cy="146" r="50" {s(BELLY)}/><circle cx="194" cy="146" r="50" {s(BELLY)}/>'
               f'<g id="eyes"><circle cx="106" cy="146" r="30" {s("#FFFFFF")}/><circle cx="194" cy="146" r="30" {s("#FFFFFF")}/>'
               f'<circle cx="110" cy="148" r="15" {s(I, False)}/><circle cx="190" cy="148" r="15" {s(I, False)}/><circle cx="105" cy="142" r="5" {s("#FFFFFF", False)}/><circle cx="185" cy="142" r="5" {s("#FFFFFF", False)}/></g>'
               f'<ellipse cx="72" cy="196" rx="15" ry="9" {s(BLUSH, False)}/><ellipse cx="228" cy="196" rx="15" ry="9" {s(BLUSH, False)}/>'
               # a beak has no frown: closed for smile, flat and frown, open for open
               + "".join(f'<g id="mouth-{m}"{"" if m == "smile" else HIDE}><path d="M150 170 l-14 10 l14 24 l14 -24 z" {s(BEAK)}/></g>' for m in ("smile", "flat", "frown"))
               + f'<g id="mouth-open" opacity="0"><path d="M150 166 l-15 12 h30 z" {s(BEAK)}/><ellipse cx="150" cy="186" rx="10" ry="7" {s(I, False)}/>'
               f'<path d="M140 192 h20 l-10 14 z" {s(BEAK)}/></g></g>',
    },
}

def build_all(out: Path) -> list[Path]:
    kits = [cast.write(out, name, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400">\n{k["svg"]}\n</svg>\n',
                       {"concept": k["concept"], "pivots": k["pivots"],
                        "source": "showhow starter cast (docs/research/business-characters.md)", "licence": CC0})
            for name, k in KITS.items()]
    return kits + [person.write(out, name, "geo", role, skin, hair) for name, (role, skin, hair) in PEOPLE.items()]


if __name__ == "__main__":
    for d in build_all(HERE):
        print("wrote", d)
