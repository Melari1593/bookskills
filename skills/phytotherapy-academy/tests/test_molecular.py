import copy, json, pathlib, re, unittest
import engine, molecular
class TestMolecular(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=engine.load(molecular.DATA/'molecular_snapshot.json')
        cls.g=engine.load(molecular.DATA/'molecular_graph.json')
    def test_six_verified(self):self.assertEqual(molecular.validate(self.s)['verified_identities'],6)
    def test_exact_match(self):
        self.assertEqual(molecular.exact_molecules([{'molecule_structures':{'standard_inchi_key':'OTHER'}},{'molecule_structures':None}],'KEY'),[])
    def test_bad_identity_rejected(self):
        a=copy.deepcopy(self.s);a['compounds'][0]['identity']['InChIKey']='WRONG'
        with self.assertRaises(AssertionError):molecular.validate(a)
    def test_cid_duplicate_rejected(self):
        a=copy.deepcopy(self.s);a['compounds'].append(a['compounds'][0])
        with self.assertRaises(AssertionError):molecular.validate(a)
    def test_old_graph_preserved(self):
        b=engine.load(molecular.DATA/'graph.json')
        self.assertEqual(self.g['edges'][:len(b['edges'])],b['edges'])
        self.assertEqual(self.g['nodes'][:len(b['nodes'])],b['nodes'])
    def test_unique_graph(self):
        n={x['id'] for x in self.g['nodes']};self.assertEqual(len(n),len(self.g['nodes']))
        self.assertTrue(all(e['source'] in n and e['target'] in n and set(e['sources'])<=n for e in self.g['edges']))
        self.assertEqual(len({x['id'] for x in self.g['edges']}),len(self.g['edges']))
    def test_new_edges_never_clinical(self):
        self.assertTrue(all(e['level'] in {'C/U','N/A','U'} for e in self.g['edges'] if e['id'].startswith('MOL-')))
    def test_raw_sources(self):
        for x in self.s['compounds']:
            for ref in x['requests']:
                r=engine.load(molecular.DATA/'molecular_raw'/(ref+'.json'))
                self.assertTrue(r['url'].startswith('https://') and r['retrieved_at'] and r['data'] is not None)
    def test_reproducible_graph(self):self.assertEqual(molecular.graph(self.s),self.g)
    def test_literature_no_promotion(self):
        self.assertTrue(all(p['level']=='U' for x in self.s['compounds'] for p in x['literature']))
    def test_embedded(self):
        h=(molecular.ROOT/'molecular.html').read_text();p=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',h,re.S)[1]);self.assertEqual(p['graph'],self.g)
    def test_failed_identity_stops_retrieval(self):
        class Bad:
            def get(self,*a,**k):raise ValueError('offline')
        r=molecular.fetch_seed(molecular.SEEDS[0],Bad())
        self.assertTrue(r['status']['pubchem'].startswith('error'));self.assertFalse(r['activities']);self.assertFalse(r['literature'])
