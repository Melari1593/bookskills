import unittest,sys,json,re,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import discovery as d,engine
class DiscoveryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.a,cls.s=d.load()
 def test_snapshot(self):
    r=d.validate(self.a,self.s);self.assertEqual((r["compounds"],r["projects"]),(9,3))
 def test_adduct(self):
    self.assertAlmostEqual(d.theoretical(286.04773803,"[M-H]-"),285.040461563379)
    self.assertAlmostEqual(d.theoretical(294.18310931,"[M+H]+"),295.190385776621)
    self.assertAlmostEqual(d.theoretical(100,"[M+Na]+"),122.989218)
 def test_ppm(self):self.assertAlmostEqual(d.ppm(100.001,100),10)
 def test_bad_parameters(self):
    for mz,a,t in [(0,"[M-H]-",5),(285,"bad",5),(285,"[M-H]-",0),(285,"[M-H]-",101),(float("nan"),"[M-H]-",5)]:
      with self.assertRaises(ValueError):d.mass_match(mz,a,t,self.s["compounds"])
 def test_isomer(self):
    c=d.feature_result(self.a["features"][0],self.s["compounds"]);self.assertEqual({x["cid"] for x in c["candidates"]},{5280445,5280863})
 def test_vitexin(self):
    c=d.feature_result(self.a["features"][1],self.s["compounds"]);self.assertEqual({x["cid"] for x in c["candidates"]},{162350,5280441})
 def test_unique_not_confirmed(self):
    c=d.feature_result(self.a["features"][2],self.s["compounds"]);self.assertEqual(len(c["candidates"]),1);self.assertIn("no identificación",c["status"])
 def test_unmatched(self):self.assertEqual(d.feature_result(self.a["features"][3],self.s["compounds"])["candidates"],[])
 def test_fail_qc(self):
    f=self.a["features"][4];self.assertEqual(len(d.mass_match(f["mz"],f["adduct"],5,self.s["compounds"])),2);r=d.feature_result(f,self.s["compounds"]);self.assertEqual(r["candidates"],[]);self.assertIn("QC insuficiente",r["status"])
 def test_qc_cv(self):self.assertEqual(d.qc(self.a["features"][0])["cv_pct"],2)
 def test_bad_qc(self):
    with self.assertRaises(ValueError):d.qc(dict(self.a["features"][0],qc=[0,0,0]))
 def test_similarity(self):
    a,b,c=self.a["features"][:3];self.assertGreater(d.similarity(a,b),.99);self.assertIsNone(d.similarity(a,c));self.assertAlmostEqual(d.similarity(a,a),1)
 def test_culture(self):
    a,b,c=[d.culture(x) for x in self.a["groups"]];self.assertEqual(a["titre_mean"],50);self.assertGreater(b["content_mean"],c["content_mean"]);self.assertGreater(c["titre_mean"],b["titre_mean"]);self.assertEqual(c["productivity_mean"],6)
 def test_invalid_culture(self):
    with self.assertRaises(ValueError):d.culture(dict(self.a["groups"][0],days=0))
 def test_zprime(self):self.assertAlmostEqual(d.zprime(self.a["controls"]),.894590744661054)
 def test_zprime_invalid(self):
    with self.assertRaises(ValueError):d.zprime({"high":[1,1,1],"low":[2,2,2]})
 def test_screen(self):
    a,b,c,e=[d.screen(x,self.a["controls"]) for x in self.a["screens"]];self.assertEqual(a["reasons"],[]);self.assertIn("interferencia",b["reasons"]);self.assertIn("viabilidad reducida",c["reasons"]);self.assertIn("controles faltantes",e["reasons"])
 def test_preserve(self):
    base=engine.load(d.DATA/"network_graph.json");g=d.graph(self.a,self.s)
    self.assertEqual(g["nodes"][:len(base["nodes"])],base["nodes"]);self.assertEqual(g["edges"][:len(base["edges"])],base["edges"])
    self.assertFalse(any(x["source"]=="FEAT-05" and x["target"].startswith("CID:") for x in g["edges"]))
    sim=[x for x in g["edges"] if "similitud de vectores" in x["relation"]];self.assertEqual([(x["source"],x["target"]) for x in sim],[("FEAT-01","FEAT-02")])
 def test_embedded(self):
    s=(d.ROOT/"discovery.html").read_text();p=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',s,re.S).group(1));self.assertEqual(p["graph"],engine.load(d.DATA/"discovery_graph.json"))
if __name__=="__main__":unittest.main()
