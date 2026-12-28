import unittest,sys,json,re,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import academy as a,engine
TODAY="2026-12-28"
class AcademyTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.d=a.load()
 def answers(self,mid):return {q["id"]:q["correct"] for q in self.d["questions"] if q["module"]==mid}
 def weeks(self,p,mid):
    for w in self.d["weeks"]:
     if w["module"]==mid:p["weeks"][w["id"]]={"score":90,"safety":True,"date":TODAY}
 def record(self,p,mid,answers=None,day=TODAY):
    p["quizzes"][mid]={"answers":self.answers(mid) if answers is None else answers,"attempts":1,"date":day}
 def portfolio(self,rubric,s=90,safe=True):
    return {"scores":{r["id"]:s for r in rubric},"safety":safe,"date":TODAY}
 def test_curriculum(self):
    r=a.validate(self.d);self.assertEqual((r["weeks"],r["questions"],r["hours"],r["critical_questions"]),(24,72,96,22))
 def test_example_models(self):
    self.assertEqual(a.validate(self.d)["examples"],3)
    self.assertEqual((a.ROOT/"MONOGRAFIAS.md").read_text(),a.example_markdown(self.d))
    rendered=a.example_html(self.d)
    for m in self.d["examples"]["examples"]:
     self.assertIn(m["id"],rendered)
     self.assertIn(m["taxon"],rendered)
    self.assertEqual(a.fresh()["monographs"],{})
 def test_example_bad_reference(self):
    bad=copy.deepcopy(self.d);bad["examples"]["examples"][0]["sections"][0]["refs"]=["NO-SOURCE"]
    with self.assertRaises(AssertionError):a.validate(bad)
 def test_initial(self):
    r=a.status(self.d,a.fresh(),TODAY);self.assertEqual((r["complete_weeks"],r["complete_modules"],r["next"]["id"]),(0,0,"W01"));self.assertIsNone(r["weighted_score"])
 def test_pass(self):
    q=a.quiz(self.d,"M01",self.answers("M01"));self.assertTrue(q["passed"]);self.assertEqual(q["score"],100)
 def test_noncritical_miss(self):
    v=self.answers("M01");q=next(q for q in self.d["questions"] if q["module"]=="M01" and not q["critical"]);v[q["id"]]=(q["correct"]+1)%4;r=a.quiz(self.d,"M01",v);self.assertTrue(r["passed"])
 def test_critical_gate(self):
    v=self.answers("M01");q=next(q for q in self.d["questions"] if q["module"]=="M01" and q["critical"]);v[q["id"]]=(q["correct"]+1)%4;r=a.quiz(self.d,"M01",v);self.assertGreater(r["score"],80);self.assertFalse(r["passed"])
 def test_incomplete_quiz(self):
    with self.assertRaises(ValueError):a.quiz(self.d,"M01",{})
 def test_invalid_answer(self):
    v=self.answers("M01");v[next(iter(v))]=True
    with self.assertRaises(ValueError):a.quiz(self.d,"M01",v)
 def test_prereq(self):
    p=a.fresh();self.weeks(p,"M02");self.record(p,"M02")
    self.assertEqual(a.status(self.d,p,TODAY)["complete_modules"],0)
 def test_practice_gate(self):
    p=a.fresh();self.weeks(p,"M01");p["weeks"]["W01"]["safety"]=False;self.record(p,"M01")
    self.assertEqual(a.status(self.d,p,TODAY)["next"]["id"],"W01")
 def test_quiz_next(self):
    p=a.fresh();self.weeks(p,"M01");self.assertEqual(a.status(self.d,p,TODAY)["next"]["kind"],"quiz")
 def test_remediate(self):
    p=a.fresh();self.weeks(p,"M01");v=self.answers("M01");v={k:(x+1)%4 for k,x in v.items()};self.record(p,"M01",v)
    self.assertEqual(a.status(self.d,p,TODAY)["next"]["kind"],"remediation")
 def test_next_week(self):
    p=a.fresh();self.weeks(p,"M01");self.record(p,"M01")
    r=a.status(self.d,p,TODAY);self.assertEqual((r["complete_modules"],r["next"]["id"]),(1,"W03"))
 def test_review(self):
    p=a.fresh();self.weeks(p,"M01");self.record(p,"M01",day="2026-12-20")
    self.assertEqual(a.status(self.d,p,TODAY)["reviews"],[{"module":"M01","due":"2026-12-27"}])
 def test_final(self):
    p=a.fresh()
    for m in self.d["modules"]:self.weeks(p,m["id"]);self.record(p,m["id"])
    self.assertEqual(a.status(self.d,p,TODAY)["next"]["id"],"MON01")
    for k in ["MON01","MON02","MON03"]:p["monographs"][k]=self.portfolio(self.d["rubric"])
    self.assertEqual(a.status(self.d,p,TODAY)["next"]["id"],"FINAL")
    p["final"]=self.portfolio(self.d["final_rubric"]);r=a.status(self.d,p,TODAY)
    self.assertEqual(r["weighted_score"],92);self.assertTrue(r["mastered"])
    p["final"]["scores"]["safety"]=79;r=a.status(self.d,p,TODAY);self.assertGreater(r["weighted_score"],80);self.assertFalse(r["mastered"])
 def test_mono_gate(self):
    r=self.portfolio(self.d["rubric"],95,False);self.assertFalse(a.review_record(r,self.d["rubric"])["passed"])
 def test_invalid_data(self):
    cases=[dict(a.fresh(),extra="x"),dict(a.fresh(),track="unknown"),dict(a.fresh(),weeks={"W00":{"score":99,"safety":True,"date":TODAY}}),dict(a.fresh(),weeks={"W01":{"score":101,"safety":True,"date":TODAY}}),dict(a.fresh(),weeks={"W01":{"score":90,"safety":1,"date":TODAY}}),dict(a.fresh(),weeks={"W01":{"score":90,"safety":True,"date":"2026-02-30"}})]
    for p in cases:
     with self.assertRaises(ValueError):a.validate_state(self.d,p)
 def test_data_no_progress(self):
    self.assertEqual(engine.load(a.DATA/"progress_template.json"),a.fresh())
 def test_preserve_science(self):
    b=engine.load(a.DATA/"discovery_graph.json");g=a.graph(self.d)
    self.assertEqual(g["nodes"][:len(b["nodes"])],b["nodes"]);self.assertEqual(g["edges"][:len(b["edges"])],b["edges"])
    self.assertTrue(all(x["scope"].startswith("curricular;") for x in g["edges"][len(b["edges"]):]))
 def test_html_sync(self):
    s=(a.ROOT/"academy.html").read_text();p=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',s,re.S).group(1));self.assertEqual(p["data"],self.d);self.assertEqual(p["graph"],engine.load(a.DATA/"academy_graph.json"))
if __name__=="__main__":unittest.main()
