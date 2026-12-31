import json, tempfile, unittest
from pathlib import Path
from Bio import Phylo, SeqIO
from analyze import analysis,ROOT
class TestPipeline(unittest.TestCase):
    def test_frozen(self):
        out=ROOT/'assets/results'; s=json.loads((out/'summary.json').read_text())
        t=Phylo.read(out/'plastid_nj_bootstrap.nwk','newick')
        self.assertEqual(set(s['taxa']),{x.name for x in t.get_terminals()})
        self.assertEqual(sorted(c.confidence for c in t.get_nonterminals() if c.confidence is not None),sorted(x['bootstrap'] for x in s['support']))
        self.assertEqual(len(list(SeqIO.parse(ROOT/'assets/data/proteins.fasta','fasta'))),10)
        graph=json.loads((out/'knowledge_graph.json').read_text()); ids={x['id'] for x in graph['nodes']}
        self.assertTrue(all(x['source'] in ids and x['target'] in ids and x['evidence_source'] for x in graph['edges']))
        with tempfile.TemporaryDirectory() as d:
            new=analysis(ROOT/'assets/data',Path(d),500,42)
            self.assertEqual(new,s)
if __name__=='__main__':unittest.main()
