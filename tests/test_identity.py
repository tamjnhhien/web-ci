import copy, json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "tools"))
import identity as I

class Catalog(unittest.TestCase):
    def test_catalog_that_dang_dung_khong_trung(self): self.assertEqual(I.check_catalog(I.load()), [])
    def test_chep_mot_trang_thi_bi_bat(self):
        s = I.load(); c = copy.deepcopy(s[0]); c["id"] = "copy"
        self.assertGreater(len(I.check_catalog(s + [c])), 5)
    def test_ten_bang_chung_chung_bi_bat(self):
        s = I.load(); s[0]["model"].append("Collection")
        self.assertTrue(any("quá chung" in e for e in I.check_catalog(s)))

class Repo(unittest.TestCase):
    def fp(self, **k): return {**{x: [] for x in I.WEIGHT}, **k}
    def test_chi_giong_mau_thi_khong_danh_truot(self):
        self.assertEqual(I.similar(self.fp(hues=["h1"]), self.fp(hues=["h1"]))[0], 0)
    def test_cung_thu_vien_va_bang_thi_giong(self):
        a = self.fp(deps=list("abcdef"), entities=["book"]); self.assertEqual(I.similar(a, a)[0], 1)
    def test_doi_mau_khong_cuu_duoc_ban_sao(self):
        a = self.fp(deps=list("abcdef"), entities=["book"], hues=["h1"]); self.assertGreater(I.similar(a, {**a, "hues": ["h7"]})[0], I.LIMIT)
    def test_doc_dung_package_json_va_prisma(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d); (p / "package.json").write_text(json.dumps({"dependencies": {"vue": "3"}, "devDependencies": {"eslint": "9"}}))
            (p / "s.prisma").write_text("model Book {\n}\n"); f = I.fingerprint(d)
            self.assertEqual((f["deps"], f["entities"]), (["vue"], ["book"]))

if __name__ == "__main__": unittest.main()
