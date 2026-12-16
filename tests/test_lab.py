import unittest,tempfile
from pathlib import Path
from research_lab.orchestrator import run
from research_lab.memory import Store
class FakeRetrieval:
    def query(self,q,k):
        return {'evidence':[{'id':'x','path':'x/SKILL.md','offset':0,'text':'biomaterial','score':.8}], 'related':[], 'graphify_concepts':[]}
class FakeProvider:
    def complete(self,system,user):return 'Hypothesis only [L1]'
class LabTests(unittest.TestCase):
    def test_plan(self):
        r=run('test','mycology',FakeRetrieval())
        self.assertEqual(r['agents']['reviewer']['status'],'planned')
    def test_model(self):
        r=run('test','mycology',FakeRetrieval(),FakeProvider())
        self.assertEqual(r['agents']['reviewer']['status'],'generated_unverified')
        self.assertTrue(r['human_review_required'])
    def test_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Store(Path(tmp)/'runs.db')
            self.assertEqual(s.get(s.save({'x':1})),{'x':1})
