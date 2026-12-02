import re
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build import load_palette, render  # noqa: E402

C = load_palette(ROOT / "palette.json")
HEX = set(C.values())


def derived(expr):  # a color a template may legally produce
    return render("{{ " + expr + " }}", C)


class VSCode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = json.loads((ROOT / "ports/vscode/themes/nagi-color-theme.json").read_text())
        cls.c = cls.t["colors"]

    def test_basics(self):
        self.assertEqual(self.t["name"], "Nagi")
        self.assertEqual(self.t["type"], "dark")
        pkg = json.loads((ROOT / "ports/vscode/package.json").read_text())
        self.assertEqual(pkg["contributes"]["themes"][0]["label"], "Nagi")

    def test_ui_roles(self):
        c = self.c
        self.assertEqual(c["editor.background"], C["umi"])
        self.assertEqual(c["sideBar.background"], C["yoru"])
        self.assertEqual(c["statusBar.background"], C["kumo"])
        self.assertEqual(c["editor.foreground"], C["yuki"])
        self.assertTrue(c["focusBorder"].startswith(C["kori"]))
        self.assertEqual(c["editorError.foreground"], C["beni"])
        self.assertEqual(c["editorWarning.foreground"], C["kin"])
        self.assertEqual(c["terminal.ansiBlue"], C["kori"])
        self.assertEqual(c["terminal.ansiMagenta"], C["fuji"])

    def test_syntax_roles(self):
        scopes = {}
        for rule in self.t["tokenColors"]:
            for s in rule["scope"]:
                scopes.setdefault(s, rule["settings"])
        expect = {"keyword": "fuji", "string": "take", "entity.name.function": "mizu",
                  "variable.parameter": "sabi", "entity.name.type": "kasumi",
                  "constant.numeric": "kin", "comment": "hai"}
        for scope, name in expect.items():
            self.assertEqual(scopes[scope]["foreground"], C[name], scope)
        self.assertIn("italic", scopes["comment"]["fontStyle"])

    def test_only_palette_colors(self):
        values = list(self.c.items()) + [
            (r["scope"][0], r["settings"]["foreground"]) for r in self.t["tokenColors"]
        ] + list(self.t["semanticTokenColors"].items())
        allowed_derived = {derived(f"{n} | mix shiro 0.4") for n in ("beni", "take", "kin", "fuji", "mizu")}
        allowed_derived |= {derived(f"{n} | mix umi 0.8") for n in ("beni", "kin", "kori")}
        for key, v in values:
            if key == "editorUnnecessaryCode.opacity":  # an opacity mask, not a color
                continue
            if isinstance(v, dict):  # semantic token with font style
                if "foreground" not in v:
                    continue
                v = v["foreground"]
            self.assertTrue(v[:7] in HEX or v in allowed_derived, f"{key}: {v}")


def ron_colors(path):
    return {m.group(1): tuple(round(float(x), 4) for x in m.groups()[1:]) for m in re.finditer(
        r"(\w+): (?:Some\()?\(\s*red: ([\d.]+),\s*green: ([\d.]+),\s*blue: ([\d.]+)", path.read_text())}


def floats(name):
    h = C[name]
    return tuple(round(int(h[i:i + 2], 16) / 255, 4) for i in (1, 3, 5))


class Cosmic(unittest.TestCase):
    def test_matches_reference_except_orange(self):
        ref = ron_colors(ROOT / "tests/fixtures/cosmic-reference.ron")
        out = ron_colors(ROOT / "ports/cosmic/Nagi.ron")
        self.assertEqual(ref.keys(), out.keys())
        self.assertEqual({k for k in ref if ref[k] != out[k]}, {"accent_orange"})
        self.assertEqual(out["accent_orange"], floats("sabi"))
        for k, n in {"accent": "kori", "bg_color": "umi", "accent_indigo": "kasumi",
                     "accent_purple": "fuji", "destructive": "beni"}.items():
            self.assertEqual(out[k], floats(n), k)

    def test_same_fields_in_order(self):
        field = re.compile(r"^    (\w+):", re.M)
        ref = (ROOT / "tests/fixtures/cosmic-reference.ron").read_text()
        out = (ROOT / "ports/cosmic/Nagi.ron").read_text()
        self.assertEqual(field.findall(ref), field.findall(out))
        self.assertEqual(out.count("("), out.count(")"))


class Terminal(unittest.TestCase):
    def test_ansi(self):
        t = (ROOT / "ports/cosmic-term/nagi-term.ron").read_text()
        rows = dict(re.findall(r"(normal|bright|dim): \((.*?)\)", t, re.S))
        normal = dict(re.findall(r'(\w+): "(#\w+)"', rows["normal"]))
        self.assertEqual(normal, {k: C[v] for k, v in dict(black="iwa", red="beni", green="take",
            yellow="kin", blue="kori", magenta="fuji", cyan="mizu", white="shimo").items()})
        self.assertIn(f'cursor: "{C["kori"]}"', t)
        self.assertIn(f'red: "{derived("beni | mix umi 0.25")}"', rows["dim"])


class Shell(unittest.TestCase):
    def test_fish(self):
        expect = dict(normal="yuki", command="kori", keyword="fuji", option="kasumi", quote="take",
                      error="beni", comment="hai", autosuggestion="suna")
        for f in ("Nagi.theme", "nagi.fish"):
            t = (ROOT / "ports/fish" / f).read_text()
            for k, n in expect.items():
                self.assertRegex(t, rf"fish_color_{k} {C[n][1:]}\n", f)

    def test_starship(self):
        import tomllib
        pal = tomllib.loads((ROOT / "ports/starship/palette.toml").read_text())["palettes"]["nagi"]
        self.assertEqual(len(pal), 23)
        self.assertEqual(pal["kori"], C["kori"])
        self.assertEqual(pal["haori_kin"], C["haori-kin"])


    def test_btop(self):
        t = dict(re.findall(r'theme\[(\w+)\]="(#[0-9a-f]{6})"', (ROOT / "ports/btop/nagi.theme").read_text()))
        self.assertEqual(len(t), 42)
        self.assertEqual(t["main_bg"], C["umi"])
        self.assertEqual(t["hi_fg"], C["kori"])
        self.assertEqual(t["temp_end"], C["beni"])



class Cli(unittest.TestCase):
    def test_bat(self):
        import plistlib
        t = plistlib.loads((ROOT / "ports/bat/Nagi.tmTheme").read_bytes())
        self.assertEqual(t["settings"][0]["settings"]["background"], C["umi"])
        fg = {r["name"]: r["settings"]["foreground"] for r in t["settings"][1:]}
        for name, c in dict(Comment="hai", Keyword="fuji", String="take", Constant="kin",
                            Function="mizu", Type="kasumi", Parameter="sabi").items():
            self.assertEqual(fg[name], C[c], name)

    def test_delta(self):
        t = (ROOT / "ports/delta/nagi.gitconfig").read_text()
        self.assertIn("syntax-theme = Nagi", t)
        self.assertIn(f'line-numbers-plus-style = "{C["take"]}"', t)

    def test_fzf(self):
        for f in ("nagi.fish", "nagi.sh"):
            t = (ROOT / "ports/fzf" / f).read_text()
            self.assertIn(f"bg:{C['umi']},bg+:{C['iwa']}", t)
            self.assertIn(f"hl:{C['kori']}", t)

    def test_eza(self):
        t = (ROOT / "ports/eza/theme.yml").read_text()
        self.assertIn(f'directory: {{foreground: "{C["kori"]}", is_bold: true}}', t)
        self.assertNotIn("{{", t)



class Terminals(unittest.TestCase):
    def test_all_terminals(self):
        import tomllib
        k = (ROOT / "ports/kitty/nagi.conf").read_text()
        self.assertIn(f"background {C['umi']}\n", k)
        self.assertIn(f"color4 {C['kori']}\n", k)
        a = tomllib.loads((ROOT / "ports/alacritty/nagi.toml").read_text())["colors"]
        self.assertEqual(a["normal"]["red"], C["beni"])
        self.assertEqual(a["cursor"]["cursor"], C["kori"])
        g = (ROOT / "ports/ghostty/nagi").read_text()
        self.assertIn(f"palette = 2={C['take']}\n", g)
        f = (ROOT / "ports/foot/nagi.ini").read_text()
        self.assertIn(f"regular5={C['fuji'][1:]}\n", f)
        w = tomllib.loads((ROOT / "ports/wezterm/Nagi.toml").read_text())["colors"]
        self.assertEqual(len(w["ansi"]), 8)
        self.assertEqual(w["ansi"][6], C["mizu"])


class Web(unittest.TestCase):
    def test_css_and_tailwind(self):
        css = (ROOT / "ports/css/nagi.css").read_text()
        tw = (ROOT / "ports/tailwind/nagi.css").read_text()
        for n in (c["jp"] for c in json.loads((ROOT / "palette.json").read_text())["colors"]):
            h = C[n]
            self.assertIn(f"--nagi-{n}: {h};", css)
            self.assertIn(f"--color-{n}: {h};", tw)
        self.assertIn(f'"haori-kin": "{C["haori-kin"]}"', (ROOT / "ports/tailwind/nagi.preset.js").read_text())


class Apps(unittest.TestCase):
    def test_fastfetch(self):
        t = json.loads((ROOT / "ports/fastfetch/config.jsonc").read_text())
        self.assertEqual(t["display"]["color"]["keys"], "38;2;162;201;253")

    def test_nvim(self):
        t = (ROOT / "ports/nvim/colors/nagi.lua").read_text()
        self.assertIn(f'kori = "{C["kori"]}"', t)
        self.assertIn('Comment = { fg = c.hai, italic = true }', t)


class Asa(unittest.TestCase):
    def test_vscode_light(self):
        t = json.loads((ROOT / "ports/vscode/themes/nagi-asa-color-theme.json").read_text())
        self.assertEqual((t["name"], t["type"]), ("Nagi Asa", "light"))
        self.assertEqual(t["colors"]["editor.background"], "#f4f6fa")
        self.assertTrue(t["colors"]["widget.shadow"].startswith("#070e16"))

    def test_names_inside_files(self):
        self.assertIn('vim.g.colors_name = "nagi-asa"', (ROOT / "ports/nvim/colors/nagi-asa.lua").read_text())
        self.assertIn('vim.o.background = "light"', (ROOT / "ports/nvim/colors/nagi-asa.lua").read_text())
        self.assertIn("[palettes.nagi-asa]", (ROOT / "ports/starship/palette-asa.toml").read_text())
        g = (ROOT / "ports/delta/nagi-asa.gitconfig").read_text()
        self.assertIn("syntax-theme = Nagi-Asa", g)
        self.assertIn("dark = false", g)
        self.assertIn('name: "Nagi Asa"', (ROOT / "ports/cosmic/Nagi-Asa.ron").read_text())


class Meaning(unittest.TestCase):
    def test_beni_is_only_for_errors_in_syntax(self):
        t = json.loads((ROOT / "ports/vscode/themes/nagi-color-theme.json").read_text())
        red = [r["scope"][0] for r in t["tokenColors"] if r["settings"].get("foreground") == C["beni"]]
        self.assertEqual(sorted(red), ["invalid", "markup.deleted"])
        sem = [k for k, v in t["semanticTokenColors"].items() if (v.get("foreground") if isinstance(v, dict) else v) == C["beni"]]
        self.assertEqual(sem, [])


if __name__ == "__main__":
    unittest.main()
