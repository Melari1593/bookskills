"""Epigenomics & Precision Medicine Engine: public metadata and research-only models."""
import argparse, csv, datetime as dt, json, math, random, re, statistics as st
from pathlib import Path
from urllib.parse import urlencode
from research import require, canonical, sha, retrieve

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'references'
VERSION='0.6.0'
SOURCES=('encode','roadmap','tcga','gdc','cbioportal')
CASE=[('encode','ENCSR309UVT'),('roadmap','15429471'),('tcga','TCGA-THCA'),('gdc','TCGA-THCA'),('cbioportal','thca_tcga_pan_can_atlas_2018')]
def url(source,i):
    patterns={'encode':r'ENCSR[0-9]{3}[A-Z]{3}','roadmap':r'15429471','tcga':r'TCGA-[A-Z0-9]{2,5}','gdc':r'TCGA-[A-Z0-9]{2,5}','cbioportal':r'[a-z0-9_]{1,100}'}
    require(source in patterns and re.fullmatch(patterns[source],i),'Identificador inválido')
    if source=='encode':return f'https://www.encodeproject.org/experiments/{i}/?format=json'
    if source=='roadmap':return f'https://zenodo.org/api/records/{i}'
    if source=='tcga':return f'https://api.gdc.cancer.gov/projects/{i}'
    if source=='cbioportal':return f'https://www.cbioportal.org/api/studies/{i}'
    f={'op':'and','content':[{'op':'=','content':{'field':'cases.project.project_id','value':i}},{'op':'=','content':{'field':'access','value':'open'}}]}
    return 'https://api.gdc.cancer.gov/files?'+urlencode({'filters':json.dumps(f,separators=(',',':')),'size':0,'facets':'data_type'})
def normalize(s,i,z):
    if s=='encode':
        require(z['accession']==i and z['status']=='released','Experimento no público o ID distinto')
        return {'accession':i,'assay':z['assay_title'],'target':z.get('target',{}).get('label'),'biosample':z['biosample_ontology']['term_name'],'audit_counts':{k:len(v) for k,v in z.get('audit',{}).items()},'scope':'experiment_metadata_not_peaks'}
    if s=='roadmap':
        m=z['metadata'];require(str(z['id'])==i and 'Roadmap Epigenomics' in m['title'],'Registro Roadmap distinto')
        return {'accession':i,'title':m['title'],'doi':m['doi'],'version':m.get('version'),'files':[{'name':x['key'],'bytes':x['size'],'checksum':x.get('checksum')} for x in z['files']],'scope':'archival_manifest_not_downloaded_tracks'}
    if s=='tcga':
        p=z['data'];require(p['project_id']==i and p['released'],'Proyecto incorrecto')
        return {**{k:p[k] for k in ('name','primary_site','disease_type','state')},'accession':i,'cohort_family':i,'scope':'project_metadata'}
    if s=='gdc':
        p=z['data'];require(not p['hits'],'Se esperaban solo agregados')
        return {'accession':i,'cohort_family':i,'open_file_total':p['pagination']['total'],'file_counts':{b['key']:b['doc_count'] for b in p['aggregations']['data_type']['buckets']},'scope':'file_counts_not_patients'}
    require(z['studyId']==i and z['publicStudy'] and z.get('readPermission',True),'Estudio no público o ID distinto')
    return {'accession':i,'name':z['name'],'citation':z.get('citation'),'reference_genome':z.get('referenceGenome'),'counts':{k:v for k,v in z.items() if k.endswith('SampleCount')},'scope':'study_metadata_not_independent_validation','cohort_family':'TCGA' if 'tcga' in i.lower() else 'unverified'}
def fetch(s,i):
    u=url(s,i);raw,h=retrieve(u)
    r={'schema_version':'1.0','engine_version':VERSION,'source':s,'accession':i,'url':u,'retrieved_at':dt.datetime.now(dt.timezone.utc).isoformat(),'http_headers':h,'raw_sha256':sha(raw),'raw_bytes':len(raw),'raw_stored':False,'payload':normalize(s,i,json.loads(raw))}
    r['record_sha256']=sha(canonical(r));return r
def verify(r):
    require(r['schema_version']=='1.0' and r['url']==url(r['source'],r['accession']) and r['payload']['accession']==r['accession'],'Identidad incorrecta')
    require(r['record_sha256']==sha(canonical({k:v for k,v in r.items() if k!='record_sha256'})),'Hash incorrecto')
    require(re.fullmatch('[a-f0-9]{64}',r['raw_sha256']) and r['raw_bytes']>0 and not r['raw_stored'],'Provenance incorrecta')
    dt.datetime.fromisoformat(r['retrieved_at']);return r
def load(path):return json.loads(Path(path).read_text())
def save(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(obj,f,indent=2,ensure_ascii=False,allow_nan=False)
def records(folder):return [verify(load(p)) for p in sorted(Path(folder).glob('*.json'))]
def catalog(rs):
    require(set(r['source'] for r in rs)==set(SOURCES) and len(rs)==5,'Caso requiere cinco registros')
    nodes=[{'id':'case:thyroid','label':'Caso tiroideo (contexto temático)','type':'question'}];edges=[]
    for r in rs:
        rid=r['source']+':'+r['accession'];nodes.append({'id':rid,'label':rid,'type':'source'})
        edges.append({'source':'case:thyroid','target':rid,'kind':'catalog_context','level':'U','record_hash':r['record_sha256'],'url':r['url']})
    return {'records':rs,'independence_warning':'TCGA/GDC/cBioPortal TCGA comparten origen; ENCODE y Roadmap pueden solaparse. No constituyen validación externa.','graph':{'nodes':nodes,'edges':edges}}
def read_csv(path):
    with Path(path).open(newline='') as f:
        r=csv.DictReader(f);require(r.fieldnames and len(set(r.fieldnames))==len(r.fieldnames),'Cabecera inválida')
        rows=list(r);require(rows and all(None not in x and None not in x.values() for x in rows),'CSV vacío o irregular');return rows
def number(x):
    v=float(x);require(math.isfinite(v),'Valor no finito');return v
def beta(x):
    v=number(x);require(0<=v<=1,'Beta fuera de [0,1]');return v
def bh(ps):
    n=len(ps);q=[0.]*n;last=1.
    for k,i in reversed(list(enumerate(sorted(range(n),key=ps.__getitem__),1))):
        last=min(last,ps[i]*n/k);q[i]=last
    return q
def methylation(rows,features,permutations=999,seed=42):
    require(len(set(features))==len(features) and features and 99<=permutations<=9999,'Parámetros inválidos')
    ids=[x['sample'] for x in rows];require(all(ids) and len(ids)==len(set(ids)),'Muestras repetidas')
    labels=[x['label'] for x in rows];require(set(labels)=={'0','1'} and min(labels.count('0'),labels.count('1'))>=3,'Dos grupos de >=3')
    rng=random.Random(seed);inds=list(range(len(rows)));n=labels.count('1')
    groups=[set(rng.sample(inds,n)) for _ in range(permutations)]
    real={i for i,l in enumerate(labels) if l=='1'}
    out=[]
    for f in features:
        v=[beta(x[f]) for x in rows]
        def diff(g):return st.mean(v[i] for i in g)-st.mean(v[i] for i in inds if i not in g)
        d=diff(real);p=(1+sum(abs(diff(g))>=abs(d)-1e-12 for g in groups))/(permutations+1)
        out.append({'feature':f,'delta_beta':d,'p':p,'n0':len(rows)-n,'n1':n})
    for r,q in zip(out,bh([r['p'] for r in out])):r['q_bh']=q
    return {'scope':'exploratory_unadjusted_independent_groups','permutations':permutations,'results':out}
def overlap(a,b,assembly_a,assembly_b):
    require(assembly_a==assembly_b and assembly_a in {'GRCh37','GRCh38'},'Ensamblajes no comparables')
    for x in a+b:require(isinstance(x['start'],int) and isinstance(x['end'],int) and 0<=x['start']<x['end'] and re.fullmatch(r'chr(?:[1-9]|1[0-9]|2[0-2]|X|Y|M)',x['chrom']),'BED inválido')
    return [{'left':x['id'],'right':y['id'],'overlap_bp':min(x['end'],y['end'])-max(x['start'],y['start'])} for x in a for y in b if x['chrom']==y['chrom'] and max(x['start'],y['start'])<min(x['end'],y['end'])]
def integrate(left,right,manifest):
    require(manifest['same_cohort_confirmed'] is True and manifest['same_biospecimen_confirmed'] is True and manifest['cohort'] and manifest['units_left']=='beta' and manifest['units_right'] in ('log2_normalized_expression','log2_normalized_protein'),'Mapeo/unidades no confirmados')
    def index(rows):
        out={}
        for r in rows:
            k=r['sample'];require(k and k not in out,'Muestra repetida');out[k]=r
        return out
    a,b=index(left),index(right);ids=sorted(set(a)&set(b));out=[]
    require(len(ids)>=3,'Menos de tres pares')
    for pair in manifest['feature_pairs']:
        x,y=pair;complete=[(beta(a[k][x]),number(b[k][y])) for k in ids if a[k][x]!='' and b[k][y]!='']
        v,w=zip(*complete) if complete else ([],[])
        r=st.correlation(v,w) if len(v)>=3 and len(set(v))>1 and len(set(w))>1 else None
        out.append({'left':x,'right':y,'n':len(v),'pearson_r':r,'missing_pairs':len(ids)-len(v)})
    return {'matched':len(ids),'left_only':len(set(a)-set(b)),'right_only':len(set(b)-set(a)),'results':out,'scope':'descriptive_not_causal'}
def sigmoid(x):return 1/(1+math.exp(-max(-40,min(40,x))))
def metrics(y,p):
    pos=[v for v,l in zip(p,y) if l==1];neg=[v for v,l in zip(p,y) if l==0]
    require(pos and neg,'Se necesitan ambas clases')
    tp=sum(v>=.5 for v in pos);tn=sum(v<.5 for v in neg)
    return {'n':len(y),'positives':len(pos),'auc':sum((a>b)+.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg)),'brier':st.mean((v-l)**2 for v,l in zip(p,y)),'sensitivity':tp/len(pos),'specificity':tn/len(neg),'confusion':{'tp':tp,'tn':tn,'fp':len(neg)-tn,'fn':len(pos)-tp}}
def model(train,external,m):
    require(m['data_kind'] in ('synthetic','public_deidentified') and m['independence_confirmed'] is True and m['train_family']!=m['external_family'] and m['train_family'] and m['external_family'],'Cohortes independientes no confirmadas')
    require(not ('tcga' in m['train_family'].lower() and 'tcga' in m['external_family'].lower()),'TCGA solapado')
    require(m['endpoint'] and m['feature_units'] and m['provenance_train'] and m['provenance_external'],'Protocolo incompleto')
    f=list(m['feature_units']);require(f and len(f)<=30 and not {'sample','subject','label','cohort'}&set(f),'Características inválidas')
    def matrix(rows):
        ids=[r['subject'] for r in rows];require(all(ids) and len(ids)==len(set(ids)),'Sujetos duplicados')
        require(len(rows)>=10 and set(r['label'] for r in rows)=={'0','1'},'Cohorte insuficiente')
        return set(ids),[[number(r[k]) for k in f] for r in rows],[int(r['label']) for r in rows]
    a,x,y=matrix(train);b,z,t=matrix(external);require(not a&b,'Sujetos compartidos')
    mu=[st.mean(c) for c in zip(*x)];sd=[st.pstdev(c) for c in zip(*x)];require(all(s>0 for s in sd),'Variable constante en train')
    def scale(rows):return [[1]+[(v-u)/s for v,u,s in zip(row,mu,sd)] for row in rows]
    x=scale(x);z=scale(z);w=[0.]*(len(f)+1)
    for _ in range(1000):
        err=[sigmoid(sum(a*b for a,b in zip(w,r)))-l for r,l in zip(x,y)]
        w=[v-.1*(st.mean(e*r[j] for e,r in zip(err,x))+(.01*v if j else 0)) for j,v in enumerate(w)]
    pred=lambda rows:[sigmoid(sum(a*b for a,b in zip(w,r))) for r in rows]
    return {'data_kind':m['data_kind'],'endpoint':m['endpoint'],'features':f,'train_family':m['train_family'],'external_family':m['external_family'],'frozen_model':{'mean':mu,'scale':sd,'coefficients':w,'threshold':.5,'l2':.01},'train_apparent':metrics(y,pred(x)),'external':metrics(t,pred(z)),'clinical_validation':False,'limitations':['Independencia declarada requiere auditoría documental; IDs no bastan.','No ajuste externo, no calibración clínica, sin intervalos ni utilidad clínica.']}
def demo():
    d=REF/'precision-examples';m=load(d/'manifest.json')
    for n,h in m['file_hashes'].items():require(sha((d/n).read_bytes())==h,'Archivo modificado')
    tr=read_csv(d/'train.csv');ex=read_csv(d/'external.csv')
    return {'input_sha256':m['file_hashes'],'methylation':methylation(tr,['cg_demo1','cg_demo2']),'integration':integrate(tr,read_csv(d/'rna.csv'),m['integration']),'protein_integration':integrate(tr,read_csv(d/'protein.csv'),m['protein_integration']),'overlap':overlap(m['regions'],m['peaks'],'GRCh38','GRCh38'),'model':model(tr,ex,m['model'])}
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('fetch');q.add_argument('--source',choices=SOURCES,required=True);q.add_argument('--id',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('case');q.add_argument('--out',required=True)
    q=sub.add_parser('verify');q.add_argument('--records',default=str(REF/'precision-data'));q.add_argument('--out')
    q=sub.add_parser('demo');q.add_argument('--out')
    q=sub.add_parser('overlap');q.add_argument('--manifest',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('model');q.add_argument('--train',required=True);q.add_argument('--external',required=True);q.add_argument('--manifest',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('methylation');q.add_argument('--matrix',required=True);q.add_argument('--features',nargs='+',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('integrate');q.add_argument('--left',required=True);q.add_argument('--right',required=True);q.add_argument('--manifest',required=True);q.add_argument('--out',required=True)
    a=p.parse_args()
    if a.cmd=='case':
        for s,i in CASE:save(Path(a.out)/(s+'.json'),fetch(s,i))
        return
    if a.cmd=='fetch':r=fetch(a.source,a.id)
    elif a.cmd=='verify':r=catalog(records(a.records))
    elif a.cmd=='demo':r=demo()
    elif a.cmd=='model':
        r=model(read_csv(a.train),read_csv(a.external),load(a.manifest));r['input_sha256']={k:sha(Path(getattr(a,k)).read_bytes()) for k in ('train','external','manifest')}
    elif a.cmd=='overlap':
        m=load(a.manifest);r=overlap(m['regions'],m['peaks'],m['assembly_left'],m['assembly_right'])
    elif a.cmd=='methylation':
        r=methylation(read_csv(a.matrix),a.features);r['input_sha256']={'matrix':sha(Path(a.matrix).read_bytes())}
    else:
        r=integrate(read_csv(a.left),read_csv(a.right),load(a.manifest));r['input_sha256']={k:sha(Path(getattr(a,k)).read_bytes()) for k in ('left','right','manifest')}
    if a.out:save(a.out,r)
    else:print(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':main()
