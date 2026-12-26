"""Read-only public-data adapters, immutable provenance and descriptive multiomics."""
import argparse, csv, datetime as dt, hashlib, json, math, re, statistics, sys, time
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
import academy

VERSION='0.3.0'
MAX_BYTES=3_000_000
SOURCES={
 'ncbi':('https://www.ncbi.nlm.nih.gov/books/NBK25500/','https://www.ncbi.nlm.nih.gov/gene/'),
 'uniprot':('https://www.uniprot.org/api-documentation/','https://www.uniprot.org/uniprotkb/'),
 'geo':('https://www.ncbi.nlm.nih.gov/geo/info/download.html','https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc='),
 'pride':('https://www.ebi.ac.uk/pride/ws/archive/v2/docs/api-guide.html','https://www.ebi.ac.uk/pride/archive/projects/'),
 'alphafold':('https://alphafold.ebi.ac.uk/api-docs','https://alphafold.ebi.ac.uk/entry/')}
CASE=[('ncbi','7173'),('uniprot','P07202'),('geo','GSE33630'),('geo','GSM831769'),('geo','GSM831818'),('pride','PXD044900'),('alphafold','P07202')]
def require(cond,msg):
    if not cond: raise ValueError(msg)
def canonical(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def sha(b): return hashlib.sha256(b).hexdigest()
def url_for(source,identifier):
    i=identifier.upper()
    patterns={'ncbi':r'[1-9]\d{0,11}','uniprot':r'[A-Z0-9]{6,10}','alphafold':r'[A-Z0-9]{6,10}','geo':r'GS[EM]\d{1,12}','pride':r'PXD\d{6,12}'}
    require(source in patterns and bool(re.fullmatch(patterns[source],i)),'Fuente o identificador no admitido')
    if source=='ncbi':u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?'+urlencode({'db':'gene','id':i,'retmode':'json','tool':'biotechnology_academy'})
    elif source=='uniprot':u=f'https://rest.uniprot.org/uniprotkb/{i}.json'
    elif source=='geo':u='https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?'+urlencode({'acc':i,'targ':'self','form':'text','view':'quick' if i.startswith('GSM') else 'brief'})
    elif source=='pride':u=f'https://www.ebi.ac.uk/pride/ws/archive/v2/projects/{i}'
    else:u=f'https://alphafold.ebi.ac.uk/api/prediction/{i}'
    return i,u

class SameHost(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        old,new=urlsplit(req.full_url),urlsplit(newurl)
        if new.scheme!='https' or new.hostname!=old.hostname or new.username or new.password:
            raise ValueError('Redirección no autorizada')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def retrieve(url):
    opener=build_opener(SameHost())
    for attempt in range(2):
        try:
            time.sleep(.4)
            with opener.open(Request(url,headers={'User-Agent':'BiotechnologyAcademy/0.3 educational read-only','Accept':'application/json, text/plain'}),timeout=20) as response:
                raw=response.read(MAX_BYTES+1)
                require(len(raw)<=MAX_BYTES,'Respuesta supera el límite de metadatos')
                metadata={k:response.headers.get(k) for k in ('ETag','Last-Modified','Content-Type','X-UniProt-Release','X-UniProt-Release-Date') if response.headers.get(k)}
                return raw,metadata
        except HTTPError as exc:
            if attempt==0 and exc.code in (429,500,502,503,504):
                try: delay=float(exc.headers.get('Retry-After','2'))
                except (ValueError,TypeError):delay=2
                if delay>10: raise
                time.sleep(max(1,delay));continue
            raise
        except (URLError,TimeoutError):
            if attempt==0:time.sleep(2);continue
            raise
    raise RuntimeError('Sin respuesta')

def soft(raw,i):
    text=raw.decode('utf-8-sig'); rows=text.splitlines(); attrs={};values={};in_table=False
    kind='SERIES' if i.startswith('GSE') else 'SAMPLE'; prefix='Series' if kind=='SERIES' else 'Sample'
    require(f'^{kind} = {i}' in rows,'SOFT no coincide con accesión')
    for line in rows:
        if line.startswith('!sample_table_begin'):in_table=True;continue
        if line.startswith('!sample_table_end'):in_table=False;continue
        if in_table:
            fields=line.split('\t')
            if fields[0]=='ID_REF':continue
            if len(fields)==2:
                try:
                    v=float(fields[1]);require(math.isfinite(v),'Valor no finito')
                except ValueError: continue
                require(fields[0] not in values,'Sonda duplicada')
                values[fields[0]]=v
        elif line.startswith('!') and ' = ' in line:
            k,v=line[1:].split(' = ',1);attrs.setdefault(k,[]).append(v)
    def field(k):return attrs.get(prefix+'_'+k,[])
    require(field('geo_accession')==[i],'Accesión GEO incoherente')
    if kind=='SERIES':
        return {'accession':i,'record_type':'series','title':field('title')[0],'platforms':field('platform_id'),'sample_count':len(field('sample_id')),'pubmed_ids':field('pubmed_id'),'last_update':field('last_update_date'),'study_type':field('type')}
    require(bool(values),'GEO no devolvió tabla numérica en vista quick')
    return {'accession':i,'record_type':'sample','title':field('title')[0],'organism':field('organism_ch1'),'platforms':field('platform_id'),'series':field('series_id'),'source':field('source_name_ch1'),'characteristics':field('characteristics_ch1'),'processing':field('data_processing'),'values':values,'table_scope':'quick_first_20_rows_not_full_matrix'}

def normalize(source,i,raw):
    if source=='geo':return soft(raw,i)
    z=json.loads(raw)
    if source=='ncbi':
        v=z['result'][i];require(v['uid']==i,'UID incorrecto')
        org=v['organism']
        return {'gene_id':i,'symbol':v['name'],'name':v['description'],'taxon_id':int(org['taxid']),'organism':org['scientificname'],'chromosome':v.get('chromosome'),'map_location':v.get('maplocation'),'status':v.get('status')}
    if source=='uniprot':
        require(z['primaryAccession']==i,'Accesión primaria distinta')
        return {'accession':i,'entry':z['uniProtkbId'],'taxon_id':z['organism']['taxonId'],'organism':z['organism']['scientificName'],'gene_symbols':[g['geneName']['value'] for g in z.get('genes',[]) if 'geneName' in g],'gene_ids':[r['id'] for r in z.get('uniProtKBCrossReferences',[]) if r['database']=='GeneID'],'length_aa':z['sequence']['length'],'entry_type':z['entryType'],'protein_existence':z.get('proteinExistence'),'entry_version':z['entryAudit']['entryVersion'],'sequence_version':z['entryAudit']['sequenceVersion'],'annotation_date':z['entryAudit']['lastAnnotationUpdateDate']}
    if source=='pride':
        require(z['accession']==i,'Accesión PRIDE distinta')
        return {'accession':i,'title':z['title'],'organisms':[{'id':o.get('accession'),'name':o.get('name')} for o in z.get('organisms',[])],'publication_date':z.get('publicationDate'),'submission_type':z.get('submissionType'),'license':z.get('license'),'doi':z.get('doi') or None,'diseases':[x.get('name') for x in z.get('diseases',[]) if isinstance(x,dict)],'quantity_scope':'project_metadata_not_protein_abundances'}
    require(isinstance(z,list) and bool(z),'Predicciones vacías')
    models=[]
    for m in z:
        acc=m['uniprotAccession'];require(acc==i or acc.startswith(i+'-'),'Predicción no corresponde al identificador')
        models.append({k:m.get(k) for k in ('entryId','uniprotAccession','uniprotStart','uniprotEnd','latestVersion','globalMetricValue','globalMetricType','toolUsed','modelCreatedDate','pdbUrl')})
    return {'accession':i,'models':models,'scope':'predicted_structure_not_experimental_function'}

def make_record(source,i,raw,headers,retrieved_at=None):
    i,u=url_for(source,i);data=normalize(source,i,raw)
    record={'schema_version':'1.0','engine_version':VERSION,'source':source,'accession':i,'url':u,'record_url':SOURCES[source][1]+i,'retrieved_at':retrieved_at or dt.datetime.now(dt.timezone.utc).isoformat(),'http_headers':headers,'raw_sha256':sha(raw),'raw_bytes':len(raw),'raw_stored':False,'scope':'selected_public_fields','payload':data}
    record['record_sha256']=sha(canonical(record))
    return record

def verify(record):
    require(isinstance(record,dict) and record.get('schema_version')=='1.0','Esquema incompatible')
    unsigned={k:v for k,v in record.items() if k!='record_sha256'}
    require(record.get('record_sha256')==sha(canonical(unsigned)),'Hash de registro no coincide')
    i,u=url_for(record['source'],record['accession'])
    require(record['url']==u and record['record_url']==SOURCES[record['source']][1]+i,'URL no coincide con conector')
    require(bool(re.fullmatch('[a-f0-9]{64}',record['raw_sha256'])) and record['raw_bytes']>0,'Hash bruto o longitud inválidos')
    require(record['payload'].get('accession',record['payload'].get('gene_id'))==i,'Payload incoherente')
    require(record['raw_stored'] is False,'Este esquema solo almacena campos seleccionados')
    dt.datetime.fromisoformat(record['retrieved_at'])
    return record

def fetch(source,i):
    i,u=url_for(source,i);raw,headers=retrieve(u);return verify(make_record(source,i,raw,headers))

def load_records(path):
    files=sorted(Path(path).glob('*.json'));require(bool(files),'Directorio de registros vacío')
    records={}
    for f in files:
        r=verify(academy.read(f));key=(r['source'],r['accession']);require(key not in records,'Registro duplicado: '+str(key));records[key]=r
    return records

def integrate(records):
    nodes=[];links=[];evidence=[]
    def add(r):
        k=r['source']+':'+r['accession']
        p=r['payload'];nodes.append({'id':k,'source':r['source'],'accession':r['accession'],'label':p.get('symbol',p.get('title',p.get('entry',r['accession']))),'record_hash':r['record_sha256']})
        return k
    for r in records.values():verify(r);add(r)
    def edge(a,b,relation,evidence_type,level,scope):
        links.append({'source':a['source']+':'+a['accession'],'target':b['source']+':'+b['accession'],'relation':relation,'evidence_type':evidence_type,'level':level,'scope':scope,'source_hashes':[a['record_sha256'],b['record_sha256']],'source_urls':[a['record_url'],b['record_url']]})
    genes=[r for r in records.values() if r['source']=='ncbi'];proteins=[r for r in records.values() if r['source']=='uniprot'];pred=[r for r in records.values() if r['source']=='alphafold'];geos=[r for r in records.values() if r['source']=='geo']
    for a in genes:
        for b in proteins:
            x,y=a['payload'],b['payload']
            if x['taxon_id']==y['taxon_id'] and x['gene_id'] in y['gene_ids']:
                edge(a,b,'cross_reference_gene_protein','database_annotation','U','Identidad catalogada; no mide expresión, actividad ni utilidad clínica.')
    for b in proteins:
        for c in pred:
            if b['accession']==c['accession'] and any(m['uniprotAccession']==b['accession'] for m in c['payload']['models']):
                edge(b,c,'has_prediction','computational_prediction','D','Estructura predicha; no es estructura experimental ni valida función.')
    for a in geos:
        for b in geos:
            if a['payload']['record_type']=='series' and a['accession'] in b['payload'].get('series',[]):
                edge(a,b,'series_contains_sample','repository_metadata','U','Pertenencia a una serie, no emparejamiento de pacientes.')
    for a in records.values():
        p=a['payload']
        evidence.append({'source':a['source'],'accession':a['accession'],'scope':p.get('quantity_scope',p.get('scope',p.get('table_scope','annotation_or_metadata'))),'evidence_level':'D' if a['source']=='alphafold' else 'U','source_url':a['record_url'],'record_hash':a['record_sha256'],'retrieved_at':a['retrieved_at'],'limitation':'Revisión de evidencia primaria pendiente; no inferir abundancia, causalidad ni validez clínica.'})
    comparisons=[]
    samples=[r for r in geos if r['payload']['record_type']=='sample']
    for ix,a in enumerate(samples):
        for b in samples[ix+1:]:
            x,y=a['payload'],b['payload']
            if not(set(x['series'])&set(y['series']) and x['platforms']==y['platforms'] and x['processing']==y['processing']):continue
            common=sorted(x['values'].keys()&y['values'].keys())
            comparisons.append({'sample_a':a['accession'],'sample_b':b['accession'],'shared_probes':len(common),'delta_b_minus_a':[{'probe':k,'a':x['values'][k],'b':y['values'][k],'delta':y['values'][k]-x['values'][k]} for k in common],'interpretation':'Diferencia descriptiva de sondas RMA del subconjunto quick. Sin mapeo gen/sonda, replicación, inferencia ni emparejamiento biológico confirmado.'})
    return {'schema_version':'research-0.3','nodes':nodes,'edges':links,'evidence':evidence,'geo_descriptive_comparisons':comparisons,'gaps':['No hay abundancia proteica por muestra en metadatos PRIDE.','No combinar cuantitativamente cohortes GEO/PRIDE sin correspondencia documentada.','No se evaluaron biomarcadores clínicos ni validación funcional.'],'note':'Grafo de catálogo separado del grafo pedagógico; U no significa que el identificador sea falso; indica evidencia biológica no evaluada.'}

def write_results(out,report):
    out=Path(out);require(not any((out/n).exists() for n in ('report.json','evidence.csv','graph.json')),'No sobrescribir resultados')
    academy.write(out/'report.json',report)
    academy.write(out/'graph.json',{k:report[k] for k in ('schema_version','nodes','edges')})
    with (out/'evidence.csv').open('x',encoding='utf-8',newline='') as f:
        fields=['source','accession','scope','evidence_level','source_url','record_hash','retrieved_at','limitation'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(report['evidence'])

def quantified(rna_file,protein_file,manifest):
    """Descriptive correlations only, explicit cohort+sample+feature mapping by user."""
    require(manifest.get('same_cohort_confirmed') is True and isinstance(manifest.get('cohort_id'),str) and bool(manifest['cohort_id'].strip()),'No se confirmó misma cohorte')
    require(manifest.get('data_provenance') in ('public_deidentified','synthetic') and bool(manifest.get('source_reference')) and bool(manifest.get('rna_units')) and bool(manifest.get('protein_units')),'Procedencia y unidades obligatorias')
    def table(p):
        data={}
        with Path(p).open(encoding='utf-8',newline='') as f:
            rdr=csv.DictReader(f);require(rdr.fieldnames==['sample_id','feature_id','value'],'CSV: sample_id,feature_id,value')
            for r in rdr:
                k=(r['sample_id'],r['feature_id']);require(all(k) and k not in data,'ID vacío o duplicado');v=float(r['value']);require(math.isfinite(v),'Valor no finito');data[k]=v
        return data
    a,b=table(rna_file),table(protein_file);pairs=manifest['sample_pairs'];features=manifest['feature_pairs']
    require(isinstance(pairs,list) and isinstance(features,list) and bool(features),'Mapeo inválido')
    require(len(pairs)>=3 and len({x['rna'] for x in pairs})==len({x['protein'] for x in pairs})==len(pairs),'Mapeo de muestras no unívoco o n<3')
    require(len({x['gene'] for x in features})==len({x['protein'] for x in features})==len(features),'Mapeo de características no unívoco')
    rows=[]
    for f in features:
        x=[];y=[]
        for s in pairs:
            ka=(s['rna'],f['gene']);kb=(s['protein'],f['protein'])
            if ka in a and kb in b:x.append(a[ka]);y.append(b[kb])
        corr=statistics.correlation(x,y) if len(x)>=3 and len(set(x))>1 and len(set(y))>1 else None
        rows.append({'gene':f['gene'],'protein':f['protein'],'n_complete':len(x),'n_missing_pairs':len(pairs)-len(x),'pearson_r':corr})
    return {'cohort_id':manifest['cohort_id'],'data_provenance':manifest['data_provenance'],'source_reference':manifest['source_reference'],'units':{'rna':manifest['rna_units'],'protein':manifest['protein_units']},'rna_sha256':sha(Path(rna_file).read_bytes()),'protein_sha256':sha(Path(protein_file).read_bytes()),'manifest_sha256':sha(canonical(manifest)),'results':rows,'limitation':'Correspondencia declarada por el usuario, no verificada biológicamente; correlación descriptiva, sin p-valores, ajuste de confusión ni utilidad clínica.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('fetch');q.add_argument('--source',choices=SOURCES,required=True);q.add_argument('--id',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('case');q.add_argument('--out',required=True)
    q=s.add_parser('integrate');q.add_argument('--records',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('quantitative');q.add_argument('--rna',required=True);q.add_argument('--protein',required=True);q.add_argument('--manifest',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('verify');q.add_argument('--records',required=True)
    a=p.parse_args()
    if a.cmd=='fetch':r=fetch(a.source,a.id);academy.write(a.out,r);academy.emit({'source':r['source'],'accession':r['accession'],'saved':a.out,'record_sha256':r['record_sha256']})
    elif a.cmd=='case':
        out=Path(a.out);require(not out.exists() or not any(out.iterdir()),'Destino existente no vacío')
        for source,i in CASE:
            r=fetch(source,i);academy.write(out/f'{source}-{i}.json',r)
        academy.emit({'records':len(load_records(out)),'saved':str(out)})
    elif a.cmd=='integrate':report=integrate(load_records(a.records));write_results(a.out,report);academy.emit({'nodes':len(report['nodes']),'edges':len(report['edges']),'saved':a.out})
    elif a.cmd=='quantitative':report=quantified(a.rna,a.protein,academy.read(a.manifest));academy.write(a.out,report);academy.emit(report)
    else:academy.emit({'records_verified':len(load_records(a.records))})
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,TypeError,RuntimeError,URLError) as e:print(f'Error: {e}',file=sys.stderr);sys.exit(1)
