import copy,csv,json,sys,unittest,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import engine
class TestAtlas(unittest.TestCase):
    def setUp(self):self.a=engine.load()
    def test_counts(self): self.assertEqual(engine.validate(self.a),{"taxa":10,"claims":24,"sources":37})
    def test_curriculum(self):self.assertEqual([w for m in self.a["modules"] for w in m["weeks"]],list(range(1,25)))
    def test_missing_source_rejected(self):
        a=copy.deepcopy(self.a);a["plants"][0]["claims"][0]["sources"]=["missing"]
        with self.assertRaises(AssertionError):engine.validate(a)
    def test_duplicate_id_rejected(self):
        a=copy.deepcopy(self.a);a["plants"][1]["id"]=a["plants"][0]["id"]
        with self.assertRaises(AssertionError):engine.validate(a)
    def test_bad_level_rejected(self):
        a=copy.deepcopy(self.a);a["plants"][0]["claims"][0]["level"]="A"
        with self.assertRaises(AssertionError):engine.validate(a)
    def test_source_less_positive_rejected(self):
        a=copy.deepcopy(self.a);a["plants"][0]["claims"][1]["sources"]=[]
        with self.assertRaises(AssertionError):engine.validate(a)
    def test_search_synonym(self):self.assertEqual([p["id"] for p in engine.search(self.a,"Hibiscus sabdariffa")],["PL09"])
    def test_search_accent(self):self.assertEqual([p["id"] for p in engine.search(self.a,"hiperico")],["PL10"])
    def test_graph(self):
        g,c=engine.graphs(self.a);self.assertEqual((len(g["nodes"]),len(g["edges"])),(159,170));self.assertEqual((len(c["nodes"]),len(c["edges"])),(29,58))
        self.assertTrue(all(e["sources"] or e["scope"]=="brecha" for e in g["edges"]))
        self.assertFalse(any(n["id"].startswith("BS") for n in g["nodes"]))
    def test_graphml(self):
        ns={"g":"http://graphml.graphdrawing.org/xmlns"};root=ET.parse(ROOT/"data"/"graph.graphml")
        nodes={x.attrib["id"] for x in root.findall(".//g:node",ns)};edges=root.findall(".//g:edge",ns)
        self.assertEqual(len(nodes),159);self.assertEqual(len(edges),170)
        self.assertTrue(all(e.attrib["source"] in nodes and e.attrib["target"] in nodes for e in edges))
    def test_csv(self):
        with (ROOT/"data"/"evidence.csv").open(encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),24);self.assertTrue(all(r["limitation"] for r in rows))
    def test_embedded_atlas(self):
        html=(ROOT/"atlas.html").read_text(encoding="utf-8")
        s=html.split('<script type="application/json" id="payload">',1)[1].split("</script>",1)[0]
        p=json.loads(s);self.assertEqual(p["atlas"],self.a);self.assertEqual(p["summary"]["graph_nodes"],159)
if __name__=="__main__": unittest.main()
