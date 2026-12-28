import unittest,sys,json,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import engine,network as n
class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.s,cls.m=n.load();cls.rows=n.network_data(cls.s,cls.m)
    def test_snapshot(self):
        r=n.validate(self.t,self.s,self.m);self.assertEqual(r["human_exact"],13);self.assertEqual(r["dual_mapped_proteins"],12)
    def test_path_counts(self):
        r=n.validate(self.t,self.s,self.m);self.assertEqual((r["pathways"],r["protein_pathway_links"]),(79,128))
    def test_missing_mapping(self):
        p=next(p for p in self.s["proteins"] if p["accession"]=="Q8WWL7");self.assertEqual(n.mapped(p),[]);self.assertEqual(p["reactome_request"]["status"],"unavailable")
    def test_double_mapping(self):
        for p in self.s["proteins"]:
            self.assertEqual({q["id"] for q in n.mapped(p)},{q["id"] for q in p["pathways"]}&{q["id"] for q in p.get("reactome_mapped",[])})
    def test_nonhuman(self):
        c=n.profile(self.rows,5280343,"all");self.assertEqual(c["activities"],2)
        self.assertEqual(n.profile(self.rows,5280343,"unflagged")["activities"],0)
    def test_flagged(self):
        self.assertEqual(n.profile(self.rows,442793,"unflagged")["activities"],0)
    def test_unknown_species(self):
        self.assertEqual(n.profile(self.rows,5280863,"explicit_human")["activities"],0)
    def test_human_explicit(self):
        self.assertEqual(n.profile(self.rows,5281794,"explicit_human")["activities"],1)
    def test_orientin_empty(self):
        r=n.profile(self.rows,5281675,"all");self.assertEqual(r["pathways"],[]);self.assertIn("no hay ensayos",r["empty_reason"])
    def test_compare(self):
        r=n.compare(self.rows,442793,5281794,"all");self.assertEqual(r["shared"],["R-HSA-6785807","R-HSA-9027604"]);self.assertEqual(r["jaccard"],2/23)
    def test_compare_empty(self):
        self.assertIsNone(n.compare(self.rows,442793,5281794,"unflagged")["jaccard"])
        self.assertIsNone(n.compare(self.rows,5281675,5281675,"all")["jaccard"])
    def test_invalid(self):
        for c,m in [(0,"all"),(442793,"unknown")]:
            with self.assertRaises(ValueError):n.profile(self.rows,c,m)
    def test_no_complex_binding_inference(self):
        c=next(c for c in self.rows if c["cid"]==5280863)
        self.assertTrue(all(len(a["proteins"])>1 and a["target_type"] in ("PROTEIN COMPLEX","PROTEIN COMPLEX GROUP") for a in c["activities"]))
    def test_graph_preserves(self):
        b=engine.load(n.DATA/"lab_graph.json");g=n.graph(self.t,self.s)
        self.assertEqual(g["nodes"][:len(b["nodes"])],b["nodes"]);self.assertEqual(g["edges"][:len(b["edges"])],b["edges"])
        self.assertTrue(all(x["evidence"]=="N/A contextual; no evalúa eficacia" for x in g["edges"][len(b["edges"]):]))
    def test_formula_no_pathway_inference(self):
        g=n.graph(self.t,self.s)
        assert not any((e["source"].startswith(("FORM-","MAT-","TRAD-")) and e["target"].startswith(("R-HSA-","UNIPROT:","CHEMBL","CID:"))) for e in g["edges"])
    def test_html_sync(self):
        html=(n.ROOT/"network.html").read_text();j=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',html,re.S).group(1))
        self.assertEqual(j["graph"],engine.load(n.DATA/"network_graph.json"));self.assertEqual(j["rows"],self.rows)
    def test_sources(self):
        ids={s["id"] for s in self.t["sources"]}
        self.assertTrue(all(set(r["sources"])<=ids and r["limitation"] for r in self.t["traditions"]))
if __name__=="__main__":unittest.main()
