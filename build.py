#!/usr/bin/env python3
"""Render every ports/**/*.tmpl with the Nagi palette. --check: fail if output is stale."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r"\{\{\s*([^}]+?)\s*\}\}")


def load_palette(path):
    colors = {}
    for c in json.loads(Path(path).read_text())["colors"]:
        if not re.fullmatch(r"#[0-9a-f]{6}", c["hex"]):
            raise ValueError(f"bad hex {c['hex']!r} for {c['jp']}")
        for name in (c["jp"], c["en"]):
            if name in colors:
                raise ValueError(f"duplicate color name {name!r}")
            colors[name] = c["hex"]
    return colors


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def _hex(rgb):
    return "#" + "".join(f"{round(v):02x}" for v in rgb)


def render(text, colors, source="<template>"):
    def color(name):
        if name not in colors:
            raise ValueError(f"{source}: unknown color '{name}'")
        return colors[name]

    def sub(m):
        name, *filters = [p.split() for p in m.group(1).split("|")]
        val = color(name[0])
        for f, *args in filters:
            if f == "bare":
                val = val[1:]
            elif f == "upper":
                val = val.upper()
            elif f == "alpha":
                val = val[:7] + f"{round(float(args[0]) * 255):02x}"
            elif f == "mix":  # mix <color> <t>: move t of the way toward <color>
                a, b, t = _rgb(val), _rgb(color(args[0])), float(args[1])
                val = _hex(x + (y - x) * t for x, y in zip(a, b))
            elif f == "ron":
                r, g, b = _rgb(val)
                val = f"red: {r / 255:.6f}, green: {g / 255:.6f}, blue: {b / 255:.6f}"
            elif f == "ansi":  # 24-bit SGR body, e.g. 162;201;253
                val = ";".join(map(str, _rgb(val)))
            elif f == "rgb":
                val = ", ".join(map(str, _rgb(val)))
            else:
                raise ValueError(f"{source}: unknown filter '{f}'")
        return val

    return TOKEN.sub(sub, text)


def build(root=ROOT, check=False):
    colors = load_palette(root / "palette.json")
    changed = []
    for tmpl in sorted(root.glob("**/*.tmpl")):
        out = tmpl.with_suffix("")
        text = render(tmpl.read_text(), colors, tmpl.name)
        if not out.exists() or out.read_text() != text:
            changed.append(out)
            if not check:
                out.write_text(text)
    return changed


if __name__ == "__main__":
    check = "--check" in sys.argv
    stale = build(check=check)
    for p in stale:
        print(("stale: " if check else "wrote: ") + str(p.relative_to(ROOT)))
    sys.exit(1 if check and stale else 0)
