import unittest,copy,tempfile,importlib.util
from pathlib import Path
import singlecell as s
import academy,lab
class SingleCellV07(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=s.REF/'singlecell-examples';cls.m=s.load(cls.d/'manifest.json');cls.rows,cls.genes=s.read_matrix(cls.d/'cells.csv',cls.m);cls.r=s.demo()
    def test_catalog(self):
        r=s.catalog(s.REF/'singlecell-data');self.assertEqual({x['source'] for x in r['records']},{'hca','scea','hubmap'});self.assertEqual(r['missing_sources'],['cellxgene'])
        for x in r['records']:
            bad=copy.deepcopy(x);bad['payload']['changed']=True
            with self.assertRaises(ValueError):s.verify(bad)
        with self.assertRaises(ValueError):s.url('cellxgene','https://example.org')
    def test_qc(self):
        self.assertEqual(self.r['qc']['retained'],192);self.assertEqual(self.r['qc']['excluded'],1)
        self.assertEqual(len(self.r['composition']),8)
        with self.assertRaises(ValueError):s.read_matrix(self.d/'cells.csv',{**self.m,'matrix_sha256':'invalid'})
    def test_pseudobulk(self):
        b=self.r['pseudobulk'];self.assertEqual(b['eligible_donors'],8);self.assertEqual(b['permutations'],70)
        self.assertTrue(all(x['n_case_donors']==4 and x['n_control_donors']==4 and x['p']<=x['q_bh']<=1 for x in b['results']))
        self.assertGreater(next(x for x in b['results'] if x['gene']=='DEMO_A')['delta_log2_cpm_plus1'],2)
        with self.assertRaises(ValueError):s.pseudobulk(self.rows[:12],self.genes,'epithelial_demo')
    def test_spatial(self):
        a={'cell':'a','section':'S1','cell_type':'A','x':0,'y':0};b={**a,'cell':'b','section':'S2'}
        self.assertEqual(s.spatial([a,b],10)['pair_counts'],{})
        self.assertEqual(len(self.r['spatial']['sections']),8)
        self.assertTrue(all('DEMO_A' in x['moran_i_descriptive'] for x in self.r['spatial']['sections']))
    def test_graph(self):
        self.assertFalse(self.r['clinical_validation']);g=self.r['graph'];ids={x['id'] for x in g['nodes']}
        self.assertTrue(g['edges']);self.assertTrue(all(e['source'] in ids and e['target'] in ids and e['record_hash']==self.m['matrix_sha256'] and e['data_kind']=='synthetic' for e in g['edges']))
    def test_manifest(self):
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,7,0))
        self.assertGreaterEqual(len(lab.LABS),33)
        for k,h in lab.LABS['LAB29']['singlecell_source_hashes'].items():self.assertEqual(s.verify(s.load(s.REF/'singlecell-data'/k))['record_sha256'],h)
    @unittest.skipUnless(importlib.util.find_spec('scanpy') and importlib.util.find_spec('anndata'),'Optional Scanpy dependencies not installed')
    def test_scanpy(self):
        with tempfile.TemporaryDirectory() as td:
            r=s.scanpy_analysis(self.d/'cells.csv',self.m,Path(td)/'out');self.assertEqual(r['shape'],[192,6])
if __name__=='__main__':unittest.main()
