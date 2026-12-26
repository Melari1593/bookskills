import copy,unittest,tempfile
from pathlib import Path
import academy,lab,discovery as d
class DiscoveryV05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=academy.REF/'discovery-data'
        cls.rs=d.records(sorted(cls.data.glob('*.json')))
        cls.m=d.load(academy.REF/'discovery-examples/thyroid.json')
        cls.r=d.prioritize(cls.rs,cls.m)
    def test_integrity(self):
        self.assertEqual(len(self.rs),14)
        self.assertEqual({x['source'] for x in self.rs},set(d.SOURCES))
        for r in self.rs:self.assertEqual(d.verify(r),r)
        x=copy.deepcopy(self.rs[0]);x['payload']['changed']=True
        with self.assertRaises(ValueError):d.verify(x)
        for l in lab.LABS.values():
            for name,hash_ in l.get('discovery_source_hashes',{}).items():self.assertEqual(d.records([self.data/name])[0]['record_sha256'],hash_)
    def test_urls(self):
        self.assertIn('/lookup/id/',d.url('ensembl','gene','ENSG00000157764'))
        for s,k,i in [('ensembl','gene','https://bad.example'),('gtex','expression','ENSG00000157764'),('chembl','mechanisms','P15056'),('hpa','gene','EGFR')]:
            with self.assertRaises(ValueError):d.url(s,k,i)
    def test_identity_and_dataset(self):
        by={x['symbol']:x for x in self.r['candidates']}
        self.assertTrue(all(x['identity_confirmed'] for x in by.values()))
        self.assertEqual(by['BRAF']['uniprot'],['P15056']);self.assertEqual(by['TPO']['uniprot'],['P07202'])
        self.assertEqual(by['TPO']['tissue_fraction_of_max'],1)
        self.assertGreater(by['TPO']['normal_tissue_median_tpm'],by['BRAF']['normal_tissue_median_tpm'])
        with self.assertRaises(ValueError):d.prioritize(self.rs,{**self.m,'dataset':'gtex_v10'})
        with self.assertRaises(ValueError):d.prioritize(self.rs,{**self.m,'disease_id':'MONDO_0004992'})
    def test_weights(self):
        for x in self.r['candidates']:
            self.assertAlmostEqual(x['biomarker_triage'],.6*x['association']+.4*x['tissue_fraction_of_max'])
            self.assertAlmostEqual(x['target_triage'],.7*x['association']+.3*float(x['direct_mechanism_count']>0))
        self.assertEqual(len(self.r['sensitivity']['biomarker']),3)
    def test_missing(self):
        rs=[x for x in self.rs if not(x['source']=='gtex' and x['kind']=='expression')]
        r=d.prioritize(rs,self.m)
        self.assertTrue(all(x['biomarker_triage'] is None for x in r['candidates']))
        self.assertEqual(r['ranks']['biomarker_triage'],[])
        rs=[x for x in self.rs if x['source']!='chembl']
        self.assertTrue(all(x['target_triage'] is None for x in d.prioritize(rs,self.m)['candidates']))
        with self.assertRaises(ValueError):d.prioritize(self.rs+[self.rs[0]],self.m)
    def test_graph_and_hypotheses(self):
        g=self.r['graph'];ids={n['id'] for n in g['nodes']};hashes={r['record_sha256'] for r in self.rs}
        self.assertEqual(len(ids),len(g['nodes']))
        self.assertTrue(all(e['source'] in ids and e['target'] in ids and e['record_hash'] in hashes and e['level']=='U' for e in g['edges']))
        for x in self.r['candidates']:
            self.assertEqual(x['clinical_validation'],'not_assessed')
            self.assertTrue(x['hypotheses'])
            for h in x['hypotheses']:self.assertTrue(h['status']=='unvalidated' and h['falsifier'] and set(h['record_hashes'].values())<=hashes)
    def test_labs(self):
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,5,0));self.assertGreaterEqual(len(lab.LABS),23)
        with tempfile.TemporaryDirectory() as td:
            for n in range(19,24):self.assertEqual(lab.run(f'LAB{n}',td)['status'],'passed')
if __name__=='__main__':unittest.main()
