import unittest,sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lab,engine
class LabTests(unittest.TestCase):
    def setUp(self):
        self.d=lab.load();self.a,self.b,self.c=self.d["lots"]
    def test_valid(self):self.assertEqual(lab.validate(self.d)["cases"],8)
    def test_dry_balance(self):
        r=lab.mass(self.a);self.assertEqual((r["yield_dry_pct"],r["der_genuine"],r["blend_g"]),(20,5,25))
    def test_excipient_independence(self):
        r=lab.mass(dict(self.a,excipient_g=10));self.assertEqual((r["yield_dry_pct"],r["der_genuine"],r["blend_g"],r["marker_blend_mg_g"]),(20,5,30,20))
    def test_wet_basis(self):
        r=lab.mass(self.b);self.assertEqual((r["raw_dry_g"],r["extract_dry_g"],r["yield_dry_pct"],r["der_genuine"],r["der_dry"]),(100,20,20,2.5,5))
    def test_marker(self):
        r=lab.mass(self.a);self.assertEqual((r["marker_recovered_mg"],r["recovery_pct"],r["marker_blend_mg_g"]),(600,60,24))
    def test_missing_marker(self):self.assertIsNone(lab.mass(self.c)["recovery_pct"])
    def test_zero_starting_marker(self):self.assertIsNone(lab.mass(dict(self.a,marker_raw_mg_g=0))["recovery_pct"])
    def test_high_recovery_flag(self):self.assertIn("supera",lab.mass(dict(self.a,marker_extract_mg_g=90))["recovery_flag"])
    def test_invalid_mass(self):
        for bad in [dict(raw_g=0),dict(raw_water_pct=100),dict(extract_g=150),dict(excipient_g=-1),dict(solvent_ml=0),dict(extract_water_pct=101),dict(raw_g=float("nan")),dict(raw_g=True),dict(marker_extract_mg_g=1001),dict(raw_water_pct=99.9,marker_raw_mg_g=20)]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):lab.mass(dict(self.a,**bad))
    def test_hplc(self):
        x,y=self.d["calibration"].values();r=lab.calibrate(x,y,510,2);self.assertEqual((r["slope"],r["intercept"],r["r2"],r["vial_mg_l"],r["original_mg_l"]),(20,10,1,25,50))
    def test_hplc_range(self):
        x,y=self.d["calibration"].values()
        for area in (0,1200):self.assertIsNone(lab.calibrate(x,y,area,1)["original_mg_l"])
        self.assertEqual(lab.calibrate(x,y,810,1)["original_mg_l"],40)
    def test_hplc_bad(self):
        for x,y,area,d in [([1,1,1],[1,2,3],2,1),([1,2,3],[3,2,1],2,1),([1,2,3],[1,2,3],2,0)]:
            with self.assertRaises(ValueError):lab.calibrate(x,y,area,d)
    def test_tlc(self):
        self.assertEqual(lab.tlc(3,6),.5)
        for s,f in [(6,3),(1,0),(-1,5)]:
            with self.assertRaises(ValueError):lab.tlc(s,f)
    def test_stability(self):
        self.assertEqual(lab.stability(30,24)["retention_pct"],80)
        with self.assertRaises(ValueError):lab.stability(0,24)
    def test_quality(self):
        self.assertEqual(len(lab.quality(self.d,["identity","moisture"])["missing"]),7)
        self.assertIn("sin decisión",lab.quality(self.d,[q["id"] for q in self.d["quality"]])["status"])
        with self.assertRaises(ValueError):lab.quality(self.d,["unknown"])
    def test_graph_preserves_predecessor(self):
        b=engine.load(lab.DATA/"safety_graph.json");g=lab.graph(self.d)
        self.assertEqual(g["nodes"][:len(b["nodes"])],b["nodes"])
        self.assertEqual(g["edges"][:len(b["edges"])],b["edges"])
        self.assertTrue(all("sin inferencia clínica" in x["scope"] for x in g["edges"][len(b["edges"]):]))
    def test_embedded_data(self):
        import re
        s=(lab.ROOT/"lab.html").read_text();payload=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',s,re.S).group(1))
        self.assertEqual(payload["graph"],engine.load(lab.DATA/"lab_graph.json"))
        self.assertEqual(payload["data"],self.d)
if __name__=="__main__":unittest.main()
