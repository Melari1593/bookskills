"""Fetch exact UniProtKB records and Reactome lower-level mapping. No patient data."""
import json,urllib.request,urllib.error,hashlib,datetime,concurrent.futures,re
from pathlib import Path
DATA=Path(__file__).resolve().parent
RAW=DATA/'network_raw'
BASE=json.loads((DATA/'molecular_snapshot.json').read_text())
IDS=sorted({u for c in BASE['compounds'] for a in c['activities'] for u in a['target']['uniprot_accessions']})
def get(url,filename):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'PhytotherapyAcademy-educational/0.6'}),timeout=20) as r:
            content=r.read();j=json.loads(content)
            RAW.mkdir(exist_ok=True);(RAW/filename).write_bytes(content)
            return {'status':'retrieved','url':url,'file':filename,'sha256':hashlib.sha256(content).hexdigest(),'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'release':r.headers.get('X-UniProt-Release')},j
    except (urllib.error.URLError,TimeoutError,ValueError,OSError) as e:
        return {'status':'unavailable','url':url,'error':str(e),'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat()},None
def fetch(acc):
    req,j=get('https://rest.uniprot.org/uniprotkb/'+acc+'.json',acc+'-uniprot.json')
    out={'accession':acc,'uniprot_request':req,'status':'unavailable','pathways':[]}
    if not j:return out
    if j.get('primaryAccession')!=acc or j.get('organism',{}).get('taxonId')!=9606:
        out['status']='identity_mismatch';return out
    genes=[g['geneName']['value'] for g in j.get('genes',[]) if g.get('geneName')]
    desc=j.get('proteinDescription',{})
    name=desc.get('recommendedName',{}).get('fullName',{}).get('value') or desc.get('submissionNames',[{}])[0].get('fullName',{}).get('value') or acc
    out.update(status='human_exact',gene_names=genes,name=name,entry_type=j.get('entryType'),organism=j['organism']['scientificName'])
    for x in j.get('uniProtKBCrossReferences',[]):
        if x['database']=='Reactome' and re.fullmatch(r'R-HSA-\d+',x['id']):
            title=next((p['value'] for p in x.get('properties',[]) if p['key']=='PathwayName'),x['id'])
            out['pathways'].append({'id':x['id'],'name':title,'source':'UniProtKB Reactome cross-reference'})
    rreq,rj=get('https://reactome.org/ContentService/data/mapping/UniProt/'+acc+'/pathways',acc+'-reactome.json')
    out['reactome_request']=rreq
    if isinstance(rj,list):
        out['reactome_mapped']=[{'id':x['stId'],'name':x.get('displayName') or x['stId']} for x in rj if isinstance(x,dict) and re.fullmatch(r'R-HSA-\d+',str(x.get('stId','')))]
    else:out['reactome_mapped']=[]
    return out
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: records=list(ex.map(fetch,IDS))
    (DATA/'network_snapshot.json').write_text(json.dumps({'schema_version':'0.6.0','scope':'Pathway cross references, not causal effects of phytochemicals','proteins':records},ensure_ascii=False,indent=2)+'\n')
    for r in records:print(r['accession'],r['status'],len(r['pathways']),r.get('reactome_request',{}).get('status'),len(r.get('reactome_mapped',[])),flush=True)
