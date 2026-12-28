"""Phytotherapy Academy v0.3 — evidence-preserving molecular discovery.
Live mode is bounded; snapshot mode is deterministic and offline.
No molecular or clinical efficacy inference from identifiers/bioassays.
"""
import argparse, concurrent.futures, datetime, hashlib, json, os, csv, pathlib, re, threading, time, urllib.parse, urllib.request, urllib.error
import engine
ROOT=pathlib.Path(__file__).resolve().parent
DATA=ROOT/'data'
PUG='https://pubchem.ncbi.nlm.nih.gov/rest/pug'
CHEMBL='https://www.ebi.ac.uk/chembl/api/data'
ENTREZ='https://eutils.ncbi.nlm.nih.gov/entrez/eutils'
LIMITATION='Identidad química o resultado de bioensayo; no demuestra efecto de una preparación vegetal ni eficacia/seguridad clínica.'
SEEDS=[
 ('Quercetina','quercetin',5280343,'REFJWTPEDVJJIY-UHFFFAOYSA-N','PL01','CL01'),
 ('Kaempferol','kaempferol',5280863,'IYRMWMYZSQPJKC-UHFFFAOYSA-N','PL01','CL01'),
 ('Vitexina','vitexin',5280441,'SGEWCQFRYRRZDC-VPRICQMDSA-N','PL05','CL10'),
 ('Orientina','orientin',5281675,'PLAPMLGJVGLZOV-VPRICQMDSA-N','PL05','CL10'),
 ('6-Gingerol','6-gingerol',442793,'NLDDIKRKFXEWBK-AWEZNQCLSA-N','PL07','CL14'),
 ('6-Shogaol','6-shogaol',5281794,'OQWKEEOHDMUXEO-BQYQJAHWSA-N','PL07','CL14'),
]
class Client:
    def __init__(self, raw=DATA/'molecular_raw', opener=urllib.request.urlopen):
        self.raw=pathlib.Path(raw);self.raw.mkdir(parents=True,exist_ok=True);self.opener=opener
        self.lock=threading.Lock();self.last={}
    def get(self,base,path,params=None):
        url=base+'/'+path.lstrip('/')+('?' + urllib.parse.urlencode(params) if params else '')
        host=urllib.parse.urlparse(url).netloc
        ref=hashlib.sha256(url.encode()).hexdigest()[:20];file=self.raw/(ref+'.json')
        if file.exists():return json.loads(file.read_text(encoding='utf8'))['data'],ref
        with self.lock:
            delay=.4-(time.monotonic()-self.last.get(host,0))
            if delay>0:time.sleep(delay)
            self.last[host]=time.monotonic()
        for attempt in range(2):
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'PhytotherapyAcademy/0.3 educational research','Accept':'application/json'})
                with self.opener(req,timeout=18) as response:
                    data=json.load(response)
                stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
                entry={'url':url,'retrieved_at':stamp,'data':data}
                temp=file.with_suffix('.tmp.'+str(threading.get_ident()));temp.write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n',encoding='utf8');os.replace(temp,file)
                return data,ref
            except (urllib.error.URLError,TimeoutError) as e:
                if attempt==0 and (not isinstance(e,urllib.error.HTTPError) or e.code in (429,500,502,503,504)):time.sleep(1);continue
                raise
        raise RuntimeError('retry exhausted')
def exact_molecules(rows,key):
    return [m for m in rows if (m.get('molecule_structures') or {}).get('standard_inchi_key')==key]
def fetch_seed(seed,client,limit=2,pubmed=True):
    label,name,cid,key,plant,claim=seed
    result={'label':label,'query_name':name,'cid':cid,'expected_inchikey':key,'plant_id':plant,'claim_id':claim,'identity_scope':'Candidato estructural para el nombre; no confirma estereoquímica, pureza ni concentración en la muestra.','status':{},'requests':[],'activities':[],'literature':[]}
    def fetch(base,path,params=None):
        d,ref=client.get(base,path,params);result['requests'].append(ref);return d,ref
    try:
        d,r=fetch(PUG,f'compound/cid/{cid}/property/MolecularFormula,MolecularWeight,InChIKey,SMILES/JSON')
        row=d['PropertyTable']['Properties'][0]
        if row['CID']!=cid or row['InChIKey']!=key:raise ValueError('CID/InChIKey mismatch')
        result['identity']={**row,'raw_ref':r};result['status']['pubchem']='verified_exact'
    except Exception as e:result['status']['pubchem']='error: '+str(e);return result
    try:
        d,r=fetch(CHEMBL,'molecule.json',{'molecule_structures__standard_inchi_key':key,'limit':10})
        matches=exact_molecules(d.get('molecules',[]),key)
        result['chembl_matches']=[{'chembl_id':m['molecule_chembl_id'],'name':m.get('pref_name'),'raw_ref':r} for m in matches]
        result['status']['chembl']='exact_unique' if len(matches)==1 else ('ambiguous' if matches else 'no_exact_match')
        if len(matches)==1 and d.get('page_meta',{}).get('total_count',len(matches))==1:
            mid=matches[0]['molecule_chembl_id']
            d,r=fetch(CHEMBL,'activity.json',{'molecule_chembl_id':mid,'standard_type':'IC50','standard_units':'nM','standard_relation':'=','assay_type':'B','target_organism':'Homo sapiens','limit':limit,'order_by':'activity_id'})
            result['activity_total']=d.get('page_meta',{}).get('total_count')
            for a in d.get('activities',[]):
                fields=('activity_id','molecule_chembl_id','target_chembl_id','target_pref_name','target_organism','assay_organism','assay_chembl_id','assay_type','assay_description','standard_type','standard_relation','standard_value','standard_units','data_validity_comment','document_chembl_id','pchembl_value')
                if a.get('molecule_chembl_id')!=mid:raise ValueError('activity identity mismatch')
                record={k:a.get(k) for k in fields};record.update(raw_ref=r,level='C_or_U_pending_review',scope='bioensayo recuperado, no evaluado; target_organism se refiere a la anotación de diana',limitation=LIMITATION)
                tid=a.get('target_chembl_id')
                if tid:
                    try:
                        t,tr=fetch(CHEMBL,f'target/{tid}.json');record['target']={'type':t.get('target_type'),'organism':t.get('organism'),'name':t.get('pref_name'),'uniprot_accessions':[c['accession'] for c in t.get('target_components',[]) if c.get('accession')], 'raw_ref':tr}
                    except Exception as e:record['target_error']=str(e)
                docid=a.get('document_chembl_id')
                if docid:
                    try:
                        doc,dr=fetch(CHEMBL,f'document/{docid}.json');record['document']={'chembl_id':docid,'pmid':doc.get('pubmed_id'),'doi':doc.get('doi'),'title':doc.get('title'),'raw_ref':dr}
                    except Exception as e:record['document_error']=str(e)
                result['activities'].append(record)
            result['status']['activity']='retrieved_sample'
    except Exception as e:result['status']['chembl_error']=str(e)
    if pubmed:
        try:
            q=f'("{name}"[Title/Abstract]) AND (pharmacology[Title/Abstract] OR mechanism[Title/Abstract])'
            d,r=fetch(ENTREZ,'esearch.fcgi',{'db':'pubmed','term':q,'retmode':'json','retmax':3,'sort':'relevance','tool':'phytotherapy_academy'})
            ids=d['esearchresult']['idlist'];result['pubmed_query']=q;result['pubmed_total']=d['esearchresult']['count']
            if ids:
                d,r=fetch(ENTREZ,'esummary.fcgi',{'db':'pubmed','id':','.join(ids),'retmode':'json','tool':'phytotherapy_academy'})
                result['literature']=[{'pmid':i,'title':d['result'][i].get('title'),'year':d['result'][i].get('pubdate'),'journal':d['result'][i].get('source'),'raw_ref':r,'level':'U','status':'Resultado bibliográfico sin evaluación de texto completo'} for i in ids if i in d['result']]
            result['status']['pubmed']='retrieved_candidates'
        except Exception as e:result['status']['pubmed']='error: '+str(e)
    return result
def validate(snapshot):
    atlas=engine.load();claims={c['id']:(p['id'],c) for p in atlas['plants'] for c in p['claims']}
    ids=set();actids=set()
    for x in snapshot['compounds']:
        assert x['cid'] not in ids;ids.add(x['cid']);p,c=claims[x['claim_id']]
        assert p==x['plant_id'] and any(e['kind']=='compuesto' and e['label']==x['label'] for e in c['entities'])
        if x.get('identity'):assert x['identity']['CID']==x['cid'] and x['identity']['InChIKey']==x['expected_inchikey']
        for a in x['activities']:
            assert a['activity_id'] not in actids;actids.add(a['activity_id'])
            assert a['molecule_chembl_id'] in [m['chembl_id'] for m in x.get('chembl_matches',[])]
            assert a['standard_type']=='IC50' and a['standard_units']=='nM' and a['standard_relation']=='='
            assert a['level']=='C_or_U_pending_review' and a['raw_ref'] in x['requests']
        assert all(p['level']=='U' for p in x['literature'])
    return {'compounds':len(snapshot['compounds']),'verified_identities':sum(bool(x.get('identity')) for x in snapshot['compounds']),'activity_records':len(actids),'abstract_candidates':sum(len(x['literature']) for x in snapshot['compounds']),'unique_candidate_pmids':len({p['pmid'] for x in snapshot['compounds'] for p in x['literature']})}
def graph(snapshot):
    # Retain the original contextual graph, add only explicit sourced relationships.
    base=engine.load(DATA/'graph.json');nodes={n['id']:n for n in base['nodes']};edges=list(base['edges'])
    def n(i,t,l,**kw):nodes.setdefault(i,{'id':i,'type':t,'label':l,**kw})
    def e(s,t,r,ref,**kw):edges.append({'id':'MOL-'+str(len(edges)+1),'source':s,'target':t,'relation':r,'sources':[ref],'scope':'molecular; no causalidad clínica',**kw})
    for x in snapshot['compounds']:
        if not x.get('identity'):continue
        i='CID:'+str(x['cid']);p=x['identity'];n(i,'identidad molecular',x['label'],metadata=p,url='https://pubchem.ncbi.nlm.nih.gov/compound/'+str(x['cid']))
        e(x['claim_id'],i,'candidato de identidad del compuesto nombrado',p['raw_ref'],level='N/A',limitation=x['identity_scope'])
        for m in x.get('chembl_matches',[]):
            j=m['chembl_id'];n(j,'registro ChEMBL',m['name'] or j,url='https://www.ebi.ac.uk/chembl/explore/compound/'+j);e(i,j,'coincidencia exacta InChIKey',m['raw_ref'],level='N/A')
        for a in x['activities']:
            aid='ACT:'+str(a['activity_id']);n(aid,'bioensayo',a['assay_description'] or aid,metadata=a)
            e(a['molecule_chembl_id'],aid,'resultado registrado en bioensayo',a['raw_ref'],level='C/U')
            if a.get('target_chembl_id'):
                t=a['target_chembl_id'];n(t,'diana anotada ChEMBL',a['target_pref_name'] or t,metadata=a.get('target'),url='https://www.ebi.ac.uk/chembl/explore/target/'+t)
                e(aid,t,'diana anotada, no inferir especie o causalidad',a['raw_ref'],level='U')
                for acc in (a.get('target') or {}).get('uniprot_accessions',[]):
                    u='UNIPROT:'+acc;n(u,'componente de diana',acc,url='https://www.uniprot.org/uniprotkb/'+acc+'/entry');e(t,u,'componente anotado',a['target']['raw_ref'],level='N/A')
                    doc=a.get('document')
            if doc:
                did='DOC:'+doc['chembl_id'];n(did,'documento de bioensayo',doc.get('title') or doc['chembl_id'],url='https://www.ebi.ac.uk/chembl/explore/document/'+doc['chembl_id'],metadata=doc);e(aid,did,'documento asociado en ChEMBL',doc['raw_ref'],level='U')
                if doc.get('pmid'):
                    pmid=str(doc['pmid']);j='PMID:'+pmid;n(j,'referencia PubMed',doc.get('title') or j,url='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/');e(did,j,'correspondencia PMID anotada',doc['raw_ref'],level='U')
        for p in x['literature']:
            j='PMID:'+p['pmid'];n(j,'candidato bibliográfico',p['title'] or j,url='https://pubmed.ncbi.nlm.nih.gov/'+p['pmid']+'/',metadata=p);e(i,j,'recuperado por consulta bibliográfica',p['raw_ref'],level='U')
    for ref in sorted({r for x in snapshot['compounds'] for r in x['requests']}):
        rec=json.loads((DATA/'molecular_raw'/(ref+'.json')).read_text(encoding='utf8'));n(ref,'registro fuente API',rec['url'],url=rec['url'],retrieved_at=rec['retrieved_at'])
    assert all(e['source'] in nodes and e['target'] in nodes for e in edges)
    assert all(ref in nodes for e in edges for ref in e['sources'])
    return {'schema_version':'0.3.0','kind':'atlas contextual + molecular; no causal','nodes':list(nodes.values()),'edges':edges}
def build(snapshot):
    counts=validate(snapshot);g=graph(snapshot);counts.update(nodes=len(g['nodes']),edges=len(g['edges']))
    engine.save_json(DATA/'molecular_graph.json',g);engine.graphml(g,DATA/'molecular_graph.graphml');engine.save_json(DATA/'molecular_summary.json',counts)
    fields=['compound','cid','molecule_chembl_id','activity_id','target_chembl_id','target_pref_name','target_organism','assay_organism','assay_chembl_id','assay_description','standard_type','standard_relation','standard_value','standard_units','data_validity_comment','document_chembl_id','pmid','raw_ref','level']
    with (DATA/'molecular_activities.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
        for x in snapshot['compounds']:
            for a in x['activities']:writer.writerow({**a,'compound':x['label'],'cid':x['cid'],'pmid':(a.get('document') or {}).get('pmid')})
    payload=json.dumps({'snapshot':snapshot,'graph':g,'summary':counts},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (ROOT/'molecular.html').write_text((ROOT/'assets'/'molecular.template.html').read_text(encoding='utf8').replace('__DATA__',payload),encoding='utf8')
    return counts
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['fetch','build','validate']);p.add_argument('--limit',type=int,choices=range(1,6),default=2);p.add_argument('--no-pubmed',action='store_true');a=p.parse_args()
    fs=DATA/'molecular_snapshot.json'
    if a.action=='fetch':
        client=Client()
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            rows=list(pool.map(lambda s:fetch_seed(s,client,a.limit,not a.no_pubmed),SEEDS))
        snap={'schema_version':'0.3.0','scope':LIMITATION,'compounds':rows}
        engine.save_json(fs,snap)
    else:snap=engine.load(fs)
    print(json.dumps(build(snap) if a.action!='validate' else validate(snap),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
