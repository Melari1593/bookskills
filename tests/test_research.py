import unittest
from engine.research import assess_coverage,plan
class FakeRetrieval:
    def query(self,q,k):
        return {'evidence':[{'id':'test','path':'test/SKILL.md','offset':0,'text':'biomaterial safety','score':.8}], 'related':[], 'graphify_concepts':[]}
class ResearchTests(unittest.TestCase):
    def test_gap_is_retrieval_gap(self):
        r=plan('test',FakeRetrieval())
        self.assertIn('validation',r['candidate_gaps'])
        self.assertNotIn('safety',r['candidate_gaps'])
        self.assertEqual(r['skills'][0]['id'],'test')
    def test_empty(self):
        self.assertTrue(all(x['status']=='not retrieved' for x in assess_coverage([])))
