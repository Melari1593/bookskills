"""Biomedical Discovery Engine: read-only metadata and reproducible research triage."""
import argparse, datetime as dt, json, math, re, sys, time
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener
from research import retrieve, SameHost, canonical, sha, require, MAX_BYTES

ROOT=Path(__file__).resolve().parents[1]
VERSION='0.5.0'
SOURCES={'opentargets':'https://api.platform.opentargets.org','chembl':'https://www.ebi.ac.uk','ensembl':'https://rest.ensembl.org','gtex':'https://gtexportal.org','hpa':'https://www.proteinatlas.org'}
GENE=r'ENSG\d{11}';PROTEIN=r'[A-Z0-9]{6,10}';DISEASE=r'(?:MONDO|EFO|HP|ORPHA)_\d{3,12}'
OT_QUERY='query($g:String!,$d:String!){target(ensemblId:$g){id approvedSymbol proteinIds{id source} associatedDiseases(Bs:[$d],enableIndirect:false,page:{index:0,size:10}){count rows{score disease{id name}}}} disease(efoId:$d){id name}}'
def url(source,kind,i):
    require(source in SOURCES and isinstance(i,str),'Fuente o identificador inválido')
    b=SOURCES[source]
    if source=='opentargets':
        require(kind=='association' and re.fullmatch(GENE,i),'Open Targets requiere ENSG')
        return b+'/api/v4/graphql'
    if source=='ensembl':
        require(kind=='gene' and re.fullmatch(GENE,i),'Ensembl requiere ENSG')
        return b+'/lookup/id/'+i+'?content-type=application/json'
    if source=='hpa':
        require(kind=='gene' and re.fullmatch(GENE,i),'HPA requiere ENSG')
        return b+'/'+i+'.json'
    if source=='gtex':
        if kind=='reference':
            require(re.fullmatch(GENE,i),'GTEx referencia requiere ENSG')
            return b+'/api/v2/reference/gene?'+urlencode(dict(geneId=i,gencodeVersion='v26',genomeBuild='GRCh38/hg38'))
        require(kind=='expression' and re.fullmatch(GENE+r'\.\d+',i),'GTEx expresión requiere GENCODE v26 versionado')
        return b+'/api/v2/expression/medianGeneExpression?'+urlencode(dict(gencodeId=i,datasetId='gtex_v8',itemsPerPage=100))
    if kind=='targets':
        require(re.fullmatch(PROTEIN,i),'ChEMBL requiere accesión UniProt')
        return b+'/chembl/api/data/target.json?'+urlencode(dict(target_components__accession=i,limit=50))
    require(kind=='mechanisms' and re.fullmatch(r'CHEMBL\d+',i),'ChEMBL requiere ID de diana')
    return b+'/chembl/api/data/mechanism.json?'+urlencode(dict(target_chembl_id=i,limit=100))
def query(source,kind,i,disease=None):
    u=url(source,kind,i);variables=None
    if source=='opentargets':
        require(isinstance(disease,str) and re.fullmatch(DISEASE,disease),'ID de enfermedad inválido')
        variables={'g':i,'d':disease}
        body=canonical({'query':OT_QUERY,'variables':variables})
        # GraphQL POST is a fixed read-only query, not a mutation.
        time.sleep(.4)
        with build_opener(SameHost()).open(Request(u,data=body,headers={'Content-Type':'application/json','Accept':'application/json','User-Agent':'BiotechnologyAcademy/0.5'}),timeout=25) as r:
            raw=r.read(MAX_BYTES+1);headers={k:r.headers[k] for k in ('Content-Type','ETag','Last-Modified') if k in r.headers}
        require(len(raw)<=MAX_BYTES,'Respuesta demasiado grande')
    else:raw,headers=retrieve(u)
    z=json.loads(raw)
    p=normalize(source,kind,i,z,disease)
    r={'schema':'discovery-record-1','engine_version':VERSION,'source':source,'kind':kind,'identifier':i,'url':u,'method':'POST' if variables else 'GET','parameters':variables,'request_sha256':sha(body) if variables else None,'retrieved_at':dt.datetime.now(dt.timezone.utc).isoformat(),'headers':headers,'raw_sha256':sha(raw),'raw_bytes':len(raw),'raw_stored':False,'payload':p}
    r['record_sha256']=sha(canonical(r));return verify(r)
def normalize(s,k,i,z,disease=None):
    if s=='opentargets':
        require(not z.get('errors'),'Error GraphQL')
        t=z['data']['target'];d=z['data']['disease'];require(t['id']==i and d['id']==disease,'Identidad Open Targets inválida')
        a=t['associatedDiseases'];hits=a['rows'];require(all(x['disease']['id']==disease and 0<=float(x['score'])<=1 for x in hits) and len(hits)<=1,'Filtro enfermedad incoherente')
        return dict(gene_id=i,symbol=t['approvedSymbol'],disease=d,swissprot=sorted({x['id'] for x in t['proteinIds'] if x['source']=='uniprot_swissprot'}),direct_association_score=hits[0]['score'] if hits else None,filtered_count=a['count'],indirect=False,scope='catalog_association_not_causality')
    if s=='ensembl':
        require(z['id']==i and z['species']=='homo_sapiens' and z['object_type']=='Gene','Ensembl identidad/taxón incorrectos')
        return {k:z.get(k) for k in ('id','display_name','version','species','assembly_name','seq_region_name','start','end','strand','biotype','canonical_transcript')}
    if s=='hpa':
        require(z['Ensembl']==i,'HPA identidad incorrecta')
        fields=('Gene','Ensembl','Uniprot','Evidence','HPA evidence','RNA tissue specificity','RNA tissue specific nTPM','Protein tissue specificity','Protein tissue specific Intensity','Reliability (IH)','Subcellular location','RNA cancer specificity','RNA cancer specific pTPM')
        return {k:z.get(k) for k in fields}|{'scope':'atlas_annotation_not_diagnostic_validity'}
    if s=='gtex':
        rows=z['data'];paging=z['paging_info'];require(paging['numberOfPages']<=1 and len(rows)==paging['totalNumberOfItems'],'GTEx incompleto')
        if k=='reference':
            matches=[x for x in rows if x['gencodeId'].split('.')[0]==i and x['gencodeVersion']=='v26' and x['genomeBuild']=='GRCh38/hg38']
            require(len(matches)==1,'Mapeo GENCODE v26 ambiguo o ausente')
            a=matches[0];return {k:a.get(k) for k in ('gencodeId','gencodeVersion','genomeBuild','geneSymbol','entrezGeneId','geneType')}
        require(bool(rows) and all(x['gencodeId']==i and x['datasetId']=='gtex_v8' and x['unit']=='TPM' and math.isfinite(float(x['median'])) and float(x['median'])>=0 for x in rows),'GTEx valores o IDs incompatibles')
        vals={x['tissueSiteDetailId']:float(x['median']) for x in rows};require(len(vals)==len(rows),'Tejido duplicado')
        return dict(gencodeId=i,dataset='gtex_v8',unit='TPM',tissue_medians=vals,scope='normal_reference_bulk_median_not_tumor')
    page=z['page_meta'];rows=z['targets' if k=='targets' else 'mechanisms'];complete=page['next'] is None and len(rows)==page['total_count']
    if k=='targets':
        keep=[]
        for a in rows:
            acc=[x.get('accession') for x in a['target_components']]
            if a['organism']=='Homo sapiens' and a['target_type']=='SINGLE PROTEIN' and acc==[i]:
                keep.append(dict(id=a['target_chembl_id'],name=a['pref_name'],accession=i,organism=a['organism'],target_type=a['target_type']))
        return dict(accession=i,targets=keep,total_count=page['total_count'],complete=complete,scope='human_single_protein_only')
    require(all(a['target_chembl_id']==i for a in rows),'Diana ChEMBL incoherente')
    # Exclude sequence, contact details and chemistry. Mechanism annotations are not prescriptions.
    keep=[{x:a.get(x) for x in ('mec_id','molecule_chembl_id','target_chembl_id','action_type','max_phase','direct_interaction','disease_efficacy','molecular_mechanism')}|{'variant':(a.get('variant_sequence') or {}).get('mutation')} for a in rows]
    return dict(target_id=i,mechanisms=keep,total_count=page['total_count'],complete=complete,scope='catalog_mechanisms_not_indication_or_safety')
def verify(r):
    require(r['schema']=='discovery-record-1' and r['raw_stored'] is False,'Esquema inválido')
    require(r['record_sha256']==sha(canonical({k:v for k,v in r.items() if k!='record_sha256'})),'Hash alterado')
    require(r['url']==url(r['source'],r['kind'],r['identifier']),'URL incoherente')
    require(re.fullmatch('[a-f0-9]{64}',r['raw_sha256']) and 0<r['raw_bytes']<=MAX_BYTES,'Hash/longitud inválidos')
    dt.datetime.fromisoformat(r['retrieved_at'])
    if r['source']=='opentargets':
        par=r['parameters'];require(r['method']=='POST' and par['g']==r['identifier'] and re.fullmatch(DISEASE,par['d']) and r['request_sha256']==sha(canonical({'query':OT_QUERY,'variables':par})),'Consulta incoherente')
    else:require(r['method']=='GET' and r['parameters'] is None and r['request_sha256'] is None,'Método incoherente')
    return r
def save(path,x):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def records(paths):
    return [verify(r) for p in paths for r in (lambda x:x if isinstance(x,list) else [x])(load(p))]
def case(genes,disease,out):
    require(len(genes)==len(set(genes)) and 1<=len(genes)<=10 and all(re.fullmatch(GENE,g) for g in genes) and re.fullmatch(DISEASE,disease),'1–10 genes únicos y enfermedad válida')
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    seen=set()
    def fetch(s,k,i):
        key=(s,k,i)
        if key in seen:return
        r=query(s,k,i,disease if s=='opentargets' else None);save(out/f'{s}-{k}-{i}.json',r);seen.add(key);return r
    for g in genes:
        e=fetch('ensembl','gene',g);o=fetch('opentargets','association',g);h=fetch('hpa','gene',g);v=fetch('gtex','reference',g);fetch('gtex','expression',v['payload']['gencodeId'])
        common=set(o['payload']['swissprot'])&set(h['payload'].get('Uniprot') or [])
        for u in sorted(common):
            c=fetch('chembl','targets',u)
            if c:
                for t in c['payload']['targets']:fetch('chembl','mechanisms',t['id'])
    return sorted(str(p) for p in out.glob('*.json'))
def prioritize(rs,manifest):
    """Explicit evidence axes; missing data never converted to biological negatives."""
    genes=manifest['genes'];d=manifest['disease_id'];tissue=manifest['tissue_id']
    require(1<=len(genes)<=100 and len(genes)==len(set(genes)) and all(re.fullmatch(GENE,g) for g in genes) and re.fullmatch(DISEASE,d) and isinstance(tissue,str) and bool(tissue),'Manifiesto inválido')
    require(manifest.get('purpose')=='research_only' and manifest.get('dataset')=='gtex_v8','Solo priorización de investigación con GTEx v8')
    idx={};nodes={};edges=[];out=[]
    for r in rs:
        verify(r);key=(r['source'],r['kind'],r['identifier']);require(key not in idx,'Registros duplicados; seleccionar snapshot explícito');idx[key]=r
    def get(s,k,i):return idx.get((s,k,i))
    def node(i,label,kind,r):nodes[i]={'id':i,'label':label,'type':kind,'source':r['source'],'record_hash':r['record_sha256']}
    def edge(a,b,rel,r,**kw):edges.append(dict(source=a,target=b,relation=rel,level='U',record_hash=r['record_sha256'],source_url=r['url'],**kw))
    for g in genes:
        e=get('ensembl','gene',g);o=get('opentargets','association',g);h=get('hpa','gene',g);v=get('gtex','reference',g);m=get('gtex','expression',v['payload']['gencodeId']) if v else None
        hashes={};gaps=[];symbol=e['payload']['display_name'] if e else g
        if e:node(g,symbol,'gene',e);hashes['identity']=e['record_sha256']
        for label,r in [('opentargets',o),('hpa',h),('gtex_reference',v),('gtex_expression',m)]:
            if r:hashes[label]=r['record_sha256']
        identity=bool(e and o and h and v and e['payload']['display_name']==o['payload']['symbol']==h['payload']['Gene']==v['payload']['geneSymbol'] and v['payload']['gencodeId'].split('.')[0]==g)
        if not identity:gaps.append('Identidad incompleta o discordante; no puntuar')
        if o:require(o['payload']['disease']['id']==d,'Enfermedad no coincide con manifiesto')
        association=o['payload']['direct_association_score'] if identity else None
        if association is None:gaps.append('Asociación directa no recuperada: no equivale a cero')
        vals=m['payload']['tissue_medians'] if identity and m else {};fraction=None;median=vals.get(tissue)
        if median is not None and max(vals.values(),default=0)>0:fraction=median/max(vals.values())
        else:gaps.append('Contexto GTEx tisular faltante o no cuantificable')
        protein_ids=sorted(set(o['payload']['swissprot'])&set(h['payload'].get('Uniprot') or [])) if identity else []
        if len(protein_ids)!=1:gaps.append('Mapeo UniProt revisado no unívoco')
        catalogs=[];direct=[];complete=False
        if len(protein_ids)==1:
            u=protein_ids[0];c=get('chembl','targets',u)
            if c:
                hashes['chembl_targets']=c['record_sha256'];complete=c['payload']['complete']
                for target in c['payload']['targets']:
                    k=target['id'];cr=get('chembl','mechanisms',k);catalogs.append(k)
                    if not cr:complete=False;continue
                    complete=complete and cr['payload']['complete'];hashes['chembl:'+k]=cr['record_sha256']
                    direct.extend(x for x in cr['payload']['mechanisms'] if x['direct_interaction']==1)
                    node(k,target['name'],'target',c);node(g,symbol,'gene',e);edge(g,k,'catalog_target_mapping',c,identity_hashes=[e['record_sha256'],o['record_sha256'],h['record_sha256'],c['record_sha256']])
                    for x in cr['payload']['mechanisms']:
                        if not x.get('molecule_chembl_id'):continue
                        j=x['molecule_chembl_id'];node(j,j,'compound',cr);edge(j,k,'catalog_mechanism',cr,action=x.get('action_type'),variant=x.get('variant'))
        mech=1.0 if direct else 0.0 if complete else None
        if mech is None:gaps.append('Cobertura farmacológica incompleta; no inferir ausencia de mecanismo')
        if identity and association is not None:
            node(d,o['payload']['disease']['name'],'disease',o);edge(g,d,'direct_catalog_association',o,association_score=association)
        if identity and median is not None:
            j='gtex:'+g+':'+tissue;node(j,tissue+' (GTEx TPM)','expression',m);edge(g,j,'normal_tissue_expression',m,median_tpm=median)
        if identity:
            j='hpa:'+g;node(j,'HPA '+symbol,'annotation',h);edge(g,j,'atlas_annotation',h)
        # Scores are fixed heuristic research triage, never probabilities.
        bio=None if association is None or fraction is None else .6*association+.4*fraction
        drug=None if association is None or mech is None else .7*association+.3*mech
        hypotheses=[]
        if identity and median is not None:
            hypotheses.append(dict(kind='biomarker',statement=f'Evaluar si {symbol} discrimina el fenotipo definido más allá de expresión normal y composición tisular.',test='Comparar cohortes públicas independientes con control de composición, covariables y validación externa; evaluar rendimiento incremental.',falsifier='Sin diferencia reproducible o sin valor incremental frente al comparador.',status='unvalidated',record_hashes=hashes.copy()))
        if identity and direct:
            hypotheses.append(dict(kind='target',statement=f'Evaluar asociación de {symbol} y dependencia molecular en subgrupos definidos; no extrapolar mecanismos catalogados a la enfermedad.',test='Revisar evidencia primaria y datos públicos de dependencia y respuesta estratificados por variante; incorporar resultados negativos y seguridad.',falsifier='Ausencia de asociación reproducible o evidencia incompatible con dependencia selectiva.',status='unvalidated',record_hashes=hashes.copy()))
        out.append(dict(gene_id=g,symbol=symbol,identity_confirmed=identity,disease_id=d,tissue=tissue,association=association,normal_tissue_median_tpm=median,tissue_fraction_of_max=fraction,hpa_tissue_specificity=h['payload'].get('RNA tissue specificity') if h else None,hpa_protein_evidence=h['payload'].get('HPA evidence') if h else None,uniprot=protein_ids,chembl_targets=catalogs,direct_mechanism_count=len(direct),mechanism_catalog_complete=complete,biomarker_triage=bio,target_triage=drug,record_hashes=hashes,gaps=gaps,hypotheses=hypotheses,clinical_validation='not_assessed'))
    ranks={}
    for label in ('biomarker_triage','target_triage'):
        ranks[label]=[x['gene_id'] for x in sorted((r for r in out if r[label] is not None),key=lambda r:(-r[label],r['gene_id']))]
    sensitivity={}
    for purpose,field in [('biomarker','tissue_fraction_of_max'),('target','direct_mechanism_count')]:
        sensitivity[purpose]=[]
        for weight in (.5,.7,.9):
            candidates=[x for x in out if x[purpose+'_triage'] is not None]
            rows=[dict(gene_id=x['gene_id'],score=weight*x['association']+(1-weight)*(x[field] if purpose=='biomarker' else float(x[field]>0))) for x in candidates]
            sensitivity[purpose].append(dict(association_weight=weight,other_weight=1-weight,ranking=sorted(rows,key=lambda x:(-x['score'],x['gene_id']))))
    return dict(schema='discovery-report-1',sensitivity=sensitivity,manifest=manifest,manifest_sha256=sha(canonical(manifest)),weights={'biomarker':{'association':.6,'tissue_fraction':.4},'target':{'association':.7,'direct_catalog_mechanism_present':.3}},candidates=out,ranks=ranks,graph={'schema_version':'discovery-0.5','nodes':list(nodes.values()),'edges':edges,'limitations':'Catalog annotations only; U indicates evidence not independently graded.'},limitations=['Heurística no calibrada; rankings del conjunto solicitado, no diagnóstico ni recomendación terapéutica.','GTEx es tejido normal; fracción de máximo no es especificidad tumoral. HPA y GTEx pueden compartir evidencia; no sumar como independientes.','Open Targets agrega fuentes; no convertir score en probabilidad. ChEMBL no demuestra indicación, seguridad o eficacia para esta enfermedad.','Falta dato ≠ evidencia negativa. Revisar literatura primaria y validar externamente.'])
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    f=sub.add_parser('fetch');f.add_argument('--source',choices=SOURCES,required=True);f.add_argument('--kind',required=True);f.add_argument('--id',required=True);f.add_argument('--disease')
    c=sub.add_parser('case');c.add_argument('--genes',nargs='+',required=True);c.add_argument('--disease',required=True)
    for name in ('verify','prioritize','graph'):
        a=sub.add_parser(name);a.add_argument('--records',nargs='+',required=True)
        if name in ('prioritize','graph'):a.add_argument('--manifest',required=True)
    for a in sub.choices.values():a.add_argument('--out',required=True)
    a=p.parse_args()
    if a.cmd=='case':print(json.dumps(case(a.genes,a.disease,a.out),indent=2));return
    if a.cmd=='fetch':r=query(a.source,a.kind,a.id,a.disease)
    else:
        rs=records(a.records);r={'verified':len(rs)} if a.cmd=='verify' else prioritize(rs,load(a.manifest))
        if a.cmd=='graph':r=r['graph']
    save(a.out,r);print(a.out)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,RuntimeError) as e:print('Error:',e,file=sys.stderr);sys.exit(1)
