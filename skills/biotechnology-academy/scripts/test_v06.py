import copy, unittest
import precision as p
import academy,lab
class PrecisionV06(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs=p.records(p.REF/'precision-data');cls.demo=p.demo()
        d=p.REF/'precision-examples'
        cls.m=p.load(d/'manifest.json');cls.train=p.read_csv(d/'train.csv');cls.external=p.read_csv(d/'external.csv')
    def test_sources(self):
        self.assertEqual(len(self.rs),5)
        for r in self.rs:
            self.assertEqual(p.verify(r),r)
            bad=copy.deepcopy(r);bad['payload']['changed']=True
            with self.assertRaises(ValueError):p.verify(bad)
        self.assertEqual(len(p.catalog(self.rs)['graph']['edges']),5)
        with self.assertRaises(ValueError):p.url('encode','https://bad.example')
        with self.assertRaises(ValueError):p.url('roadmap','12345')
        g=next(r for r in self.rs if r['source']=='gdc')
        self.assertIn('Methylation Beta Value',g['payload']['file_counts'])
    def test_methylation(self):
        r=self.demo['methylation']['results'];self.assertGreater(r[0]['delta_beta'],0);self.assertTrue(all(0<=x['p']<=x['q_bh']<=1 for x in r))
        bad=copy.deepcopy(self.train);bad[0]['cg_demo1']='1.1'
        with self.assertRaises(ValueError):p.methylation(bad,['cg_demo1'],99)
        self.assertEqual(p.bh([.01,.04,.03]),[.03,.04,.04])
    def test_overlap(self):
        m=self.m;self.assertEqual(self.demo['overlap'],[{'left':'demo_promoter','right':'demo_H3K4me3','overlap_bp':100}])
        with self.assertRaises(ValueError):p.overlap(m['regions'],m['peaks'],'GRCh37','GRCh38')
    def test_integration(self):
        self.assertEqual(self.demo['protein_integration']['matched'],115);self.assertEqual(self.demo['integration']['matched'],117);self.assertEqual(self.demo['integration']['left_only'],3)
        with self.assertRaises(ValueError):p.integrate(self.train,self.train,{**self.m['integration'],'same_biospecimen_confirmed':False})
    def test_external(self):
        r=self.demo['model'];self.assertFalse(r['clinical_validation']);self.assertEqual(r['external']['n'],100)
        self.assertAlmostEqual(r['external']['auc'],.742);self.assertEqual(r['train_apparent']['n'],120)
        x=copy.deepcopy(self.external)
        for a in x:a['label']=str(1-int(a['label']))
        self.assertEqual(p.model(self.train,x,self.m['model'])['frozen_model'],r['frozen_model'])
    def test_leakage(self):
        m=self.m['model']
        with self.assertRaises(ValueError):p.model(self.train,self.train,m)
        with self.assertRaises(ValueError):p.model(self.train,self.external,{**m,'external_family':m['train_family']})
        with self.assertRaises(ValueError):p.model(self.train,self.external,{**m,'train_family':'TCGA-THCA','external_family':'cBioPortal TCGA THCA'})
    def test_manifest(self):
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,6,0))
        for n in range(24,29):
            l=lab.LABS[f'LAB{n}']
            for k,h in l.get('precision_source_hashes',{}).items():self.assertEqual(p.verify(p.load(p.REF/'precision-data'/k))['record_sha256'],h)
            for k,h in l.get('precision_example_hashes',{}).items():self.assertEqual(p.sha((p.REF/'precision-examples'/k).read_bytes()),h)
if __name__=='__main__':unittest.main()
