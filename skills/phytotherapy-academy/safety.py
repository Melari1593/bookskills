"""Clinical Safety & Interaction Engine — educational, not patient-facing decision support."""
import argparse, collections, csv, datetime, hashlib, json, re, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import engine
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'data'
DISCLAIMER='Herramienta docente incompleta. No permite confirmar que una combinación sea segura, diagnosticar, prescribir o cambiar medicamentos.'
PRIORITIES={'prioritaria':0,'revision':1}
KNOWN_EVIDENCE={'contraindicación documentada en alcance','advertencia documentada','precaución por datos insuficientes','señal clínica incierta'}
AGES=[2,4,6,12,18]
def load():return engine.load(DATA/'safety.json')
def aliases(d):
    out={}
    for canonical,others in d['drug_aliases'].items():
        for x in [canonical,canonical.replace('_',' '),*others]:
            k=engine.key(x.strip());assert k not in out or out[k]==canonical;out[k]=canonical
    return out
def validate(d):
    a=engine.load();pids={x['id'] for x in a['plants']}
    ids={s['id'] for s in d['sources']};assert len(ids)==len(d['sources'])
    for s in d['sources']:assert s['url'].startswith('https://') and s['section'] and s['checked'] and s['kind']
    for p,preps in d['preparations'].items():assert p in pids and len({x['id'] for x in preps})==len(preps)
    seen=set();byplant=collections.Counter()
    for r in d['rules']:
        assert r['id'] not in seen;seen.add(r['id']);byplant[r['plant_id']]+=1
        assert r['plant_id'] in pids and set(r['preparations'])<={p['id'] for p in d['preparations'][r['plant_id']]}
        assert r['preparations'] and r['sources'] and set(r['sources'])<=ids
        assert r['priority'] in PRIORITIES and r['evidence'] in KNOWN_EVIDENCE
        assert r['summary'] and r['limitation'] and r['values'] and r['title']
        assert r['trigger'] in {'drug','context'}
        assert set(r['values'])<=set(d['drug_aliases'] if r['trigger']=='drug' else d['contexts'])
        if r['evidence']=='señal clínica incierta':assert r['priority']=='revision'
    gap={x['plant_id'] for x in d['gaps']};assert len(gap)==len(d['gaps'])
    assert not gap.intersection(byplant) and gap|set(byplant)==pids
    aliases(d)
    return {'rules':len(seen),'sources':len(ids),'covered_taxa':len(byplant),'taxa_without_curated_rules':len(gap),'cases':len(d['cases']),'drug_terms':len(d['drug_aliases'])}
def screen(d,plant,prep='unknown',drugs=(),contexts=(),age=None):
    plants={p['id'] for p in engine.load()['plants']}
    if plant not in plants:raise ValueError('Taxón no reconocido; no evaluado.')
    valid={p['id'] for p in d['preparations'].get(plant,[])}
    if prep not in valid|{'unknown'}:raise ValueError('Preparación no pertenece al taxón; no evaluado.')
    contexts=set(contexts);unknown_contexts=sorted(contexts-set(d['contexts']));ctx=contexts.intersection(d['contexts'])
    if age is not None:
        if not 0<=age<=120:raise ValueError('Edad fuera de rango para caso docente.')
        for a in AGES:
            if age<a:ctx.add('menor_'+str(a))
    # A smaller threshold implies larger thresholds; avoid false negative if the trainee selects one only.
    for a in AGES:
        if 'menor_'+str(a) in ctx:
            ctx.update('menor_'+str(b) for b in AGES if b>=a)
    lookup=aliases(d);recognized=set();unknown=[]
    for x in drugs:
        if not x.strip():continue
        k=engine.key(x.strip())
        if k in lookup:recognized.add(lookup[k])
        else:unknown.append(x.strip())
    if recognized or unknown:ctx.add('cualquier_medicacion')
    hits=[]
    for r in d['rules']:
        if r['plant_id']!=plant or (prep!='unknown' and prep not in r['preparations']):continue
        matched=sorted(set(r['values'])&(recognized if r['trigger']=='drug' else ctx))
        if matched:hits.append({**r,'matched':matched,'scope_status':'preparación no resuelta: alerta potencial, no aplicar sin verificar' if prep=='unknown' else 'coincide la categoría declarada; confirmar producto concreto'})
    hits.sort(key=lambda r:(PRIORITIES[r['priority']],r['id']))
    return {'status':'alertas_para_revision' if hits else 'sin_coincidencia_no_evaluado','plant_id':plant,'preparation':prep,'recognized_drugs':sorted(recognized),'unknown_drugs':unknown,'unknown_contexts':unknown_contexts,'matches':hits,'coverage':'sin reglas específicas en esta edición' if plant in {g['plant_id'] for g in d['gaps']} else 'parcial, no exhaustiva','disclaimer':DISCLAIMER}
PV_QUERY='patient.drug.medicinalproduct:("ST JOHNS WORT" OR "ST JOHN\'S WORT" OR "HYPERICUM PERFORATUM")'
def fetch_pv():
    url='https://api.fda.gov/drug/event.json?'+urllib.parse.urlencode({'search':PV_QUERY,'count':'patient.reaction.reactionmeddrapt.exact','limit':8})
    out={'id':'SAFE-PV01','query':PV_QUERY,'url':url,'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'pending','source':'SAFE-S16','limitation':'Agregados de notificaciones FAERS que coinciden con nombres declarados. No son pacientes únicos, incidencia, riesgo relativo, causalidad ni evidencia de una interacción específica. Mayúsculas y nombres variantes pueden afectar la recuperación.'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'PhytotherapyAcademy/0.4'}),timeout=20) as f:data=json.load(f)
        if not isinstance(data.get('results'),list) or any(not isinstance(x.get('count'),int) or not isinstance(x.get('term'),str) for x in data['results']):raise ValueError('unexpected aggregate format')
        out.update(status='retrieved_aggregate',data=data)
    except urllib.error.HTTPError as ex:out.update(status='no_result_or_error',error='HTTP '+str(ex.code))
    except Exception as ex:out.update(status='error',error=str(ex))
    engine.save_json(DATA/'safety_pv_snapshot.json',out);return out
def graph(d,pv):
    base=engine.load(DATA/'molecular_graph.json');nodes={n['id']:n for n in base['nodes']};edges=list(base['edges'])
    def n(i,k,label,**meta):nodes.setdefault(i,{'id':i,'type':k,'label':label,**meta})
    def e(s,t,r,refs,**meta):edges.append({'id':'SE-'+str(len(edges)+1),'source':s,'target':t,'relation':r,'sources':refs,'scope':'alerta educativa de seguridad; no causalidad, no prescripción',**meta})
    for s in d['sources']:n(s['id'],'fuente seguridad',s['title'],url=s['url'],metadata=s)
    for p,ps in d['preparations'].items():
        for prep in ps:n('PREP:'+prep['id'],'categoría de preparación',prep['label'])
    for r in d['rules']:
        i=r['id'];n(i,'alerta educativa',r['title'],metadata=r)
        e(r['plant_id'],i,'regla de seguridad documentada',r['sources'],priority=r['priority'])
        for p in r['preparations']:e(i,'PREP:'+p,'alcance de preparación',r['sources'])
        for v in r['values']:
            t=('MED:' if r['trigger']=='drug' else 'CTX:')+v
            n(t,'medicamento o categoría' if r['trigger']=='drug' else 'contexto de revisión',v.replace('_',' ') if r['trigger']=='drug' else d['contexts'][v])
            e(i,t,'desencadenante a revisar',r['sources'],evidence=r['evidence'])
        for s in r['sources']:e(i,s,'documentada en',[s])
    for g in d['gaps']:
        i='GAP:'+g['plant_id'];n(i,'brecha de seguridad',g['reason']);e(g['plant_id'],i,'no evaluado en esta edición',[],evidence='U')
    if pv:
        i=pv['id'];n(i,'agregado de farmacovigilancia',pv['status'],metadata={k:v for k,v in pv.items() if k!='data'},url=pv['url'])
        e(i,'SAFE-S16','metodología de consulta',['SAFE-S16'],evidence='U; no causal')
    assert all(x['source'] in nodes and x['target'] in nodes and set(x['sources'])<=set(nodes) for x in edges)
    return {'schema_version':'0.4.0','kind':'atlas contextual + molecular + seguridad; no causal','nodes':list(nodes.values()),'edges':edges}
def build():
    d=load();stats=validate(d);p=DATA/'safety_pv_snapshot.json';pv=engine.load(p) if p.exists() else None;g=graph(d,pv);stats.update(nodes=len(g['nodes']),edges=len(g['edges']),pv_status=pv['status'] if pv else 'not_retrieved')
    engine.save_json(DATA/'safety_graph.json',g);engine.graphml(g,DATA/'safety_graph.graphml');engine.save_json(DATA/'safety_summary.json',stats)
    with (DATA/'safety_rules.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(d['rules'][0]));writer.writeheader()
        for r in d['rules']:writer.writerow({k:'; '.join(v) if isinstance(v,list) else v for k,v in r.items()})
    payload=json.dumps({'safety':d,'graph':g,'summary':stats,'plants':[{'id':x['id'],'name':x['name'],'taxon':x['taxon']} for x in engine.load()['plants']],'pv':pv,'disclaimer':DISCLAIMER},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (ROOT/'safety.html').write_text((ROOT/'assets'/'safety.template.html').read_text(encoding='utf8').replace('__DATA__',payload),encoding='utf8')
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    for a in ['validate','build','fetch-pv']:sub.add_parser(a)
    s=sub.add_parser('screen');s.add_argument('plant');s.add_argument('--prep',default='unknown');s.add_argument('--drug',action='append',default=[]);s.add_argument('--context',action='append',default=[]);s.add_argument('--age',type=float)
    a=p.parse_args()
    if a.action=='validate':out=validate(load())
    elif a.action=='build':out=build()
    elif a.action=='fetch-pv':out=fetch_pv()
    else:out=screen(load(),a.plant,a.prep,a.drug,a.context,a.age)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
