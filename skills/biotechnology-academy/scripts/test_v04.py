import copy,json,math,tempfile,unittest
from pathlib import Path
import ai_lab as a,academy,lab
class ResearchV04(unittest.TestCase):
    data=academy.REF/'ai-lab-data'
    ex=academy.REF/'ai-lab-examples'
    @classmethod
    def setUpClass(cls):cls.rs=a.load_records(sorted(cls.data.glob('*.json')))
    def test_live_snapshots(self):
        self.assertEqual({r['source'] for r in self.rs},set(a.DOCS))
        self.assertEqual(len(self.rs),5)
        x=copy.deepcopy(self.rs[0]);x['payload']['altered']=True
        with self.assertRaises(ValueError):a.verify(x)
        for l in lab.LABS.values():
            for name,hs in l.get('ai_source_hashes',{}).items():self.assertEqual([r['record_sha256'] for r in a.load_records([self.data/name])],hs)
    def test_urls(self):
        self.assertIn('esearch.fcgi',a.query_url('pubmed','TPO'))
        self.assertIn('cursorMark=',a.query_url('europepmc','TPO'))
        self.assertIn('/mapping/UniProt/P07202/pathways',a.query_url('reactome','UniProt:P07202'))
        self.assertIn('add_nodes=0',a.query_url('string','TPO,TG'))
        for source,q in [('reactome','https://bad.example'),('string','TPO,TPO'),('string','TPO,https://bad.example')]:
            with self.assertRaises(ValueError):a.query_url(source,q)
    def test_review(self):
        r=a.review(self.rs,a.read_json(self.ex/'protocol.json'),[])
        self.assertEqual(r['retrieved'],10);self.assertEqual(r['unique'],7);self.assertEqual(r['deduplicated'],3)
        self.assertEqual(r['counts']['pending'],7);self.assertFalse(r['complete'])
        i=r['candidates'][0]['id'];dec={'id':i,'status':'included','reviewer':'R1','reason':'example'}
        with self.assertRaises(ValueError):a.review(self.rs,r['protocol'],[dec])
        dec['fulltext_reference']='synthetic-test-only'
        self.assertEqual(a.review(self.rs,r['protocol'],[dec])['counts']['included'],1)
        with self.assertRaises(ValueError):a.review(self.rs,r['protocol'],[dec,dec])
        p=copy.deepcopy(r['protocol']);p['search_strategy']['pubmed']='different'
        with self.assertRaises(ValueError):a.review(self.rs,p,[])
    def test_differential(self):
        m=a.read_json(self.ex/'expression-manifest.json');r=a.differential(self.ex/'expression.csv',m)
        by={x['feature_id']:x for x in r['results']}
        self.assertEqual(r['permutations'],70);self.assertAlmostEqual(by['SIM_A']['log2_fold_change'],4);self.assertAlmostEqual(by['SIM_A']['p_value'],2/70)
        self.assertAlmostEqual(by['SIM_A']['fdr_bh'],4/70);self.assertEqual(by['SIM_C']['p_value'],1)
        for key,value in [('scale','counts'),('exchangeability_confirmed',False),('case',m['control'])]:
            with self.assertRaises(ValueError):a.differential(self.ex/'expression.csv',{**m,key:value})
    def test_enrichment(self):
        h=a.read_json(self.ex/'hits.json');u=a.read_json(self.ex/'universe.json');s=a.read_json(self.ex/'gene-sets.json')
        r=a.enrichment(h,u,s);x=r['results'][0]
        self.assertAlmostEqual(x['p_value'],math.comb(5,4)/math.comb(20,4));self.assertAlmostEqual(x['fdr_bh'],x['p_value']*3)
        self.assertEqual(len(r['results']),3)
        with self.assertRaises(ValueError):a.enrichment(h+['out'],u,s)
        with self.assertRaises(ValueError):a.enrichment(h,u,{**s,'release':''})
    def test_graph_and_reactome_mapping(self):
        g=a.graph(self.rs);ids={n['id'] for n in g['nodes']}
        self.assertEqual(len(ids),len(g['nodes']))
        self.assertTrue(all(e['source'] in ids and e['target'] in ids and e['level']=='U' for e in g['edges']))
        self.assertEqual({e['relation'] for e in g['edges']},{'functional_association','catalog_pathway_membership'})
        self.assertTrue(any(e['source']=='uniprot:P07202' and e['target']=='reactome:R-HSA-209968' for e in g['edges']))
        r=a.reactome_sets(self.rs,['P07202'],'test release declaration')
        self.assertIn('P07202',r['gene_sets']['R-HSA-209968'])
        with self.assertRaises(ValueError):a.reactome_sets(self.rs,['P07202','P00001'],'test')
        embedded=(a.ROOT/'assets/research-graph.html').read_text().split('id="example">')[1].split('</script>')[0]
        self.assertEqual(json.loads(embedded),g)
    def test_new_labs_and_config(self):
        self.assertGreaterEqual(tuple(map(int,academy.CONFIG['version'].split('.'))),(0,4,0));self.assertGreaterEqual(len(lab.LABS),18)
        with tempfile.TemporaryDirectory() as d:
            for n in range(14,19):self.assertEqual(lab.run(f'LAB{n}',d)['status'],'passed')
if __name__=='__main__':unittest.main()
