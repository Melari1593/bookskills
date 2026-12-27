import copy,importlib.util,json,math,tempfile,unittest
from pathlib import Path
import systems as s
import academy,lab
class SystemsV08(unittest.TestCase):
    def test_catalog(self):
        r=s.catalog();self.assertEqual(len(r['records']),3);self.assertEqual(r['missing_sources'],['kegg'])
        for v in r['records']:
            bad=copy.deepcopy(v);bad['payload']['name']='changed'
            with self.assertRaises(ValueError):s.verify(bad)
        for value in ('https://evil.org','hsa04350/','../BIOMD0000000064'):
            with self.assertRaises(ValueError):s.url('kegg',value)
        with self.assertRaises(ValueError):s.fetch('kegg','hsa04350')
    def test_dynamics(self):
        p=s.load(s.EX/'parameters.json');r=s.simulate(p)
        self.assertAlmostEqual(r['endpoint']['signal'],math.exp(-p['signal_decay']*20),places=8)
        self.assertTrue(all(0<=v['activation']<=1 and v['matrix']>=0 for v in r['series']))
        q=s.sensitivity(p);self.assertLess(q['step_halving_error'],1e-6);self.assertEqual(len(q['sensitivity']),4)
        scenarios=s.scenario_coupling(p)['cases'];self.assertEqual(len(scenarios),5);self.assertAlmostEqual(scenarios[2]['endpoint']['matrix'],scenarios[3]['endpoint']['matrix']);self.assertLess(scenarios[-1]['endpoint']['matrix'],scenarios[0]['endpoint']['matrix'])
        with self.assertRaises(ValueError):s.simulate(p,dt=0)
        with self.assertRaises(ValueError):s.simulate({**p,'signal_decay':float('nan')})
    def test_imports(self):
        m=s.manifest();p=s.EX/'scenic.csv';self.assertEqual(len(s.import_scenic(p,m['files'][p.name])),3)
        with self.assertRaises(ValueError):s.import_scenic(p,'bad')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.csv';p.write_text('TF,target,importance\nA,B,nan\n')
            with self.assertRaises(ValueError):s.import_scenic(p,s.sha(p))
        p=s.EX/'liana.csv';self.assertEqual(len(s.import_liana(p,m['files'][p.name])),2)
    def test_graph(self):
        r=s.demo();g=r['graph'];ids={n['id'] for n in g['nodes']};hashes=set(r['provenance']['files'].values())
        self.assertFalse(g['clinical_validation'])
        self.assertEqual({v['layer'] for v in g['nodes']},{'regulation','cell','communication','dynamics','metabolism'})
        self.assertTrue(all(e['source'] in ids and e['target'] in ids and e['record_hash'] in hashes for e in g['edges']))
        self.assertTrue(any(e.get('falsifier') for e in g['edges']))
    def test_manifest(self):
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,8,0));self.assertGreaterEqual(len(lab.LABS),38)
        for n in range(34,39): self.assertEqual(lab.LABS[f'LAB{n}']['systems_example_hashes'],s.manifest()['files'])
    @unittest.skipUnless(importlib.util.find_spec('cobra') and importlib.util.find_spec('libsbml'),'optional COBRApy/libSBML environment')
    def test_cobra(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'out';r=s.cobra_demo(p);self.assertEqual(r['objective'],10);self.assertEqual(r['limited_objective'],5)
            self.assertEqual(r['fva_at_90_percent']['DEMO_out']['minimum'],9)
            self.assertEqual(s.sbml_check(p/'demo.xml')['reactions'],3)
            imported=s.cobra_model(p/'demo.xml',s.sha(p/'demo.xml'),['DEMO_out'],'synthetic');self.assertEqual(imported['objective_value'],10)
            bad=Path(td)/'bad.xml';bad.write_text('<!DOCTYPE foo><foo />')
            with self.assertRaises(ValueError):s.sbml_check(bad)
    @unittest.skipUnless(importlib.util.find_spec('liana'),'optional LIANA environment')
    def test_liana(self):
        with tempfile.TemporaryDirectory() as td:
            r=s.liana_demo(Path(td)/'out');self.assertEqual(r['cells'],48);self.assertEqual(len(r['candidates']),4)
            best=max(r['candidates'],key=lambda v:v['lr_means']);self.assertEqual((best['source'],best['target']),('sender','receiver'))
    @unittest.skipUnless(importlib.util.find_spec('pyscenic'),'separate SCENIC environment')
    def test_scenic(self):
        with tempfile.TemporaryDirectory() as td:
            r=s.scenic_demo(Path(td)/'out');self.assertEqual(r['cells'],24);self.assertGreater(r['auc_mean_high'],r['auc_mean_baseline'])
if __name__=='__main__':unittest.main()
