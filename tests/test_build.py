import sys, tempfile, unittest, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build import load_palette, render, build  # noqa: E402

C = load_palette(ROOT / "palette.json")


class Build(unittest.TestCase):
    def test_palette(self):
        self.assertEqual(len(set(C.values())), 23)
        self.assertEqual(C["kori"], C["blue"])
        self.assertEqual(C["kori"], "#a2c9fd")
        self.assertEqual(C["umi"], "#0a131d")
        self.assertEqual(C["suna"], "#5f6773")

    def test_filters(self):
        r = lambda t: render(t, C)
        self.assertEqual(r("{{ kori | bare }}"), "a2c9fd")
        self.assertEqual(r("{{ kori | upper }}"), "#A2C9FD")
        self.assertEqual(r("{{ umi | alpha 0.5 }}"), "#0a131d80")
        self.assertEqual(r("{{ kori | ron }}"), "red: 0.635294, green: 0.788235, blue: 0.992157")
        self.assertEqual(r("{{ yuki | rgb }}"), "225, 226, 232")
        self.assertEqual(r("{{ kori | ansi }}"), "162;201;253")
        self.assertEqual(r("{{ beni | mix umi 0.5 }}"), "#846464")
        self.assertEqual(r("{{ kori | mix umi 0.5 | upper }}"), "#566E8D")

    def test_errors(self):
        with self.assertRaisesRegex(ValueError, "x.tmpl: unknown color 'nope'"):
            render("{{ nope }}", C, "x.tmpl")
        with self.assertRaisesRegex(ValueError, "unknown filter 'zz'"):
            render("{{ kori | zz }}", C)

    def test_build_idempotent_and_check(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            shutil.copy(ROOT / "palette.json", d)
            (d / "ports/a").mkdir(parents=True)
            (d / "ports/a/f.txt.tmpl").write_text("{{ kori }}\n")
            out = d / "ports/a/f.txt"
            self.assertEqual(build(d), [out])
            self.assertEqual(build(d), [])
            out.write_text("hand edit\n")
            self.assertEqual(build(d, check=True), [out])
            self.assertEqual(out.read_text(), "hand edit\n")


class Variants(unittest.TestCase):
    def test_same_names_in_every_palette(self):
        import json
        names = lambda f: [(c["jp"], c["en"], c["group"]) for c in json.loads((ROOT / f).read_text())["colors"]]
        self.assertEqual(names("palette.json"), names("palette-asa.json"))

    def test_out_path(self):
        from build import out_path
        cases = {"ports/kitty/nagi.conf.tmpl": "nagi-asa.conf", "ports/bat/Nagi.tmTheme.tmpl": "Nagi-Asa.tmTheme",
                 "ports/eza/theme.yml.tmpl": "theme-asa.yml", "ports/ghostty/nagi.tmpl": "nagi-asa"}
        for t, want in cases.items():
            self.assertEqual(out_path(Path(t), "nagi").name, Path(t).with_suffix("").name)
            self.assertEqual(out_path(Path(t), "nagi-asa").name, want)

    def test_meta_tokens(self):
        from build import load_variant
        c, meta = load_variant(ROOT / "palette-asa.json")
        self.assertEqual(render("{{ name }}|{{ slug }}|{{ file }}|{{ variant }}|{{ dark }}", c, meta=meta),
                         "Nagi Asa|nagi-asa|Nagi-Asa|light|false")
        self.assertEqual(c["term-black"], c["shimo"])


if __name__ == "__main__":
    unittest.main()
