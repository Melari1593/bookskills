"""Single-cell & spatial engine, bounded public catalog and reproducible research analysis."""
import argparse,csv,datetime as dt,itertools,json,math,re,statistics as st,random
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import urlencode
from research import require,canonical,sha,retrieve
from precision import bh,save,load
ROOT=Path(__file__).resolve().parents[1];REF=ROOT/'references';VERSION='0.7.0'
SOURCES=('hca','cellxgene','scea','hubmap')
CASE=[('hca','8c4e43fb-f7f3-4446-8367-a3fe9e0b8fd7'),('cellxgene','06986b4c-5b42-4397-a684-4da9711d3707'),('scea','E-MTAB-8221'),('hubmap','4b5dc6d04aa30a6eb0b224a7ab7d03b3')]
def url(s,i):
    require(s in SOURCES,'Fuente desconocida')
    uuid=r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}'
    require(re.fullmatch({'hca':uuid,'cellxgene':uuid,'scea':r'E-MTAB-[0-9]+','hubmap':r'[a-f0-9]{32}'}[s],i),'ID inválido')
    if s=='hca':return 'https://service.azul.data.humancellatlas.org/index/projects/'+i
    if s=='cellxgene':return 'https://api.cellxgene.cziscience.com/curation/v1/collections/'+i
    if s=='scea':return 'https://www.ebi.ac.uk/biostudies/api/v1/studies/'+i
    return 'https://entity.api.hubmapconsortium.org/entities/'+i
def normalize(s,i,z):
    if s=='hca':
        h=z['hits'][0] if 'hits' in z else z;p=next(x for x in h['projects'] if x['projectId']==i)
        return {'accession':i,'title':p['projectTitle'],'estimated_cells':p.get('estimatedCellCount'),'use_restriction':p.get('dataUseRestriction'),'dois':[x['doi'] for x in p.get('publications',[]) if x.get('doi')]}
    if s=='cellxgene':
        require(z.get('collection_id',z.get('id'))==i,'Colección distinta')
        return {'accession':i,'title':z['name'],'datasets':[{'id':x.get('dataset_id',x.get('id')),'title':x.get('title',x.get('name')),'cell_count':x.get('cell_count')} for x in z.get('datasets',[])],'doi':z.get('doi')}
    if s=='scea':
        require(z['accno']==i,'Accesión distinta');a={x['name']:x.get('value') for x in z['section']['attributes']};types=[x['value'] for x in z['section']['attributes'] if x['name']=='Study type'];require(any('single cell' in t.lower().replace('-',' ') for t in types),'No es single-cell')
        return {'accession':i,'title':a['Title'],'study_type':types,'organism':a.get('Organism'),'scope':'ArrayExpress BioStudies archive metadata; check Atlas experiment availability'}
    require(z['uuid']==i and z['entity_type']=='Dataset' and z['data_access_level']=='public' and z['status']=='Published','HuBMAP no público')
    return {'accession':i,'hubmap_id':z['hubmap_id'],'dataset_type':z['dataset_type'],'data_types':z['data_types'],'doi':z.get('registered_doi'),'access':'public'}
def make(s,i,raw,headers,utc=None):
    r={'schema_version':'1.0','engine_version':VERSION,'source':s,'accession':i,'url':url(s,i),'retrieved_at':utc or dt.datetime.now(dt.timezone.utc).isoformat(),'http_headers':headers,'raw_sha256':sha(raw),'raw_bytes':len(raw),'raw_stored':False,'scope':'catalog_metadata_not_expression','payload':normalize(s,i,json.loads(raw))}
    r['record_sha256']=sha(canonical(r));return r
def fetch(s,i):
    raw,h=retrieve(url(s,i));return make(s,i,raw,h)
def verify(r):
    require(r['schema_version']=='1.0' and r['url']==url(r['source'],r['accession']) and r['payload']['accession']==r['accession'],'Identidad inconsistente')
    require(r['record_sha256']==sha(canonical({k:v for k,v in r.items() if k!='record_sha256'})) and re.fullmatch('[a-f0-9]{64}',r['raw_sha256']) and r['raw_bytes']>0 and r['raw_stored'] is False,'Integridad inválida')
    dt.datetime.fromisoformat(r['retrieved_at']);return r
def catalog(folder):
    rs=[verify(load(p)) for p in sorted(Path(folder).glob('*.json'))];require(len({r['source'] for r in rs})==len(rs),'Fuente repetida')
    nodes=[{'id':'singlecell:catalog','label':'Fuentes de referencia (no cohortes fusionadas)','type':'question'}];edges=[]
    for r in rs:
        i=r['source']+':'+r['accession'];nodes.append({'id':i,'label':r['payload'].get('title',r['accession']),'type':'source'})
        edges.append({'source':'singlecell:catalog','target':i,'kind':'catalog_context','level':'U','record_hash':r['record_sha256'],'url':r['url']})
    return {'records':rs,'missing_sources':sorted(set(SOURCES)-{r['source'] for r in rs}),'graph':{'nodes':nodes,'edges':edges},'warning':'Atlas can share studies; not independent, not expression evidence.'}
META=['cell','donor','condition','cell_type','section','x','y']
def read_matrix(path,manifest):
    require(manifest['data_kind'] in ('synthetic','public_deidentified') and manifest['unit']=='raw_integer_counts' and manifest['coordinate_unit'] and manifest['provenance'],'Metadatos incompletos')
    require(sha(Path(path).read_bytes())==manifest['matrix_sha256'],'Hash de matriz no coincide')
    with Path(path).open(newline='') as f:
        r=csv.DictReader(f);fields=r.fieldnames;require(fields and fields[:len(META)]==META and len(set(fields))==len(fields),'Cabeceras inválidas')
        genes=fields[len(META):];require(2<=len(genes)<=200,'Panel debe contener 2–200 genes')
        rows=list(r)
    require(1<=len(rows)<=2000,'Máximo 2000 células por análisis local')
    ids=set();donors={};sections={}
    for x in rows:
        require(None not in x and None not in x.values() and all(x[k] for k in META),'Fila incompleta')
        require(x['cell'] not in ids,'Célula duplicada');ids.add(x['cell'])
        require(x['condition'] in ('control','case'),'Condición inválida')
        require(donors.setdefault(x['donor'],x['condition'])==x['condition'],'Condición contradictoria por donante')
        require(sections.setdefault(x['section'],x['donor'])==x['donor'],'Sección compartida por donantes')
        for k in ['x','y']:
            x[k]=float(x[k]);require(math.isfinite(x[k]),'Coordenada no finita')
        for g in genes:
            require(re.fullmatch(r'\d+',x[g]) is not None,'Se requieren conteos enteros no negativos');x[g]=int(x[g])
            require(x[g]<=10**8,'Conteo extremo')
    return rows,genes
def qc(rows,genes,minimum=10,min_genes=2):
    require(minimum>0 and min_genes>0,'Umbral inválido')
    kept=[r for r in rows if sum(r[g] for g in genes)>=minimum and sum(r[g]>0 for g in genes)>=min_genes]
    require(kept,'Sin células tras QC')
    return kept,{'input':len(rows),'retained':len(kept),'excluded':len(rows)-len(kept),'min_counts':minimum,'min_genes':min_genes,'counts_per_type':dict(Counter(x['cell_type'] for x in kept))}
def composition(rows):
    d=defaultdict(Counter)
    for x in rows:d[(x['donor'],x['condition'])][x['cell_type']]+=1
    return [{'donor':k[0],'condition':k[1],'n_cells':sum(c.values()),'fractions':{t:n/sum(c.values()) for t,n in sorted(c.items())}} for k,c in sorted(d.items())]
def pseudobulk(rows,genes,cell_type,min_cells=3):
    groups=defaultdict(list)
    for x in rows:
        if x['cell_type']==cell_type:groups[(x['donor'],x['condition'])].append(x)
    elig=[(k,v) for k,v in sorted(groups.items()) if len(v)>=min_cells]
    labels=[k[1] for k,v in elig];n=labels.count('case');N=len(elig)
    require(min(n,N-n)>=3 and N<=16,'Se requieren 6–16 donantes totales con >=3 por grupo; máximo 16')
    sums=[[sum(x[g] for x in v) for g in genes] for k,v in elig]
    # log2 CPM of donor-level summed counts, not cell-level inference.
    matrix=[[math.log2(1+1e6*z/sum(row)) for z in row] for row in sums]
    actual={i for i,l in enumerate(labels) if l=='case'};perms=list(itertools.combinations(range(N),n))
    out=[]
    for j,g in enumerate(genes):
        v=[r[j] for r in matrix]
        def diff(a):
            a=set(a);return st.mean(v[i] for i in a)-st.mean(v[i] for i in range(N) if i not in a)
        d=diff(actual);p=sum(abs(diff(a))>=abs(d)-1e-10 for a in perms)/len(perms)
        out.append({'gene':g,'delta_log2_cpm_plus1':d,'p':p,'n_case_donors':n,'n_control_donors':N-n})
    for r,q in zip(out,bh([r['p'] for r in out])):r['q_bh']=q
    return {'cell_type':cell_type,'results':sorted(out,key=lambda x:(x['q_bh'],-abs(x['delta_log2_cpm_plus1']))),'permutations':len(perms),'eligible_donors':N,'excluded_donors':len(groups)-N,'scope':'exploratory_donor_level_unadjusted'}
def spatial(rows,radius,genes=()):
    require(math.isfinite(radius) and radius>0,'Radio inválido')
    types=Counter();sections=defaultdict(list)
    for x in rows:sections[x['section']].append(x)
    sec=[]
    for s,rr in sorted(sections.items()):
        edges=0;counts=Counter();links=[]
        for a,b in itertools.combinations(rr,2):
            if math.hypot(a['x']-b['x'],a['y']-b['y'])<=radius:
                k=' | '.join(sorted([a['cell_type'],b['cell_type']]));counts[k]+=1;types[k]+=1;edges+=1;links.append((a,b))
        moran={}
        for g in genes:
            v={x['cell']:math.log1p(1e4*x[g]/sum(x[j] for j in genes)) for x in rr};mu=st.mean(v.values());den=sum((z-mu)**2 for z in v.values())
            moran[g]=len(rr)*sum((v[a['cell']]-mu)*(v[b['cell']]-mu) for a,b in links)/(edges*den) if edges and den else None
        sec.append({'section':s,'cells':len(rr),'edges':edges,'pair_counts':dict(counts),'moran_i_descriptive':moran})
    return {'radius':radius,'sections':sec,'pair_counts':dict(types),'scope':'within_section_descriptive_proximity_not_interaction'}
def analyze(path,m):
    rows,genes=read_matrix(path,m);rows,q=qc(rows,genes,m.get('min_counts',10),m.get('min_genes',2))
    b=pseudobulk(rows,genes,m['target_cell_type']);s=spatial(rows,float(m['radius']),genes);s['coordinate_unit']=m['coordinate_unit']
    h=m['matrix_sha256'];nodes=[{'id':'celltype:'+b['cell_type'],'label':b['cell_type'],'type':'cell_type'}];edges=[]
    for x in b['results']:
        if x['q_bh']<=.05 and abs(x['delta_log2_cpm_plus1'])>=.5:
            nodes.append({'id':'gene:'+x['gene'],'label':x['gene'],'type':'gene'})
            edges.append({'source':nodes[0]['id'],'target':nodes[-1]['id'],'kind':'exploratory_differential_candidate','level':'U','record_hash':h,'effect':x['delta_log2_cpm_plus1'],'q_bh':x['q_bh'],'data_kind':m['data_kind'],'falsifier':'Independent donor cohort, matched cell type and assay, no reproducible direction'})
    return {'data_kind':m['data_kind'],'matrix_sha256':h,'manifest_sha256':sha(canonical(m)),'qc':q,'composition':composition(rows),'pseudobulk':b,'spatial':s,'graph':{'nodes':nodes,'edges':edges},'clinical_validation':False}
def demo():
    d=REF/'singlecell-examples';return analyze(d/'cells.csv',load(d/'manifest.json'))
def scanpy_analysis(path,m,out):
    import numpy as np,pandas as pd,anndata as ad,scanpy as sc
    from sklearn.cluster import KMeans
    rows,genes=read_matrix(path,m);rows,q=qc(rows,genes,m.get('min_counts',10),m.get('min_genes',2))
    require(len(rows)>=6 and len(genes)>=3,'Matriz insuficiente para PCA')
    a=ad.AnnData(np.array([[r[g] for g in genes] for r in rows],dtype='float32'),obs=pd.DataFrame([{k:r[k] for k in META[1:-2]} for r in rows],index=[r['cell'] for r in rows]),var=pd.DataFrame(index=genes))
    a.layers['counts']=a.X.copy();a.obsm['spatial']=np.array([[r['x'],r['y']] for r in rows])
    sc.pp.calculate_qc_metrics(a,percent_top=None,inplace=True);sc.pp.normalize_total(a,target_sum=1e4);sc.pp.log1p(a)
    sc.pp.pca(a,n_comps=min(5,len(genes)-1,len(rows)-1),random_state=42)
    a.obs['exploratory_cluster']=pd.Categorical(KMeans(n_clusters=2,random_state=42,n_init=10).fit_predict(a.obsm['X_pca']).astype(str))
    a.uns['academy_provenance']={'data_kind':m['data_kind'],'matrix_sha256':m['matrix_sha256'],'coordinate_unit':m['coordinate_unit'],'annotation_scope':'input labels unchanged; clusters are not biological identities'}
    out=Path(out);out.mkdir(parents=True,exist_ok=False);a.write_h5ad(out/'cells.h5ad')
    reread=ad.read_h5ad(out/'cells.h5ad');require(reread.shape==a.shape and 'counts' in reread.layers and 'spatial' in reread.obsm,'H5AD roundtrip failed')
    report={'scanpy_version':__import__('importlib.metadata').metadata.version('scanpy'),'anndata_version':__import__('importlib.metadata').metadata.version('anndata'),'shape':list(a.shape),'qc':q,'clusters':dict(Counter(a.obs['exploratory_cluster'])),'h5ad_sha256':sha((out/'cells.h5ad').read_bytes()),'data_kind':m['data_kind'],'matrix_sha256':m['matrix_sha256']}
    save(out/'report.json',report);return report
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('fetch');q.add_argument('--source',choices=SOURCES,required=True);q.add_argument('--id',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('verify');q.add_argument('--records',default=str(REF/'singlecell-data'));q.add_argument('--out')
    q=sub.add_parser('demo');q.add_argument('--out')
    for cmd in ('analyze','scanpy'):
        q=sub.add_parser(cmd);q.add_argument('--matrix',required=True);q.add_argument('--manifest',required=True);q.add_argument('--out',required=True)
    a=p.parse_args()
    if a.cmd=='fetch':r=fetch(a.source,a.id)
    elif a.cmd=='verify':r=catalog(a.records)
    elif a.cmd=='demo':r=demo()
    elif a.cmd=='analyze':r=analyze(a.matrix,load(a.manifest))
    else:print(json.dumps(scanpy_analysis(a.matrix,load(a.manifest),a.out),indent=2));return
    if a.out:save(a.out,r)
    else:print(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
