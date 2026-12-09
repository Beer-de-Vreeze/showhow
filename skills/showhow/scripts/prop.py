#!/usr/bin/env python3
"""Props and sets for scenario scenes: check one, and put props and the set into a composition (references/characters.md, "Props and the office set").

  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/prop.py check <prop-or-set-dir>
  uv run --project <skill-dir>/scripts python <skill-dir>/scripts/prop.py inject <composition-dir>

A prop is a folder <name>/ with prop.svg and prop.json ({"name": <the folder name>, "states": ["unlocked", "locked"],
"anchors": {"rest": [x, y], "hold": [x, y]}, "source": ..., "licence": ..., optional "spoken": ["screen"], the names a
narration may call it besides its own, for P-described's focus check}). prop.svg is one <svg viewBox="0 0 <w> <h>">
drawn front-facing in set pixels, with a <g id="state-<state>"> per state (the first shown, the others opacity="0") and a
<g id="shadow"> holding its soft contact shadow, at least one filled shape. "rest" is the point that sits on a surface,
"hold" where a hand holds it.
A set is a folder <name>/ with set.svg (a <g id="back"> behind everything and a <g id="front"> in front) and set.json
({"name", "props": [the set's prop library], "slots": {"<slot>": [x, y]}, "source", "licence"}); set and slot names are
lower-case letters, digits and hyphens.
The drawing contract, for both: filled shapes only (every shape and every <text> has its own fill, an inherited one does not
count; a stroke with no fill fails), colours only from the theme tokens var(--paper) var(--ink) var(--accent) var(--muted)
and color-mix() tints of them (never a hex, an rgb(), a colour name or an empty value), and cast.py's rule: no scripts,
event handlers, foreignObject or outside links.
This module owns both formats: write(), check(), load(), load_set() and find() (a prop name to its folder); nothing else
reads prop.json or set.json.

inject fills, in index.html and compositions/*.html:
  <svg data-set="office" data-set-layer="back|front" id="..."></svg>  that layer of the set, its box at 0,0 in set pixels
  <svg data-prop="monitor" data-state="unlocked" data-slot="desk-centre" id="s4m"></svg>
      the prop's drawing, ids prefixed with the placeholder's id (s4m-state-locked), only data-state shown (default the
      first state), data-states listing them all for kit.state; with data-slot, its rest anchor placed on that slot.
      The prop comes from the library, else from a per-video prop in <composition>/props/<name>/ (the library wins).
The set's layers and its slotted props share one positioned container in set pixels; inject owns their style attribute.
One set per file. It exits 1 naming the file when a prop, set, state or slot is unknown or fails its check, or a
placeholder is self-closing (<svg data-prop="monitor" id="m"/>).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from cast import SVG, no_self_closing, prefix_ids, unsafe

SKILL = Path(__file__).resolve().parent.parent
LIBRARY = SKILL / "assets" / "props"  # drawn by assets/props/make_props.py
SETS = SKILL / "assets" / "sets"  # likewise
PROPS = "props"  # a per-video prop's folder in its composition: <composition>/props/<name>/
SHAPE = re.compile(r"<(path|rect|circle|ellipse|polygon|polyline|line|text)\b([^>]*?)/?>")
PAINT = re.compile(r'\b(fill|stroke|stop-color|color)\s*(?:=\s*"([^"]*)"|:\s*([^;"]+))')
# What a theme colour may be made of once the tokens are taken out: color-mix() syntax and percentages, nothing else.
TINT = re.compile(r"var\(--(paper|ink|accent|muted)\)|color-mix\(in (srgb|oklab)|[\d.%,()\s]")
PROP_PH = re.compile(r'(<svg\b[^>]*\bdata-prop="([\w-]+)"[^>]*>)(.*?)(</svg>)', re.S)
SET_PH = re.compile(r'(<svg\b[^>]*\bdata-set="([\w-]+)"[^>]*>)(.*?)(</svg>)', re.S)
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def group(body: str, gid: str) -> str | None:
    """The inside of <g id="gid"> in a drawing, nested groups and all; None when there is none."""
    m = re.search(rf'<g\b[^>]*\bid="{re.escape(gid)}"[^>]*>', body)
    if not m:
        return None
    depth = 1
    for t in re.finditer(r"<g\b[^>]*?(/?)>|</g>", body[m.end():]):
        depth += 0 if t.group(1) else (-1 if t.group(0) == "</g>" else 1)
        if depth == 0:
            return body[m.end():m.end() + t.start()]
    return None


def drawing(name: str, svg: str) -> tuple[list[float], str, list[str]]:
    """The viewBox, the drawing inside and the contract problems of one prop or set SVG."""
    m = SVG.search(svg)
    if not m:
        return [], "", [f"{name}: needs one <svg> with a viewBox"]
    out = []
    try:
        vb = [float(v) for v in m.group(1).replace(",", " ").split()]
    except ValueError:
        vb = []
    if len(vb) != 4 or vb[:2] != [0, 0] or min(vb[2:]) <= 0:
        out.append(f'{name}: viewBox must read "0 0 <width> <height>"')
    if unsafe(svg):
        out.append(f"{name}: may hold only drawing, no scripts, handlers, foreignObject or outside links (href, src, @import, url())")
    body = m.group(2)
    for p in PAINT.finditer(body):
        v = (p.group(3) if p.group(2) is None else p.group(2)).strip()  # fill="" is an empty group 2, not a missing one
        if v != "none" and (not v or TINT.sub("", v)):
            out.append(f"{name}: colour {v!r} is not a theme token: use var(--paper), var(--ink), var(--accent), var(--muted) or a color-mix() of them, never a hex")
    for s in SHAPE.finditer(body):
        fill = re.search(r'\bfill\s*(?:=\s*"([^"]*)"|:\s*([^;"]+))', s.group(2))
        if not fill or (fill.group(2) if fill.group(1) is None else fill.group(1)).strip() in ("", "none"):
            out.append(f"{name}: shape <{s.group(1)}{s.group(2)[:60]}> has no fill of its own (an inherited fill from a group does not count): give every shape its own fill, never a bare stroke")
    ids = re.findall(r'\bid="([^"]+)"', body)
    if len(ids) != len(set(ids)):
        out.append(f"{name}: duplicate ids")
    return vb, body, out


def _meta(path: Path, name: str) -> tuple[dict, list[str]]:
    if not path.is_file():
        return {}, [f"{name}: no {path.name}"]
    try:
        meta = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return {}, [f"{name}: {path.name} does not parse ({e.msg})"]
    if not isinstance(meta, dict):
        return {}, [f"{name}: {path.name} must be an object"]
    return meta, [f"{name}: {path.name} needs {k!r}" for k in ("name", "source", "licence") if not str(meta.get(k, "")).strip()]


def _point(v) -> bool:
    return isinstance(v, list) and len(v) == 2 and all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in v)


def check(folder: Path) -> list[str]:
    """Every problem with a prop folder, or with a set folder (one holding set.json)."""
    if (folder / "set.json").is_file() or (folder / "set.svg").is_file():
        return check_set(folder)
    name = folder.name
    if not (folder / "prop.svg").is_file():
        return [f"{name}: no prop.svg"]
    _, body, out = drawing(name, (folder / "prop.svg").read_text(encoding="utf-8"))
    shadow = group(body, "shadow") if body else ""
    if shadow is None:
        out.append(f'{name}: no <g id="shadow">, the soft contact shadow under the prop')
    elif body and not SHAPE.search(shadow):
        out.append(f'{name}: <g id="shadow"> is empty: draw the soft contact shadow in it as a filled shape')
    meta, problems = _meta(folder / "prop.json", name)
    out += problems
    if not meta:
        return out
    states = meta.get("states")
    if not (isinstance(states, list) and states and all(isinstance(s, str) and NAME.match(s) for s in states)):
        out.append(f'{name}: states must be a list of names like ["unlocked", "locked"]')
    else:
        out += [f'{name}: no <g id="state-{s}"> for state {s!r}' for s in states if group(body, f"state-{s}") is None]
    anchors = meta.get("anchors")
    if not isinstance(anchors, dict) or "rest" not in anchors:
        out.append(f'{name}: anchors must be an object with "rest", like {{"rest": [60, 120], "hold": [60, 40]}}')
    else:
        out += [f"{name}: anchor {k!r} must be [x, y]" for k, v in anchors.items() if not _point(v)]
    spoken = meta.get("spoken", [])
    if not (isinstance(spoken, list) and all(isinstance(s, str) and s.strip() for s in spoken)):
        out.append(f'{name}: spoken must be a list of the names a narration may use for it, like ["screen"]')
    return out


def check_set(folder: Path, library: Path = LIBRARY) -> list[str]:
    name = folder.name
    if not (folder / "set.svg").is_file():
        return [f"{name}: no set.svg"]
    _, body, out = drawing(name, (folder / "set.svg").read_text(encoding="utf-8"))
    out += [f'{name}: no <g id="{g}"> layer' for g in ("back", "front") if body and group(body, g) is None]
    meta, problems = _meta(folder / "set.json", name)
    out += problems
    if not meta:
        return out
    props, slots = meta.get("props"), meta.get("slots")
    if not isinstance(props, list) or not props:
        out.append(f"{name}: props must list the set's props")
    else:
        out += [f"{name}: prop {p!r} is not in the library ({library})" for p in props if not (library / str(p) / "prop.json").is_file()]
    if not isinstance(slots, dict) or not slots:
        out.append(f'{name}: slots must be an object like {{"desk-centre": [1100, 650]}}')
    else:
        out += [f"{name}: slot {k!r} must be [x, y]" for k, v in slots.items() if not _point(v)]
        out += [f"{name}: slot {k!r} must be a name like desk-left (lower-case letters, digits, hyphens)" for k in slots if not NAME.match(k)]
    return out


def _write(folder: Path, files: dict[str, str]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for f, text in files.items():
        (folder / f).write_text(text, encoding="utf-8")
    problems = check(folder)
    if problems:
        raise ValueError("; ".join(problems))
    return folder


def write(library: Path, name: str, svg: str, meta: dict) -> Path:
    """Write prop `name` (prop.svg and prop.json, whose name is the folder name); raises ValueError with every problem."""
    return _write(library / name, {"prop.svg": svg, "prop.json": json.dumps({"name": name, **meta}, indent=2) + "\n"})


def write_set(sets: Path, name: str, svg: str, meta: dict) -> Path:
    return _write(sets / name, {"set.svg": svg, "set.json": json.dumps({"name": name, **meta}, indent=2) + "\n"})


def load(folder: Path) -> tuple[list[float], str, dict]:
    """A prop's or a set's viewBox, its drawing and its JSON; raises ValueError with every problem."""
    problems = check(folder)
    if problems:
        raise ValueError("; ".join(problems))
    kind = "set" if (folder / "set.json").is_file() else "prop"
    vb, body, _ = drawing(folder.name, (folder / f"{kind}.svg").read_text(encoding="utf-8"))
    return vb, re.sub(r"<!--.*?-->", "", body, flags=re.S).strip(), json.loads((folder / f"{kind}.json").read_text(encoding="utf-8"))


def load_set(name: str, sets: Path = SETS) -> tuple[list[float], str, dict]:
    if not NAME.match(name):  # a name from a plan: never a path out of the sets folder
        raise ValueError(f"{name!r} is not a set name (lower-case letters, digits, hyphens), like office")
    if not (sets / name / "set.json").is_file():
        known = sorted(p.name for p in sets.iterdir() if (p / "set.json").is_file()) if sets.is_dir() else []
        raise ValueError(f"no set {name!r}; the sets: {', '.join(known) or 'none'}")
    return load(sets / name)


def find(name: str, composition: Path | None, library: Path = LIBRARY) -> Path | None:
    """The folder of prop `name`: the library's, which wins, else the per-video one in <composition>/props/<name>/; None
    when neither has it (or the name is no name)."""
    if not NAME.match(name):
        return None
    if (library / name / "prop.json").is_file():
        return library / name
    own = composition / PROPS / name if composition else None
    return own if own and own.is_dir() else None


def _attr(tag: str, key: str) -> str | None:
    m = re.search(rf'\s{key}="([^"]*)"', tag)
    return m.group(1) if m else None


def _retag(tag: str, drop: tuple[str, ...], add: str) -> str:
    tag = re.sub(r"\s(" + "|".join(drop) + r')=("[^"]*"|\'[^\']*\')', "", tag)
    return tag[:-1] + add + ">"


def _box(x: float, y: float, w: float, h: float) -> str:
    return f' style="position:absolute;left:{x:g}px;top:{y:g}px;width:{w:g}px;height:{h:g}px"'


def fill(html: str, where: str, library: Path = LIBRARY, sets: Path = SETS, composition: Path | None = None) -> tuple[str, int]:
    no_self_closing(html, where, "data-set", "data-prop")
    names = {m.group(2) for m in SET_PH.finditer(html)}
    if len(names) > 1:
        raise SystemExit(f"{where}: one set per video, found {', '.join(sorted(names))}")
    the_set = None
    if names:
        try:
            the_set = load_set(names.pop(), sets)
        except ValueError as e:
            raise SystemExit(f"{where}: {e}")

    def layer(m: re.Match) -> str:
        open_tag, _name, _old, close = m.groups()
        pid, which = _attr(open_tag, "id"), _attr(open_tag, "data-set-layer")
        if not pid or which not in ("back", "front"):
            raise SystemExit(f'{where}: <svg data-set> needs an id and data-set-layer="back" or "front"')
        vb, body, meta = the_set
        slots = " ".join(f"{k}:{x:g},{y:g}" for k, (x, y) in meta["slots"].items())  # showhowCast carry reads these
        # the frame cuts a set by design (a plant half out of shot), so its layers may overflow the svg box
        tag = _retag(open_tag, ("viewBox", "style", "data-layout-allow-overflow", "data-slots"),
                     f' viewBox="0 0 {vb[2]:g} {vb[3]:g}" data-layout-allow-overflow="" data-slots="{slots}"' + _box(0, 0, vb[2], vb[3]))
        return f"{tag}{prefix_ids(group(body, which), pid)}{close}"

    props: dict[str, tuple] = {}

    def one(m: re.Match) -> str:
        open_tag, name, _old, close = m.groups()
        pid = _attr(open_tag, "id")
        if not pid:
            raise SystemExit(f'{where}: <svg data-prop="{name}"> needs an id; its state ids are prefixed with it')
        if name not in props:
            folder = find(name, composition, library)
            if folder is None:
                raise SystemExit(f"{where}: no prop {name!r} in {library}" + (f" or {composition / PROPS}" if composition else ""))
            try:
                props[name] = load(folder)
            except ValueError as e:
                raise SystemExit(f"{where}: prop {name!r} fails its check: {e}")
        vb, body, meta = props[name]
        states = meta["states"]
        state = _attr(open_tag, "data-state") or states[0]
        if state not in states:
            raise SystemExit(f"{where}: prop {name!r} has no state {state!r}; its states: {', '.join(states)}")
        # only the starting state shows: each declared state group's opacity is set here, whatever the drawing had
        groups = {f"{pid}-state-{s}": s for s in states}

        def shown(g: re.Match) -> str:
            tag = g.group(0)
            if _attr(tag, "id") not in groups:
                return tag
            tag = re.sub(r'\sopacity="[^"]*"', "", tag)
            return tag if groups[_attr(tag, "id")] == state else re.sub(r"\s*/?>$", lambda e: ' opacity="0"' + e.group(0), tag)
        body = re.sub(r"<g\b[^>]*>", shown, prefix_ids(body, pid))
        hx, hy = meta["anchors"].get("hold", meta["anchors"]["rest"])  # showhowCast carry reads "rest x y hold x y"
        add = f' viewBox="0 0 {vb[2]:g} {vb[3]:g}" data-states="{" ".join(states)}" data-anchors="{" ".join(f"{n:g}" for n in (*meta["anchors"]["rest"], hx, hy))}"'
        drop = ("viewBox", "data-states", "data-anchors")
        slot = _attr(open_tag, "data-slot")
        if slot:
            if the_set is None:
                raise SystemExit(f'{where}: prop {pid!r} sits in slot {slot!r} but the file has no <svg data-set>')
            slots = the_set[2]["slots"]
            if slot not in slots:
                raise SystemExit(f"{where}: set {the_set[2]['name']!r} has no slot {slot!r}; its slots: {', '.join(slots)}")
            (sx, sy), (rx, ry) = slots[slot], meta["anchors"]["rest"]
            add, drop = add + _box(sx - rx, sy - ry, vb[2], vb[3]), drop + ("style",)
        return f"{_retag(open_tag, drop, add)}{body}{close}"

    html, n = SET_PH.subn(layer, html)
    html, k = PROP_PH.subn(one, html)
    return html, n + k


def inject(comp: Path, library: Path = LIBRARY, sets: Path = SETS) -> int:
    total = 0
    for f in [comp / "index.html", *sorted((comp / "compositions").glob("*.html"))]:
        if f.is_file():
            new, n = fill(f.read_text(encoding="utf-8"), f.name, library, sets, comp)
            if n:
                f.write_text(new, encoding="utf-8")
                total += n
    return total


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("folder", type=Path)
    sub.add_parser("inject").add_argument("composition", type=Path)
    a = p.parse_args(argv)
    if a.cmd == "check":
        problems = check(a.folder)
        print("\n".join(f"FAIL {x}" for x in problems) or "PASS")
        return 1 if problems else 0
    print(f"props: {inject(a.composition)} set layer(s) and prop(s) placed in {a.composition}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
