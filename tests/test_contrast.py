"""WCAG contrast: every text color must stay readable on every Nagi background."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = {c["jp"]: c["hex"] for c in json.loads((ROOT / "palette.json").read_text())["colors"]}
BACKGROUNDS = ["yoru", "umi", "kumo", "kage", "iwa"]
TEXT = ["hai", "shimo", "yuki", "shiro", "kori", "sora", "kasumi", "mizu", "take", "kin", "sabi", "beni", "fuji"]
DIM = ["suna"]  # line numbers, hints, bright black: readable but quiet
DECOR = ["kiri"]  # borders and rules only, never text


def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class Contrast(unittest.TestCase):
    def test_math(self):
        self.assertAlmostEqual(contrast("#000000", "#ffffff"), 21, places=3)

    def test_text_is_aa(self):
        for fg in TEXT:
            for bg in BACKGROUNDS:
                self.assertGreaterEqual(contrast(P[fg], P[bg]), 4.5, f"{fg} on {bg}")

    def test_dim_is_readable(self):
        for fg in DIM:
            for bg in ("yoru", "umi", "kumo"):
                self.assertGreaterEqual(contrast(P[fg], P[bg]), 3.0, f"{fg} on {bg}")

    def test_every_color_is_classified(self):
        base = set(BACKGROUNDS) | set(TEXT) | set(DIM) | set(DECOR)
        self.assertEqual(set(P) - base, {"haori-kin", "haori-midori", "haori-sabi"})

    def test_kiri_is_not_text(self):
        # Spots where readable text used to be kiri.
        checks = {
            "ports/vscode/themes/nagi-color-theme.json": '"editorLineNumber.foreground": "' + P["suna"],
            "ports/nvim/colors/nagi.lua": "LineNr = { fg = c.suna }",
            "ports/kitty/nagi.conf": "color8 " + P["suna"],
            "ports/vscode/themes/nagi-color-theme.json": '"terminal.ansiBrightBlack": "' + P["suna"],
            "ports/bat/Nagi.tmTheme": "<key>gutterForeground</key><string>" + P["suna"],
        }
        for f, s in checks.items():
            self.assertIn(s, (ROOT / f).read_text(), f)


if __name__ == "__main__":
    unittest.main()
