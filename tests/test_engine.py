import unittest,tempfile,json
from pathlib import Path
from engine.ingestion import ingest
from engine.skill_recommender import recommend
from engine.graphify_adapter import load_graph

class EngineTests(unittest.TestCase):
    def test_ingest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'SKILL.md').write_text('abc '*100)
            (root/'skills-index.json').write_text(json.dumps({'skills':[{'id':'test','path':'SKILL.md'}]}))
            docs=list(ingest(root,100,20))
            self.assertEqual(docs[1]['offset'],80)
            self.assertEqual(docs[0]['id'],'test')
    def test_recommend(self):
        self.assertEqual(recommend([{'id':'a','score':.1},{'id':'a','score':.8}])[0]['score'],.8)
    def test_graph(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'g.json'
            p.write_text(json.dumps({'nodes':[{'id':'a'},{'id':'b'}],'edges':[{'source':'a','target':'b'}]}))
            self.assertTrue(load_graph(p).has_edge('a','b'))
