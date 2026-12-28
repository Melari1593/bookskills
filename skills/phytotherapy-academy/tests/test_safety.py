import copy, json, re, unittest
import engine,safety
class Safety(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    cls.d=safety.load();cls.g=engine.load(safety.DATA/'safety_graph.json')
 def test_counts(self):self.assertEqual(safety.validate(self.d)['rules'],27)
 def test_cases(self):
    for c in self.d['cases']:
      with self.subTest(c=c['id']):
        r=safety.screen(self.d,c['plant'],c['prep'],c['drugs'],c['contexts'])
        self.assertEqual(sorted(x['id'] for x in r['matches']),sorted(c['expected']))
 def test_aliases(self):
    r=safety.screen(self.d,'PL10','hypericum_oral',['CYCLOSPORINE','tacrolimús'])
    self.assertEqual(r['recognized_drugs'],['ciclosporina','tacrolimus']);self.assertIn('SAFE-R01',[x['id'] for x in r['matches']])
 def test_unknown_med_not_cleared(self):
    r=safety.screen(self.d,'PL10','hypericum_oral',['not_in_catalog'])
    self.assertEqual(r['unknown_drugs'],['not_in_catalog']);self.assertIn('SAFE-R12',[x['id'] for x in r['matches']])
 def test_unknown_prep(self):
    r=safety.screen(self.d,'PL06','unknown',[],['litiasis_biliar'])
    self.assertIn('SAFE-R16',[x['id'] for x in r['matches']]);self.assertTrue(all('no resuelta' in x['scope_status'] for x in r['matches']))
 def test_wrong_prep_rejected(self):
    with self.assertRaises(ValueError):safety.screen(self.d,'PL10','mint_leaf')
 def test_unknown_plant_rejected(self):
    with self.assertRaises(ValueError):safety.screen(self.d,'PL999')
 def test_age_cascade(self):
    r=safety.screen(self.d,'PL08','calendula_oromucosal',age=3)
    self.assertIn('SAFE-R23',[x['id'] for x in r['matches']])
 def test_age_boundary(self):
    r=safety.screen(self.d,'PL06','mint_oil_gi',age=2)
    self.assertNotIn('SAFE-R18',[x['id'] for x in r['matches']]);self.assertEqual(r['status'],'sin_coincidencia_no_evaluado')
 def test_no_safe(self):
    r=safety.screen(self.d,'PL01','unknown');self.assertEqual(r['status'],'sin_coincidencia_no_evaluado');self.assertIn('sin reglas',r['coverage'])
 def test_uncertain_not_high(self):
    r=safety.screen(self.d,'PL07','ginger_medicinal',['warfarina'])
    self.assertEqual(r['matches'][0]['evidence'],'señal clínica incierta');self.assertEqual(r['matches'][0]['priority'],'revision')
 def test_invalid_sources_fail(self):
    d=copy.deepcopy(self.d);d['rules'][0]['sources']=['missing']
    with self.assertRaises(AssertionError):safety.validate(d)
 def test_no_human_claim_upgrade(self):
    base=engine.load(safety.DATA/'molecular_graph.json');self.assertEqual(self.g['edges'][:len(base['edges'])],base['edges']);self.assertEqual(self.g['nodes'][:len(base['nodes'])],base['nodes'])
 def test_graph_integrity(self):
    ids={n['id'] for n in self.g['nodes']};self.assertEqual(len(ids),len(self.g['nodes']))
    self.assertTrue(all(e['source'] in ids and e['target'] in ids and set(e['sources'])<=ids for e in self.g['edges']))
 def test_reproducible_graph(self):
    pv=engine.load(safety.DATA/'safety_pv_snapshot.json');self.assertEqual(safety.graph(self.d,pv),self.g)
 def test_pv_aggregate_no_individuals(self):
    pv=engine.load(safety.DATA/'safety_pv_snapshot.json');self.assertEqual(pv['status'],'retrieved_aggregate')
    self.assertTrue(all(set(x)=={'term','count'} for x in pv['data']['results']));self.assertIn('No son pacientes únicos',pv['limitation'])
 def test_embedded(self):
    h=(safety.ROOT/'safety.html').read_text();x=json.loads(re.search(r'<script type="application/json" id="payload">(.*?)</script>',h,re.S)[1]);self.assertEqual(x['graph'],self.g);self.assertEqual(x['safety'],self.d)
