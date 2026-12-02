#!/usr/bin/env python3
"""Render every **/*.tmpl once per palette (palette.json, palette-*.json). --check: fail if output is stale.

Besides colors, templates can use {{ name }} ("Nagi Asa"), {{ slug }} ("nagi-asa"), {{ file }} ("Nagi-Asa"),
{{ variant }} ("dark"/"light"), {{ dark }} ("true"/"false") and the roles a palette maps to its own colors
({{ term-black }}, {{ term-white }}, {{ term-bright-white }}, {{ shadow }}).
Variant outputs sit next to the default one: nagi.conf -> nagi-asa.conf, theme.yml -> theme-asa.yml."""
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


def load_variant(path):
    """Colors plus the per-variant names and roles a template can ask for."""
    data = json.loads(Path(path).read_text())
    colors = load_palette(path)
    for role, name in data.get("roles", {}).items():
        colors[role] = colors[name]
    meta = {"name": data["name"], "slug": data["slug"], "file": data["name"].replace(" ", "-"),
            "variant": data["variant"], "dark": "true" if data["variant"] == "dark" else "false"}
    return colors, meta


def out_path(tmpl, slug):
    """ports/kitty/nagi.conf.tmpl -> nagi.conf for the default palette, nagi-asa.conf for nagi-asa."""
    out = tmpl.with_suffix("")
    if slug == "nagi":
        return out
    suffix = slug[len("nagi"):]  # "-asa"
    name = out.name
    if "nagi" in name:
        name = name.replace("nagi", slug, 1)
    elif "Nagi" in name:
        name = name.replace("Nagi", "Nagi" + suffix.title(), 1)
    else:
        stem, dot, ext = name.partition(".")
        name = stem + suffix + dot + ext
    return out.with_name(name)


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def _hex(rgb):
    return "#" + "".join(f"{round(v):02x}" for v in rgb)


def render(text, colors, source="<template>", meta=None):
    meta = meta or {}

    def color(name):
        if name not in colors:
            raise ValueError(f"{source}: unknown color '{name}'")
        return colors[name]

    def sub(m):
        name, *filters = [p.split() for p in m.group(1).split("|")]
        if name[0] in meta and not filters:
            return meta[name[0]]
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
    palettes = [root / "palette.json"] + sorted(root.glob("palette-*.json"))
    changed = []
    for pal in palettes:
        colors, meta = load_variant(pal)
        for tmpl in sorted(root.glob("**/*.tmpl")):
            out = out_path(tmpl, meta["slug"])
            text = render(tmpl.read_text(), colors, tmpl.name, meta)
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
