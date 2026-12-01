#!/usr/bin/env python3
"""Cast kits: check a character, and put characters into a composition's scenes (references/characters.md).

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/cast.py check <kit-dir>
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/cast.py inject <composition-dir> [--cast-dir <dir>]

A kit is a folder ~/.showhow/cast/<name>/ with character.svg (one <svg> with a viewBox; each movable part a <g id="<part>">,
"head" required) and cast.json ({"name": ..., "pivots": {"<part>": "<x>% <y>%"}, "source": ..., "licence": ...}).

A kit name is looked up in --cast-dir first, then in the starter cast shipped with the skill (assets/cast/: blob, robot, fox, person).
inject fills every <svg data-cast="<name>" id="<prefix>"> in index.html and compositions/*.html with that kit's drawing:
part ids become "<prefix>-<part>", the viewBox and data-pivots are set from the kit, and anything already inside is replaced,
so a re-run after editing a kit refreshes every scene. It exits 1 naming the file when a kit is missing or fails its check.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CAST = Path.home() / ".showhow" / "cast"
STARTERS = Path(__file__).resolve().parent.parent / "assets" / "cast"  # the CC0 starter cast: blob, robot, fox, person
PIVOT = re.compile(r"^-?\d+(\.\d+)?% -?\d+(\.\d+)?%$")
PLACEHOLDER = re.compile(r'(<svg\b[^>]*\bdata-cast="([\w-]+)"[^>]*>)(.*?)(</svg>)', re.S)


def load(kit: Path) -> tuple[str, str, dict]:
    """The kit's viewBox, its inner drawing and cast.json; raises ValueError with every problem."""
    problems = check(kit)
    if problems:
        raise ValueError("; ".join(problems))
    svg = (kit / "character.svg").read_text(encoding="utf-8")
    m = re.search(r"<svg\b[^>]*\bviewBox=\"([^\"]+)\"[^>]*>(.*)</svg>", svg, re.S)
    return m.group(1), re.sub(r"<!--.*?-->", "", m.group(2), flags=re.S).strip(), json.loads((kit / "cast.json").read_text(encoding="utf-8"))


def check(kit: Path) -> list[str]:
    out = []
    svg_p, meta_p = kit / "character.svg", kit / "cast.json"
    if not svg_p.is_file():
        return [f"{kit.name}: no character.svg"]
    svg = svg_p.read_text(encoding="utf-8")
    m = re.search(r"<svg\b[^>]*\bviewBox=\"([^\"]+)\"[^>]*>(.*)</svg>", svg, re.S)
    if not m:
        return [f"{kit.name}: character.svg needs one <svg> with a viewBox"]
    if len(m.group(1).split()) != 4:
        out.append(f"{kit.name}: viewBox needs four numbers")
    if re.search(r"<script|on\w+=|href=\"(?!#)", svg, re.I):
        out.append(f"{kit.name}: character.svg may hold only drawing, no scripts, handlers or outside links")
    parts = set(re.findall(r'<g\b[^>]*\bid="([\w-]+)"', m.group(2)))
    if "head" not in parts:
        out.append(f'{kit.name}: no <g id="head"> part')
    ids = re.findall(r'\bid="([^"]+)"', m.group(2))
    if len(ids) != len(set(ids)):
        out.append(f"{kit.name}: duplicate ids in character.svg")
    if not meta_p.is_file():
        out.append(f"{kit.name}: no cast.json")
        return out
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return out + [f"{kit.name}: cast.json does not parse ({e.msg})"]
    for key in ("name", "source", "licence"):
        if not str(meta.get(key, "")).strip():
            out.append(f"{kit.name}: cast.json needs {key!r}")
    for part, pivot in (meta.get("pivots") or {}).items():
        if part not in parts:
            out.append(f"{kit.name}: pivot for unknown part {part!r}")
        elif not PIVOT.match(str(pivot)):
            out.append(f"{kit.name}: pivot {part!r} must read like \"30% 6%\"")
    return out


def find(name: str, dirs: list[Path]) -> Path | None:
    """The first folder named `name` in dirs: your own kits win over the starters."""
    return next((d / name for d in dirs if (d / name).is_dir()), None)


def fill(html: str, cast_dirs: list[Path], where: str) -> tuple[str, int]:
    kits: dict[str, tuple[str, str, dict]] = {}

    def one(m: re.Match) -> str:
        open_tag, name, _old, close = m.groups()
        pid = re.search(r'\bid="([\w-]+)"', open_tag)
        if not pid:
            raise SystemExit(f"{where}: <svg data-cast=\"{name}\"> needs an id; part ids are prefixed with it")
        if name not in kits:
            kit = find(name, cast_dirs)
            if kit is None:
                raise SystemExit(f"{where}: no cast kit {name!r} in " + " or ".join(str(d) for d in cast_dirs))
            try:
                kits[name] = load(kit)
            except ValueError as e:
                raise SystemExit(f"{where}: cast kit {name!r} fails its check: {e}")
        vb, body, meta = kits[name]
        prefix = pid.group(1)
        body = re.sub(r'\bid="([\w-]+)"', lambda i: f'id="{prefix}-{i.group(1)}"', body)
        body = re.sub(r'url\(#([\w-]+)\)', lambda u: f"url(#{prefix}-{u.group(1)})", body)
        tag = re.sub(r'\s(viewBox|data-pivots)=("[^"]*"|\'[^\']*\')', "", open_tag)
        pivots = json.dumps(meta.get("pivots") or {}).replace("'", "&#39;")
        tag = tag[:-1] + f' viewBox="{vb}" data-pivots=\'{pivots}\'>'
        return f"{tag}{body}{close}"

    new, n = PLACEHOLDER.subn(one, html)
    return new, n


def inject(comp: Path, cast_dir: Path = CAST, starters: Path | None = STARTERS) -> int:
    files = [comp / "index.html", *sorted((comp / "compositions").glob("*.html"))]
    total = 0
    for f in files:
        if not f.is_file():
            continue
        html = f.read_text(encoding="utf-8")
        new, n = fill(html, [cast_dir] + ([starters] if starters else []), f.name)
        if n:
            f.write_text(new, encoding="utf-8")
            total += n
    return total


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("kit", type=Path)
    i = sub.add_parser("inject")
    i.add_argument("composition", type=Path)
    i.add_argument("--cast-dir", type=Path, default=CAST)
    a = p.parse_args(argv)
    if a.cmd == "check":
        problems = check(a.kit)
        print("\n".join(f"FAIL {x}" for x in problems) or "PASS")
        return 1 if problems else 0
    n = inject(a.composition, a.cast_dir)
    print(f"cast: {n} character(s) placed in {a.composition}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
