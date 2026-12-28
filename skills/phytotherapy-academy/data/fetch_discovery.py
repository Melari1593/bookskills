"""Public metadata fetches only, no sequence download, no spectral claims."""
import json,urllib.request,urllib.parse,datetime,hashlib,concurrent.futures
from pathlib import Path
DATA=Path(__file__).resolve().parent;RAW=DATA/'discovery_raw'
base=json.loads((DATA/'molecular_snapshot.json').read_text())
def get(url,name):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'PhytotherapyAcademy/0.7'}),timeout=22) as r:
            b=r.read();j=json.loads(b);RAW.mkdir(exist_ok=True);(RAW/name).write_bytes(b)
            return dict(status='retrieved',url=url,file=name,sha256=hashlib.sha256(b).hexdigest(),retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat()),j
    except Exception as e:return dict(status='unavailable',url=url,error=str(e),retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat()),None
def chem(job):
    name,kind,ident,expected=job
    url='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'+kind+'/'+urllib.parse.quote(str(ident),safe='')+'/property/MolecularFormula,MonoisotopicMass,InChIKey/JSON'
    r,j=get(url,'pubchem-'+str(ident)+'.json')
    rows=(j or {}).get('PropertyTable',{}).get('Properties',[])
    result=dict(label=name,request=r,status='not_resolved')
    if len(rows)==1:
        x=rows[0];result.update(cid=x['CID'],formula=x['MolecularFormula'],mass=float(x['MonoisotopicMass']),inchikey=x['InChIKey'])
        result['status']='exact_previous_identity' if expected==x['InChIKey'] else 'named_comparator' if expected is None else 'identity_mismatch'
    return result
def project(acc):
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='bioproject',term=acc+'[Project Accession]',retmode='json',retmax=5))
    r,j=get(url,acc+'-search.json');ids=(j or {}).get('esearchresult',{}).get('idlist',[])
    out=dict(accession=acc,search=r,status='not_resolved')
    if len(ids)==1:
        u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?'+urllib.parse.urlencode(dict(db='bioproject',id=ids[0],retmode='json'))
        q,k=get(u,acc+'-summary.json');out['summary']=q
        x=(k or {}).get('result',{}).get(ids[0],{})
        out.update(uid=ids[0],record=x)
        # exact accession present in summary; if absent, keep as unverified.
        out['status']='exact_metadata' if x.get('project_acc')==acc and x.get('taxid')==94328 else 'unverified_summary'
    return out
if __name__=='__main__':
    jobs=[(c['label'],'cid',c['cid'],c['expected_inchikey']) for c in base['compounds']]+[('Isovitexina','name','isovitexin',None),('Luteolina','name','luteolin',None),('Isoorientina','name','isoorientin',None)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: compounds=list(ex.map(chem,jobs))
    # NCBI sequential for rate limit; no large payload.
    projects=[project(a) for a in ['PRJNA751274','PRJNA751270','PRJNA647255']]
    data=dict(schema_version='0.7.0',scope='Metadatos químicos y BioProject; no identidad experimental de señales ni reanálisis ómico',compounds=compounds,projects=projects)
    (DATA/'discovery_snapshot.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    for c in compounds:print(c['label'],c.get('cid'),c.get('mass'),c['status'],flush=True)
    for p in projects:print(p['accession'],p['status'],str(p.get('record',{}))[:600],flush=True)
