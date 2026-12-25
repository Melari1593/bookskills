import datetime as dt
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
import academy as a

class AcademyTests(unittest.TestCase):
    def test_curriculum(self):
        self.assertEqual(a.validate()["weeks"],48)
        self.assertEqual(a.validate()["hours"],432)
    def test_progress_and_review(self):
        s=a.init_state("clinico-regenerativo"); t=dt.date(2026,12,25)
        with self.assertRaises(ValueError):
            a.record(s,2,90,90,90,"pass","p",t)
        self.assertFalse(a.record(s,1,99,99,99,"fail","p",t)["mastered"])
        self.assertFalse(a.record(s,1,100,65,100,"pass","p",t)["mastered"])
        self.assertTrue(a.record(s,1,85,90,80,"pass","p",t)["mastered"])
        self.assertEqual(a.next_week(s)["next"]["week"],2)
        self.assertEqual(len(a.review(s,t+dt.timedelta(days=1))),1)
        a.complete_review(s,1,"2026-12-26",t+dt.timedelta(days=1))
        self.assertEqual(a.review(s,t+dt.timedelta(days=1)),[])
        with self.assertRaises(ValueError): a.record(s,2,float("nan"),90,90,"pass","p",t)
    def test_graph(self):
        g=a.seed_graph()
        e={"source":"W01","target":"P01","relation":"informs","kind":"pedagogical","evidence":"NA","source_ref":"references/curriculum.json","status":"curricular","context":"test","rationale":"test"}
        addition={"schema_version":"1.0","nodes":[],"edges":[e]}
        m=a.merge(g,addition); self.assertEqual(len(m["edges"]),len(g["edges"])+1)
        with self.assertRaises(ValueError): a.merge(g,{"schema_version":"1.0","nodes":[],"edges":[dict(e,target="missing")]})
        with self.assertRaises(ValueError): a.merge(g,{"schema_version":"1.0","nodes":[],"edges":[dict(e,kind="empirical",evidence="A",status="verified")]})
        with tempfile.TemporaryDirectory() as d:
            a.export(m,d); self.assertEqual(len(list(Path(d).iterdir())),5)
            ET.parse(Path(d)/"graph.graphml")
            self.assertEqual(a.read(Path(d)/"graph.json"),m)
            with self.assertRaises(ValueError): a.export(m,d)
    def test_state(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"state.json"; s=a.init_state("ambiental"); a.write(p,s)
            self.assertEqual(a.state(p),s)
            with self.assertRaises(ValueError): a.write(p,s)

if __name__=="__main__":
    unittest.main()
