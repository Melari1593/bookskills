import unittest,importlib.util,tempfile,math
from pathlib import Path
import tissue as t,academy,lab
class TissueV09(unittest.TestCase):
    def test_diffusion(self):
        for geom in ('slab','sphere'):
            a=t.diffusion(4,32,geom);b=t.diffusion(4,64,geom)
            self.assertLess(b['max_error'],a['max_error']/3)
            self.assertLess(b['balance_residual'],1e-9)
            self.assertTrue(all(0<c<=1 for c in b['c']))
            self.assertAlmostEqual(t.diffusion(0,32,geom)['center_cell'],1)
        with self.assertRaises(ValueError):t.diffusion(-1)
    def test_organoid(self):
        r=t.organoid()['scenarios'];self.assertGreater(r[0]['center'],r[1]['center']);self.assertGreater(r[1]['center'],r[2]['center']);self.assertLess(r[2]['fraction_above_threshold'],1)
    def test_mechanics(self):
        p=t.load(t.EX/'parameters.json')['mechanics'];r=t.mechanics(p)
        self.assertAlmostEqual(r['reuss_bound'],1.5625);self.assertAlmostEqual(r['voigt_bound'],4.6)
        with self.assertRaises(ValueError):t.mechanics({**p,'strain':1})
    def test_scaffold(self):
        r=t.scaffold();self.assertTrue(r['through_connected']);self.assertAlmostEqual(r['porosity'],7/27);self.assertEqual(r['shortest_path_ratio'],1)
        with self.assertRaises(ValueError):t.scaffold(width=0)
        rows=t.demo()['scaffold_sensitivity']['rows'];self.assertEqual(len(rows),4);self.assertGreater(rows[0]['voigt_bound'],rows[-1]['voigt_bound'])
    def test_graph(self):
        r=t.demo();ids={n['id'] for n in r['graph']['nodes']}
        self.assertEqual(len(ids),7);self.assertFalse(r['clinical_validation']);self.assertEqual(r['graph'],t.load(t.ROOT/'references/tissue-demo-graph.json'))
        self.assertTrue(all(e['source'] in ids and e['target'] in ids and e['record_hash'] in r['provenance']['files'].values() and e['falsifier'] for e in r['graph']['edges']))
    def test_physicell(self):
        p=t.EX/'physicell-demo.xml';r=t.physicell_import(p,t.sha(p));self.assertEqual(r['time'],0);self.assertNotIn('cell_count',r)
        with self.assertRaises(ValueError):t.physicell_import(p,'bad')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.xml';p.write_text('<!DOCTYPE foo><MultiCellDS/>')
            with self.assertRaises(ValueError):t.physicell_import(p,t.sha(p))
    def test_manifest(self):
        self.assertEqual(academy.CONFIG['version'],'0.9.0');self.assertEqual(len(lab.LABS),44)
        for n in range(39,45):self.assertEqual(lab.LABS[f'LAB{n}']['tissue_example_hashes'],t.manifest()['files'])
    @unittest.skipUnless(importlib.util.find_spec('fipy'),'optional FiPy')
    def test_fipy(self):
        r=t.fipy_demo()['results'];self.assertLess(r[-1]['max_error'],4e-5);self.assertLess(r[-1]['difference_from_core'],1e-8);self.assertLess(r[-1]['balance_residual'],1e-8)
        from scipy.io import savemat
        with tempfile.TemporaryDirectory() as td:
            x=Path(td)/'x.xml';m=Path(td)/'cells.mat';x.write_text('<MultiCellDS><metadata><current_time units="min">1</current_time></metadata><simplified_data><filename>cells.mat</filename><labels><label index="0">ID</label><label index="1">cell_type</label></labels></simplified_data></MultiCellDS>');savemat(m,{'cells':[[1,2,3],[0,1,1]]});self.assertEqual(t.physicell_import(x,t.sha(x),m,t.sha(m))['cell_type_counts'],{'0':1,'1':2})
    @unittest.skipUnless(importlib.util.find_spec('dolfinx'),'optional DOLFINx')
    def test_fenics(self):
        r=t.fenics_demo()['results'];self.assertLess(r[-1]['diffusion_max_error'],r[0]['diffusion_max_error']);self.assertLess(r[-1]['elastic_displacement_max_error'],1e-10)
if __name__=='__main__':unittest.main()
