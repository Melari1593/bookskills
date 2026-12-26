"""AI Research Lab: auditable public searches, screening, and local statistical analysis."""
import argparse, csv, datetime as dt, itertools, json, math, random, re, statistics, sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit
import academy
from research import retrieve, canonical, sha, require

VERSION='0.4.0'
ROOT=Path(__file__).resolve().parents[1]
DOCS={
    'pubmed':'https://www.ncbi.nlm.nih.gov/books/NBK25500/',
    'europepmc':'https://europepmc.org/RestfulWebService',
    'reactome':'https://reactome.org/dev/content-service',
    'string':'https://string-db.org/help/api/'}
def query_url(source,query,limit=20,offset=0,cursor='*',species=9606,score=400):
    require(source in DOCS and isinstance(query,str) and 0<len(query)<=1500 and not any(ord(c)<32 for c in query),'Fuente/consulta inválida')
    require(type(limit)==int and 1<=limit<=100 and type(offset)==int and 0<=offset<10000,'Límite o desplazamiento inválido')
    if source=='pubmed':
        return 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urlencode(dict(db='pubmed',term=query,retmode='json',retmax=limit,retstart=offset,tool='biotechnology_academy'))
    if source=='europepmc':
        require(isinstance(cursor,str) and 0<len(cursor)<=1000,'Cursor inválido')
        return 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode(dict(query=query,format='json',resultType='lite',pageSize=limit,cursorMark=cursor))
    if source=='reactome':
        if re.fullmatch(r'UniProt:[A-Z0-9]{6,10}',query):
            return 'https://reactome.org/ContentService/data/mapping/UniProt/'+query.split(':')[1]+'/pathways'
        require(re.fullmatch(r'R-[A-Z]{3}-\d{1,12}(?:\.\d+)?',query),'Usar identificador estable Reactome')
        return 'https://reactome.org/ContentService/data/query/'+query
    ids=query.split(',')
    require(2<=len(ids)<=50 and len(set(ids))==len(ids) and all(re.fullmatch(r'[A-Za-z0-9_.-]{1,40}',i) for i in ids),'STRING: 2–50 identificadores distintos')
    require(type(species)==int and species>0 and type(score)==int and 0<=score<=1000,'Taxón/score inválido')
    return 'https://string-db.org/api/json/network?'+urlencode(dict(identifiers='\r'.join(ids),species=species,required_score=score,add_nodes=0,network_type='functional',caller_identity='biotechnology_academy'))

def record(source,url,raw,headers,payload):
    r={'schema':'ai-lab-record-1','engine_version':VERSION,'source':source,'url':url,'retrieved_at':dt.datetime.now(dt.timezone.utc).isoformat(),'headers':headers,'raw_sha256':sha(raw),'raw_bytes':len(raw),'raw_stored':False,'payload':payload}
    r['record_sha256']=sha(canonical(r));return r
def verify(r):
    require(r.get('schema')=='ai-lab-record-1' and r.get('source') in DOCS and r.get('raw_stored') is False,'Registro incompatible')
    require(r.get('record_sha256')==sha(canonical({k:v for k,v in r.items() if k!='record_sha256'})),'Hash no coincide')
    require(bool(re.fullmatch('[0-9a-f]{64}',r['raw_sha256'])) and r['raw_bytes']>0,'Huella bruta inválida')
    u=urlsplit(r['url']);hosts={'pubmed':'eutils.ncbi.nlm.nih.gov','europepmc':'www.ebi.ac.uk','reactome':'reactome.org','string':'string-db.org'}
    require(u.scheme=='https' and u.hostname==hosts[r['source']] and not u.username and not u.password and u.port in (None,443),'URL de fuente no autorizada')
    dt.datetime.fromisoformat(r['retrieved_at']);return r
def fetch_json(url):
    raw,h=retrieve(url);return json.loads(raw),raw,h
def fetch(source,query,limit=20,offset=0,cursor='*',species=9606,score=400):
    u=query_url(source,query,limit,offset,cursor,species,score);z,raw,h=fetch_json(u)
    if source=='pubmed':
        r=z['esearchresult'];ids=r['idlist'];require(all(re.fullmatch(r'\d+',i) for i in ids),'PMID inválido')
        p={'query':query,'total':int(r['count']),'offset':offset,'limit':limit,'ids':ids,'records':[],'query_translation':r.get('querytranslation')}
        out=[record(source,u,raw,h,p)]
        if ids:
            su='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?'+urlencode(dict(db='pubmed',id=','.join(ids),retmode='json',tool='biotechnology_academy'))
            s,sraw,sh=fetch_json(su);rows=[]
            for i in ids:
                a=s['result'][i];require(a['uid']==i,'PMID incoherente')
                doi=next((x['value'] for x in a.get('articleids',[]) if x.get('idtype')=='doi'),None)
                rows.append(dict(pmid=i,doi=doi,title=a.get('title'),year=str(a.get('pubdate',''))[:4],journal=a.get('source'),publication_types=a.get('pubtype',[])))
            out.append(record(source,su,sraw,sh,{'query':query,'search_hash':out[0]['record_sha256'],'records':rows}))
        return out
    if source=='europepmc':
        rows=[]
        for a in z.get('resultList',{}).get('result',[]):
            rows.append(dict(pmid=a.get('pmid') or (a.get('id') if a.get('source')=='MED' else None),doi=a.get('doi'),title=a.get('title'),year=a.get('pubYear'),journal=a.get('journalTitle'),source_id=str(a.get('source',''))+':'+str(a.get('id','')),publication_types=a.get('pubType')))
        p=dict(query=query,total=int(z['hitCount']),cursor=cursor,next_cursor=z.get('nextCursorMark'),limit=limit,records=rows,api_version=z.get('version'))
    elif source=='reactome':
        fields=('stId','stIdVersion','displayName','schemaClass','speciesName','isInDisease','isInferred')
        if query.startswith('UniProt:'):
            require(isinstance(z,list) and all(re.fullmatch(r'R-[A-Z]{3}-\d+',a['stId']) for a in z),'Mapeo Reactome inválido')
            p=dict(accession=query.split(':')[1],pathways=[{k:a.get(k) for k in fields} for a in z],scope='catalog_pathway_memberships_not_complete_gene_set')
        else:
            require(z.get('stId')==query.split('.')[0],'Reactome ID incoherente')
            p={k:z.get(k) for k in fields};p['scope']='catalog_annotation_not_gene_set'
    else:
        require(isinstance(z,list),'Respuesta STRING no es lista')
        rows=[]
        for a in z:
            require(int(a['ncbiTaxonId'])==species and 0<=float(a['score'])<=1,'Taxón/score de respuesta inválidos')
            rows.append({k:a.get(k) for k in ('stringId_A','stringId_B','preferredName_A','preferredName_B','ncbiTaxonId','score','nscore','fscore','pscore','ascore','escore','dscore','tscore')})
        p=dict(query=query,species=species,minimum_score=score,network_type='functional',additional_nodes=0,edges=rows)
    return [record(source,u,raw,h,p)]

def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def save(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def load_records(paths):return [verify(r) for p in paths for r in (lambda x:x if isinstance(x,list) else [x])(read_json(p))]
def dedup(records):
    """Merge connected exact PMID/DOI aliases; reject contradictory PMID/DOI."""
    rows=[]
    for r in records:
        verify(r)
        for x in r['payload'].get('records',[]):
            rows.append({**x,'record_hash':r['record_sha256'],'source':r['source']})
    groups=[]
    def keys(row):
        doi=str(row.get('doi') or '').strip().lower().removeprefix('https://doi.org/').removeprefix('doi:')
        pmid=str(row.get('pmid') or '').strip()
        return ({'pmid:'+pmid} if pmid else set()) | ({'doi:'+doi} if doi else set()) | ({'source:'+row['source_id']} if row.get('source_id') else set())
    for row in rows:
        k=keys(row); hits=[g for g in groups if k and k&g['keys']]
        members=[row]
        for g in hits:k|=g['keys'];members+=g['members'];groups.remove(g)
        groups.append({'keys':k,'members':members})
    result=[]
    for g in groups:
        pmids=sorted(k for k in g['keys'] if k.startswith('pmid:'));dois=sorted(k for k in g['keys'] if k.startswith('doi:'))
        conflict=len(pmids)>1 or len(dois)>1
        ident=(pmids+dois+sorted(g['keys']) or ['unidentified:'+sha(canonical(g['members']))[:16]])[0]
        if conflict:ident='conflict:'+sha(canonical(sorted(g['keys'])))[:16]
        result.append(dict(id=ident,aliases=sorted(g['keys']),identity_conflict=conflict,records=g['members']))
    return dict(retrieved=len(rows),deduplicated=len(rows)-len(result),unique=len(result),records=sorted(result,key=lambda x:x['id']),limitations='Exact identifier deduplication only; conflicts and near duplicates require manual review.')

def review(records,protocol,decisions):
    """PRISMA-style audit, not automated inclusion or evidence grading."""
    for k in ('question','inclusion','exclusion','search_strategy','protocol_date'):
        require(bool(protocol.get(k)),f'Protocolo requiere {k}')
    require(isinstance(protocol['search_strategy'],dict) and protocol['search_strategy'],'Estrategia debe mapear fuente a consulta')
    for r in records:
        if r['source'] in ('pubmed','europepmc'):
            require(protocol['search_strategy'].get(r['source'])==r['payload'].get('query'),'Consulta no coincide con protocolo')
    d=dedup(records);known={r['id']:r for r in d['records']};seen=set();counts={k:0 for k in ('pending','title_excluded','fulltext_pending','fulltext_unavailable','fulltext_excluded','included')}
    accepted=[]
    for x in decisions:
        i=x['id'];stage=x['status'];require(i in known and i not in seen and stage in counts,'Decisión duplicada/desconocida')
        require(bool(x.get('reviewer')) and bool(x.get('reason')),'Revisor y razón obligatorios')
        if stage=='included':require(not known[i]['identity_conflict'] and bool(x.get('fulltext_reference')),'Revisión de texto completo e identidad necesarias')
        seen.add(i);counts[stage]+=1;accepted.append(x)
    counts['pending']+=len(known)-len(seen)
    searches=[{k:r['payload'].get(k) for k in ('query','total','offset','cursor','next_cursor','limit')}|{'source':r['source'],'hash':r['record_sha256']} for r in records if 'total' in r['payload']]
    return dict(protocol=protocol,counts=counts,searches=searches,retrieved=d['retrieved'],deduplicated=d['deduplicated'],unique=d['unique'],decisions=accepted,candidates=d['records'],complete=False,limitations='No certifica exhaustividad, revisión sistemática terminada, calidad ni metaanálisis; decisiones humanas, ampliar páginas y auditar estrategias.')

def bh(p):
    n=len(p);order=sorted(range(n),key=lambda i:p[i]);out=[0.]*n;prev=1.
    for k in range(n-1,-1,-1):
        i=order[k];prev=min(prev,p[i]*n/(k+1));out[i]=prev
    return out
def read_matrix(path):
    with Path(path).open(newline='',encoding='utf-8') as f:
        r=csv.reader(f);header=next(r);require(header[0]=='feature_id' and len(header)>=7 and all(header) and len(set(header))==len(header),'CSV: feature_id y >=6 muestras únicas')
        genes={}
        for row in r:
            require(len(row)==len(header) and row[0] and row[0] not in genes,'Fila/ID inválido')
            vals=[float(x) for x in row[1:]];require(all(math.isfinite(x) for x in vals),'Faltantes/no finitos: resolver antes de analizar');genes[row[0]]=vals
    require(bool(genes),'Matriz vacía');return header[1:],genes
def differential(matrix,manifest):
    require(manifest.get('scale')=='log2_normalized' and manifest.get('design')=='independent_two_group' and manifest.get('exchangeability_confirmed') is True and manifest.get('data_provenance') in ('synthetic','public_deidentified') and bool(manifest.get('source_reference')),'Se exige log2 normalizado, diseño independiente intercambiable y procedencia')
    samples,genes=read_matrix(matrix);a=manifest['control'];b=manifest['case'];require(len(a)>=3 and len(b)>=3 and len(set(a+b))==len(a+b) and set(a+b)==set(samples),'Grupos disjuntos de >=3 y asignación completa')
    ia=tuple(samples.index(s) for s in a);n=len(samples);k=len(a);total=math.comb(n,k);seed=manifest.get('seed',42);require(type(seed)==int,'Semilla inválida')
    if total<=10000:sets=list(itertools.combinations(range(n),k));exact=True
    else:
        rng=random.Random(seed);sets=[tuple(rng.sample(range(n),k)) for _ in range(1999)];exact=False
    require(len(genes)*len(sets)*n<=100_000_000,'Análisis excede límite educativo; usar herramienta especializada')
    result=[]
    def delta(x,idx):
        sa=sum(x[i] for i in idx);return (sum(x)-sa)/(n-k)-sa/k
    for gene,x in genes.items():
        d=delta(x,ia);extreme=sum(abs(delta(x,idx))>=abs(d)-1e-12 for idx in sets)
        p=extreme/len(sets) if exact else (extreme+1)/(len(sets)+1)
        result.append(dict(feature_id=gene,log2_fold_change=d,p_value=p,n_control=k,n_case=n-k))
    for r,q in zip(result,bh([r['p_value'] for r in result])):r['fdr_bh']=q
    return dict(method='two-sided difference of mean log2 values permutation',exact=exact,permutations=len(sets),seed=seed,manifest=manifest,matrix_sha256=sha(Path(matrix).read_bytes()),results=sorted(result,key=lambda r:(r['fdr_bh'],r['feature_id'])),limitations='Exploratorio; no RNA-seq crudo, pareamiento, covariables, lote ni modelo limma/DESeq2. Permutabilidad requerida; discreción y potencia limitada.')

def enrichment(hits,universe,sets):
    require(isinstance(universe,list) and len(universe)==len(set(universe)) and bool(universe),'Universo no vacío sin duplicados')
    require(isinstance(hits,list) and len(hits)==len(set(hits)) and bool(hits) and set(hits)<=set(universe),'Hits únicos dentro del universo')
    require(bool(sets.get('source_reference')) and bool(sets.get('release')) and bool(sets.get('namespace')) and bool(sets.get('gene_sets')) and sets.get('species_taxon') and sets.get('data_provenance') in ('synthetic','public_annotation'),'Procedencia, namespace, taxón, release y conjuntos obligatorios')
    U=set(universe);H=set(hits);N=len(U);n=len(H);rows=[]
    for label,genes in sorted(sets['gene_sets'].items()):
        G=set(genes)&U;K=len(G)
        if not K:continue
        o=len(G&H)
        p=sum(math.comb(K,i)*math.comb(N-K,n-i)/math.comb(N,n) for i in range(max(o,0,n-(N-K)),min(K,n)+1))
        rows.append(dict(term=label,overlap=o,term_size=K,hits=sorted(G&H),p_value=min(1.,p),fold_enrichment=(o/n)/(K/N)))
    require(bool(rows),'Sin términos en universo')
    for r,q in zip(rows,bh([r['p_value'] for r in rows])):r['fdr_bh']=q
    return dict(method='hypergeometric overrepresentation upper tail + BH (all measurable terms)',universe_size=N,hits_size=n,source_reference=sets['source_reference'],release=sets['release'],namespace=sets['namespace'],species_taxon=sets['species_taxon'],data_provenance=sets['data_provenance'],input_sha256=sha(canonical([hits,universe,sets])),results=sorted(rows,key=lambda x:(x['fdr_bh'],x['term'])),limitations='Sobrerrepresentación, no activación de vías ni causalidad; universo de genes realmente medidos, mismo namespace y taxón; no GSEA.')

def reactome_sets(records,universe,release):
    """Generate measured-universe annotations from complete UniProt mapping snapshots."""
    require(isinstance(universe,list) and bool(universe) and len(set(universe))==len(universe) and all(re.fullmatch(r'[A-Z0-9]{6,10}',x) for x in universe),'Universo UniProt único requerido')
    require(isinstance(release,str) and bool(release.strip()),'Indicar release Reactome verificado')
    mappings={};sets={}
    for r in records:
        verify(r)
        p=r['payload']
        if r['source']!='reactome' or 'accession' not in p:continue
        i=p['accession'];require(i not in mappings,'Mapeo Reactome duplicado')
        mappings[i]=r['record_sha256']
        if i not in universe:continue
        for a in p['pathways']:
            if a['stId'].startswith('R-HSA-') and a.get('speciesName')=='Homo sapiens':
                sets.setdefault(a['stId'],[]).append(i)
    require(set(universe)<=set(mappings),'Faltan consultas para un miembro del universo, incluso sin anotación')
    require(bool(sets),'No hay anotaciones humanas')
    return dict(source_reference='https://reactome.org/ContentService/data/mapping/UniProt/{accession}/pathways',release=release,release_status='user_attested',namespace='UniProtKB accession',species_taxon=9606,data_provenance='public_annotation',gene_sets={k:sorted(v) for k,v in sorted(sets.items())},mapping_hashes={k:mappings[k] for k in universe})

def graph(records):
    nodes={};edges=[]
    for r in records:
        verify(r);p=r['payload'];h=r['record_sha256']
        if r['source']=='reactome':
            pathways=p.get('pathways',[p])
            for a in pathways:
                i='reactome:'+a['stId'];nodes[i]=dict(id=i,label=a.get('displayName') or i,type='pathway',source='reactome',record_hash=h)
                if 'accession' in p:
                    j='uniprot:'+p['accession'];nodes[j]=dict(id=j,label=p['accession'],type='protein',source='reactome',record_hash=h)
                    edges.append(dict(source=j,target=i,relation='catalog_pathway_membership',level='U',source_url=r['url'],record_hash=h,scope='Catalog membership; not pathway activation or causal evidence'))
        if r['source']=='string':
            for e in p['edges']:
                for side in ('A','B'):
                    i='string:'+e['stringId_'+side]
                    nodes[i]=dict(id=i,label=e['preferredName_'+side],type='protein',source='string',record_hash=h)
                edges.append(dict(source='string:'+e['stringId_A'],target='string:'+e['stringId_B'],relation='functional_association',score=e['score'],level='U',source_url=r['url'],record_hash=h,scope='STRING combined association score; not physical binding or causal proof'))
        if r['source'] in ('pubmed','europepmc'):
            for a in p.get('records',[]):
                i='pmid:'+str(a['pmid']) if a.get('pmid') else 'article:'+str(a.get('doi') or a.get('source_id') or sha(canonical(a)))
                nodes[i]=dict(id=i,label=a.get('title') or i,type='publication',source=r['source'],record_hash=h)
    return dict(schema_version='research-0.4',nodes=list(nodes.values()),edges=edges,limitations='No inferred links across independent sources; isolated pathway/article nodes are intentional. Evidence level U pending primary review.')

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    f=s.add_parser('fetch');f.add_argument('--source',choices=DOCS,required=True);f.add_argument('--query',required=True);f.add_argument('--limit',type=int,default=20);f.add_argument('--offset',type=int,default=0);f.add_argument('--cursor',default='*');f.add_argument('--species',type=int,default=9606);f.add_argument('--score',type=int,default=400)
    for name in ('review','graph','verify','reactome-sets'):
        q=s.add_parser(name);q.add_argument('--records',nargs='+',required=True)
        if name=='review':q.add_argument('--protocol',required=True);q.add_argument('--decisions',required=True)
        if name=='reactome-sets':q.add_argument('--universe',required=True);q.add_argument('--release',required=True)
    d=s.add_parser('differential');d.add_argument('--matrix',required=True);d.add_argument('--manifest',required=True)
    e=s.add_parser('enrich');e.add_argument('--hits',required=True);e.add_argument('--universe',required=True);e.add_argument('--sets',required=True)
    for q in s.choices.values():q.add_argument('--out',required=True)
    a=p.parse_args()
    if a.cmd=='fetch':r=fetch(a.source,a.query,a.limit,a.offset,a.cursor,a.species,a.score)
    elif a.cmd=='differential':r=differential(a.matrix,read_json(a.manifest))
    elif a.cmd=='enrich':r=enrichment(read_json(a.hits),read_json(a.universe),read_json(a.sets))
    else:
        rs=load_records(a.records)
        r=review(rs,read_json(a.protocol),read_json(a.decisions)) if a.cmd=='review' else graph(rs) if a.cmd=='graph' else reactome_sets(rs,read_json(a.universe),a.release) if a.cmd=='reactome-sets' else {'verified':len(rs)}
    save(a.out,r);print(a.out)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,TypeError,RuntimeError) as e: print('Error:',e,file=sys.stderr);sys.exit(1)
