import copy,json,tempfile,unittest
from pathlib import Path
import academy,lab,research
class ResearchV03(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.records=research.load_records(academy.REF/'public-data')
    def test_sources_and_provenance(self):
        self.assertEqual(len(self.records),7)
        self.assertEqual({k[0] for k in self.records},set(research.SOURCES))
        for r in self.records.values():self.assertEqual(research.verify(r),r)
        r=copy.deepcopy(next(iter(self.records.values())));r['payload']['title']='Changed'
        with self.assertRaises(ValueError):research.verify(r)
        with self.assertRaises(ValueError):research.url_for('geo','https://other.example/a')
        with self.assertRaises(ValueError):research.normalize('geo','GSE33630',b'<html>error</html>')
    def test_integration(self):
        report=research.integrate(self.records)
        self.assertEqual(len(report['nodes']),7)
        self.assertEqual({x['relation'] for x in report['edges']},{'cross_reference_gene_protein','has_prediction','series_contains_sample'})
        self.assertEqual(len(report['edges']),4)
        self.assertEqual(len(report['geo_descriptive_comparisons']),1)
        self.assertEqual(report['geo_descriptive_comparisons'][0]['shared_probes'],20)
        self.assertTrue(all(e['level'] in ('U','D') for e in report['edges']))
        self.assertFalse(any('pride' in e['source'] or 'pride' in e['target'] for e in report['edges']))
        with tempfile.TemporaryDirectory() as d:
            research.write_results(d,report)
            self.assertTrue((Path(d)/'evidence.csv').is_file())
            with self.assertRaises(ValueError):research.write_results(d,report)
    def test_quantitative(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.csv';b=Path(d)/'b.csv'
            a.write_text('sample_id,feature_id,value\nA,g,1\nB,g,2\nC,g,3\n')
            b.write_text('sample_id,feature_id,value\nX,p,2\nY,p,4\nZ,p,6\n')
            m={'cohort_id':'synthetic-test','same_cohort_confirmed':True,'data_provenance':'synthetic','source_reference':'test fixture','rna_units':'arbitrary','protein_units':'arbitrary','sample_pairs':[{'rna':x,'protein':y} for x,y in zip('ABC','XYZ')],'feature_pairs':[{'gene':'g','protein':'p'}]}
            r=research.quantified(a,b,m);self.assertAlmostEqual(r['results'][0]['pearson_r'],1.)
            self.assertEqual(r['results'][0]['n_complete'],3)
            m['same_cohort_confirmed']=False
            with self.assertRaises(ValueError):research.quantified(a,b,m)
            m['same_cohort_confirmed']=True;m['sample_pairs'][1]['protein']='X'
            with self.assertRaises(ValueError):research.quantified(a,b,m)
    def test_real_notebooks(self):
        self.assertEqual(sum(x['data']=='public_snapshot' for x in lab.LABS.values()),5)
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,3,0))
        for x in lab.LABS.values():
            if x['data']=='public_snapshot':
                for r in x['source_records']:self.assertEqual(self.records[r['source'],r['accession']]['record_sha256'],r['record_sha256'])
if __name__=='__main__':unittest.main()
