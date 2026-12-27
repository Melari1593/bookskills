"""Systems biology: bounded public metadata, traceable exploratory models."""
import argparse, csv, hashlib, json, math, re, sys, datetime, urllib.request, urllib.parse, tempfile
from pathlib import Path
from importlib.metadata import version
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'references'
EX=REF/'systems-examples'
SOURCES=REF/'systems-data'
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(b): return hashlib.sha256(b).hexdigest()
def sha(p): return digest(Path(p).read_bytes())
def canonical(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def save(p,x):
    with Path(p).open('x',encoding='utf-8') as f: json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False)
def url(source,id):
    if source=='biomodels' and re.fullmatch(r'BIOMD[0-9]{10}|MODEL[0-9]{10}',id):
        return f'https://www.ebi.ac.uk/biomodels/{id}?format=json'
    if source=='kegg' and re.fullmatch(r'hsa[0-9]{5}',id):
        return f'https://rest.kegg.jp/get/{id}'
    raise ValueError('Accesión inválida; BioModels o vía humana KEGG')
def normalize(source,id,raw):
    endpoint=url(source,id)
    if source=='biomodels':
        d=json.loads(raw)
        if not isinstance(d,dict) or not d.get('name') or d.get('submissionId')!=id:
            # BioModels uses a nested identifier object in some records.
            if not isinstance(d,dict) or not d.get('name') or id not in (d.get('modelId'),d.get('id'),d.get('publicationId')):
                raise ValueError('Identidad BioModels no verificada')
        pub=d.get('publication') or {}
        fields={'name':d['name'],'publication':{k:pub[k] for k in ('title','doi','pubmedId','year','type','accession') if k in pub},'curation_status':d.get('curationStatus'),'model_id':id,'main_files':[{k:f[k] for k in ('name','sha256sum','fileSize') if k in f} for f in (d.get('files') or {}).get('main',[])]}
    else:
        text=raw.decode('utf-8')
        entry=re.search(r'^ENTRY\s+(\S+)',text,re.M);name=re.search(r'^NAME\s+([^\n]+)',text,re.M)
        if not entry or entry.group(1)!=id or not name: raise ValueError('Registro KEGG inválido')
        fields={'pathway_id':id,'name':name.group(1).strip(),'redistribution':'local academic use only'}
    record=dict(source=source,id=id,url=endpoint,retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),response_sha256=digest(raw),payload=fields,evidence='U')
    return {**record,'record_sha256':digest(canonical(record))}
def verify(r):
    body={k:v for k,v in r.items() if k!='record_sha256'}
    if r['url']!=url(r['source'],r['id']) or digest(canonical(body))!=r['record_sha256'] or not re.fullmatch('[a-f0-9]{64}',r['response_sha256']):
        raise ValueError('Registro alterado')
    return r
def fetch(source,id,academic=False):
    endpoint=url(source,id)
    if source=='kegg' and not academic: raise ValueError('KEGG requiere confirmar uso académico autorizado; no redistribuir')
    req=urllib.request.Request(endpoint,headers={'Accept':'application/json' if source=='biomodels' else 'text/plain','User-Agent':'BiotechnologyAcademy/0.8 (educational)'})
    with urllib.request.urlopen(req,timeout=20) as res:
        raw=res.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError('Respuesta demasiado grande')
    return normalize(source,id,raw)
def download_sbml(record,filename,out):
    record=verify(record)
    if record['source']!='biomodels' or not re.fullmatch(r'[A-Za-z0-9_.-]+\.xml',filename) or Path(filename).name!=filename:
        raise ValueError('Nombre SBML inválido')
    item=next((f for f in record['payload'].get('main_files',[]) if f.get('name')==filename),None)
    if not item or not re.fullmatch('[a-f0-9]{64}',item.get('sha256sum','')):
        raise ValueError('No hay checksum de archivo en catálogo')
    endpoint='https://www.ebi.ac.uk/biomodels/model/download/'+record['id']+'?'+urllib.parse.urlencode({'filename':filename})
    with urllib.request.urlopen(endpoint,timeout=25) as r: raw=r.read(5_000_001)
    if len(raw)>5_000_000 or digest(raw)!=item['sha256sum']: raise ValueError('SBML no coincide con checksum de origen')
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'model.xml';p.write_bytes(raw);validation=sbml_check(p)
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    with (out/filename).open('xb') as f: f.write(raw)
    save(out/'provenance.json',{'source_record_sha256':record['record_sha256'],'url':endpoint,'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'validation':validation})
    return validation
def catalog():
    records=[verify(load(p)) for p in sorted(SOURCES.glob('*.json'))]
    proof=load(REF/'systems-public-model-validation.json')
    source=next(r for r in records if r['id']==proof['accession'])
    if not any(f.get('name')==proof['filename'] and f.get('sha256sum')==proof['sha256'] for f in source['payload']['main_files']):
        raise ValueError('Validación SBML no coincide con catálogo')
    return {'records':records,'public_sbml_validation':proof,'missing_sources':sorted({'biomodels','kegg'}-{r['source'] for r in records}),'note':'KEGG: no snapshot redistribuido; U no es validación científica'}
def checked_file(name,manifest,folder=EX):
    if Path(name).name!=name: raise ValueError('Ruta inválida')
    p=folder/name
    if sha(p)!=manifest['files'][name]: raise ValueError('Hash incorrecto: '+name)
    return p
def manifest(folder=EX):
    m=load(folder/'manifest.json')
    if m['data_kind']!='synthetic': raise ValueError('Ejemplo exclusivo de datos sintéticos')
    for n in m['files']: checked_file(n,m,folder)
    return m
def simulate(p,dt=.05,end=20):
    keys=('signal_decay','activation','matrix_decay','production')
    if set(p)!=set(keys) or any(not isinstance(p[k],(int,float)) or not math.isfinite(p[k]) or not 0<p[k]<=2 for k in keys):
        raise ValueError('Parámetros adimensionales fuera del dominio didáctico')
    if not all(math.isfinite(v) and v>0 for v in (dt,end)) or dt>.1 or end>100 or end/dt>20000: raise ValueError('Paso o horizonte inválidos')
    def f(y):
        s,a,m=y
        return (-p['signal_decay']*s, p['activation']*s*(1-a)-.3*a, p['production']*a-p['matrix_decay']*m)
    def add(y,k,scale): return [u+scale*v for u,v in zip(y,k)]
    y=[1.,0.,0.];t=0.;series=[{'t':t,'signal':y[0],'activation':y[1],'matrix':y[2]}]
    while end-t>1e-10:
        h=min(dt,end-t);k1=f(y);k2=f(add(y,k1,h/2));k3=f(add(y,k2,h/2));k4=f(add(y,k3,h))
        y=[v+h*(a+2*b+2*c+d)/6 for v,a,b,c,d in zip(y,k1,k2,k3,k4)]
        if any(not math.isfinite(v) or v<0 for v in y): raise ValueError('Solución inválida')
        t+=h;series.append(dict(t=t,signal=y[0],activation=y[1],matrix=y[2]))
    return {'series':series,'endpoint':series[-1],'units':'dimensionless synthetic','method':'RK4'}
def sensitivity(p):
    baseline=simulate(p);fine=simulate(p,dt=.025)
    effects=[]
    for k,v in p.items():
        lo=simulate({**p,k:v*.9})['endpoint']['matrix']; hi=simulate({**p,k:v*1.1})['endpoint']['matrix']
        effects.append({'parameter':k,'minus10':lo,'plus10':hi,'central_elasticity':(hi-lo)/(.2*baseline['endpoint']['matrix'])})
    return {'baseline':baseline['endpoint'],'step_halving_error':max(abs(baseline['endpoint'][k]-fine['endpoint'][k]) for k in ('signal','activation','matrix')),'sensitivity':effects,'interpretation':'local one-at-a-time, no calibration or clinical prediction'}
def scenario_coupling(p):
    """Dimensionless scenario factors, never inferred from GRN/LR or flux scores."""
    cases=[]
    for name,c,g,f in [('reference',1,1,1),('communication_half',.5,1,1),('regulation_half',1,.5,1),('flux_proxy_half',1,1,.5),('all_half',.5,.5,.5)]:
        q={**p,'activation':p['activation']*c,'production':p['production']*g*f}
        cases.append({'scenario':name,'communication_factor':c,'regulation_factor':g,'flux_proxy_factor':f,'endpoint':simulate(q)['endpoint']})
    return {'cases':cases,'identifiability':'regulation and flux factors enter only as product; cannot identify separately from matrix output','calibrated':False}
def import_scenic(path,expected_sha,data_kind='synthetic'):
    if data_kind not in ('synthetic','public_deidentified') or sha(path)!=expected_sha: raise ValueError('Procedencia no confirmada')
    result=[];seen=set()
    with Path(path).open(newline='',encoding='utf-8') as f:
        for r in csv.DictReader(f):
            tf,target=r['TF'].strip(),r['target'].strip();w=float(r['importance'])
            if not tf or not target or tf==target or (tf,target) in seen or not math.isfinite(w) or w<0: raise ValueError('Arista GRN inválida')
            seen.add((tf,target));result.append(dict(tf=tf,target=target,importance=w,kind='expression_inferred_unsigned',record_hash=expected_sha,data_kind=data_kind))
    if not result: raise ValueError('GRN vacío')
    return result
def import_liana(path,expected_sha,data_kind='synthetic'):
    if data_kind not in ('synthetic','public_deidentified') or sha(path)!=expected_sha: raise ValueError('Procedencia no confirmada')
    result=[];seen=set()
    with Path(path).open(newline='',encoding='utf-8') as f:
        for r in csv.DictReader(f):
            fields={k:r[k].strip() for k in ('source','target','ligand_complex','receptor_complex')}
            key=tuple(fields.values());score=float(r['lr_means'])
            if not all(key) or key in seen or not math.isfinite(score) or score<0: raise ValueError('Interacción inválida')
            seen.add(key);result.append({**fields,'lr_means':score,'record_hash':expected_sha,'data_kind':data_kind,'interpretation':'coexpression candidate, not physical interaction'})
    if not result: raise ValueError('No hay candidatos')
    return result
def graph(reg,lr,m):
    nodes={};edges=[]
    def node(layer,label):
        key=f'{layer}:{label}';nodes[key]={'id':key,'label':label,'layer':layer,'data_kind':'synthetic'};return key
    def edge(a,b,kind,h,**extra): edges.append({'source':a,'target':b,'type':kind,'record_hash':h,'evidence':'D','data_kind':'synthetic',**extra})
    for r in reg: edge(node('regulation',r['tf']),node('regulation',r['target']),'inferred_unsigned',r['record_hash'],importance=r['importance'])
    for r in lr:
        a=node('cell',r['source']);b=node('cell',r['target']);pair=node('communication',r['source']+' → '+r['target']+': '+r['ligand_complex']+' → '+r['receptor_complex'])
        edge(a,pair,'candidate_sender',r['record_hash'],score=r['lr_means']);edge(pair,b,'candidate_receiver',r['record_hash'],score=r['lr_means'])
    h=m['files']['parameters.json'];edge(node('dynamics','signal'),node('dynamics','activation'),'model_term',h);edge(node('dynamics','activation'),node('dynamics','matrix'),'model_term',h)
    h=m['files']['metabolic.json'];edge(node('metabolism','DEMO_A'),node('metabolism','DEMO_B'),'stoichiometric_conversion',h)
    # Cross-layer links are explicit hypotheses, not fitted causal links.
    edge(node('regulation',reg[0]['target']),node('dynamics','activation'),'hypothesis_not_tested',reg[0]['record_hash'],falsifier='Independent activity measurements do not track activation')
    first=lr[0]
    pair=node('communication',first['source']+' → '+first['target']+': '+first['ligand_complex']+' → '+first['receptor_complex'])
    edge(pair,node('dynamics','signal'),'hypothesis_not_tested',first['record_hash'],falsifier='Independent spatial and functional data do not support signal association')
    edge(node('dynamics','activation'),node('metabolism','DEMO_B'),'hypothesis_not_tested',h,falsifier='Independent measurements refute predicted association')
    return {'nodes':list(nodes.values()),'edges':edges,'clinical_validation':False,'graph_type':'multilayer_synthetic'}
def demo():
    m=manifest();params=load(EX/'parameters.json')
    reg=import_scenic(EX/'scenic.csv',m['files']['scenic.csv']);lr=import_liana(EX/'liana.csv',m['files']['liana.csv'])
    return {'data_kind':'synthetic','clinical_validation':False,'dynamics':sensitivity(params),'coupling_scenarios':scenario_coupling(params),'regulation':reg,'communication':lr,'graph':graph(reg,lr,m),'provenance':m}
def sbml_check(path):
    import libsbml
    p=Path(path)
    if p.stat().st_size>5_000_000: raise ValueError('SBML supera límite')
    raw=p.read_bytes()
    if re.search(br'<!DOCTYPE|<!ENTITY',raw,re.I): raise ValueError('DTD/entidades no permitidas')
    doc=libsbml.readSBMLFromString(raw.decode('utf-8'))
    doc.checkInternalConsistency()
    errors=[doc.getError(i).getMessage() for i in range(doc.getNumErrors()) if doc.getError(i).getSeverity()>=libsbml.LIBSBML_SEV_ERROR]
    if errors or doc.getModel() is None: raise ValueError('SBML inválido: '+str(errors[:3]))
    model=doc.getModel()
    return {'sha256':digest(raw),'level':doc.getLevel(),'version':doc.getVersion(),'species':model.getNumSpecies(),'reactions':model.getNumReactions(),'model_id':model.getId(),'validation':'internal consistency; not biological validation'}
def cobra_demo(out):
    import cobra
    from cobra.flux_analysis import flux_variability_analysis
    from cobra.io import read_sbml_model,write_sbml_model
    m=manifest();spec=load(EX/'metabolic.json');out=Path(out);out.mkdir(exist_ok=False,parents=True)
    model=cobra.Model('DEMO_metabolic')
    mets={k:cobra.Metabolite(k,compartment='c') for k in spec['metabolites']}
    for row in spec['reactions']:
        r=cobra.Reaction(row['id']);r.bounds=tuple(row['bounds']);r.add_metabolites({mets[k]:v for k,v in row['stoich'].items()});model.add_reactions([r])
    model.objective=spec['objective'];baseline=model.optimize()
    if baseline.status!='optimal': raise ValueError('Optimización no factible')
    fva=flux_variability_analysis(model,fraction_of_optimum=.9,processes=1)
    with model:
        model.reactions.get_by_id('DEMO_in').upper_bound=5;limited=model.optimize()
        if limited.status!='optimal': raise ValueError('Escenario no factible')
    path=out/'demo.xml';write_sbml_model(model,str(path));validation=sbml_check(path);again=read_sbml_model(str(path)).optimize()
    if again.status!='optimal' or not math.isclose(again.objective_value,baseline.objective_value): raise ValueError('SBML round-trip inconsistent')
    result={'data_kind':'synthetic','objective':float(baseline.objective_value),'limited_objective':float(limited.objective_value),'fva_at_90_percent':fva.to_dict(orient='index'),'sbml':validation,'model_sha256':m['files']['metabolic.json'],'clinical_validation':False,'cobra_version':version('cobra'),'libsbml_version':version('python-libsbml')}
    save(out/'result.json',result);return result
def cobra_model(path,expected_sha,reactions,data_kind):
    """Analyze a verified, authorized constraint-based model without changing its objective."""
    import libsbml
    from cobra.io import read_sbml_model
    from cobra.flux_analysis import flux_variability_analysis
    if data_kind not in ('synthetic','public_deidentified') or sha(path)!=expected_sha:
        raise ValueError('Procedencia no confirmada')
    validation=sbml_check(path)
    doc=libsbml.readSBML(str(path));fbc=doc.getModel().getPlugin('fbc')
    if fbc is None or fbc.getNumObjectives()==0: raise ValueError('Requiere SBML FBC con objetivo declarado, no SBML cinético')
    model=read_sbml_model(str(path))
    if not reactions or len(reactions)>20 or len(set(reactions))!=len(reactions) or any(r not in model.reactions for r in reactions):
        raise ValueError('Seleccionar 1–20 IDs de reacción únicos existentes')
    baseline=model.optimize()
    if baseline.status!='optimal' or not math.isfinite(baseline.objective_value): raise ValueError('Sin solución óptima finita')
    fva=flux_variability_analysis(model,reaction_list=reactions,fraction_of_optimum=.9,processes=1)
    if not all(math.isfinite(v) for col in fva.to_dict().values() for v in col.values()): raise ValueError('FVA sin cota finita')
    return {'data_kind':data_kind,'validation':validation,'objective_value':float(baseline.objective_value),'objective_expression':str(model.objective.expression),'fva_at_90_percent':fva.to_dict(orient='index'),'cobra_version':version('cobra'),'clinical_validation':False}
def liana_demo(out):
    import numpy as np,pandas as pd,scanpy as sc,anndata as ad,liana as li
    rng=np.random.default_rng(81)
    genes=['DEMOL','DEMOR','DEMOX','DEMOY','DEMOZ']
    x=rng.poisson(2,size=(48,len(genes)));x[:24,0]+=9;x[24:,1]+=9
    a=ad.AnnData(x.astype(float),obs=pd.DataFrame({'population':pd.Categorical(['sender']*24+['receiver']*24)},index=[f'c{i}' for i in range(48)]),var=pd.DataFrame(index=genes))
    sc.pp.normalize_total(a,target_sum=1e4);sc.pp.log1p(a)
    resource=pd.DataFrame({'ligand':['DEMOL'],'receptor':['DEMOR']})
    li.mt.cellphonedb(a,groupby='population',resource=resource,use_raw=False,expr_prop=.1,min_cells=5,n_perms=20,seed=81,verbose=False)
    df=a.uns['liana_res'];out=Path(out);out.mkdir(parents=True,exist_ok=False)
    path=out/'liana.csv';df[['source','target','ligand_complex','receptor_complex','lr_means']].to_csv(path,index=False)
    rows=import_liana(path,sha(path));result={'data_kind':'synthetic','cells':48,'candidates':rows,'clinical_validation':False,'method':'LIANA cellphonedb; 20 permutations demo only','seed':81,'liana_version':version('liana'),'scanpy_version':version('scanpy'),'anndata_version':version('anndata'),'input_sha256':digest(canonical({'genes':genes,'counts':x.tolist(),'groups':['sender']*24+['receiver']*24,'resource':resource.to_dict('records')}))}
    save(out/'result.json',result);return result
def scenic_demo(out):
    import numpy as np,pandas as pd
    from ctxcore.genesig import GeneSignature
    from pyscenic.aucell import aucell
    rng=np.random.default_rng(81)
    genes=[f'DEMOG{i:02d}' for i in range(40)]
    x=rng.poisson(2,size=(24,len(genes)));x[:12,:4]+=10
    expr=pd.DataFrame(x,index=[f'cell{i}' for i in range(24)],columns=genes)
    sig=GeneSignature(name='DEMO_regulon',gene2weight={g:1. for g in genes[:4]})
    auc=aucell(expr,[sig],auc_threshold=.2,num_workers=1,seed=81)
    auc=auc.reindex(expr.index)
    vals=auc['DEMO_regulon'].tolist()
    if len(vals)!=24 or not all(math.isfinite(v) for v in vals): raise ValueError('AUCell inválido')
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    auc.to_csv(out/'aucell.csv')
    result={'data_kind':'synthetic','cells':24,'predefined_signature':True,'auc_mean_high':sum(vals[:12])/12,'auc_mean_baseline':sum(vals[12:])/12,'aucell_sha256':sha(out/'aucell.csv'),'input_sha256':digest(canonical({'genes':genes,'counts':x.tolist(),'signature':genes[:4],'seed':81})),'pyscenic_version':version('pyscenic'),'seed':81,'clinical_validation':False}
    save(out/'result.json',result);return result
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    for n in ('verify','demo','cobra','liana','scenic-aucell'): q=s.add_parser(n);q.add_argument('--out',required=True,type=Path)
    q=s.add_parser('fetch');q.add_argument('--source',required=True,choices=['biomodels','kegg']);q.add_argument('--id',required=True);q.add_argument('--out',required=True,type=Path);q.add_argument('--academic-use',action='store_true')
    q=s.add_parser('cobra-model');q.add_argument('--model',type=Path,required=True);q.add_argument('--sha256',required=True);q.add_argument('--reactions',nargs='+',required=True);q.add_argument('--data-kind',required=True,choices=['synthetic','public_deidentified']);q.add_argument('--out',type=Path,required=True)
    q=s.add_parser('dynamics');q.add_argument('--parameters',type=Path,required=True);q.add_argument('--out',type=Path,required=True)
    q=s.add_parser('download-sbml');q.add_argument('--record',type=Path,required=True);q.add_argument('--filename',required=True);q.add_argument('--out',type=Path,required=True)
    q=s.add_parser('sbml');q.add_argument('--model',required=True,type=Path);q.add_argument('--out',required=True,type=Path)
    for n in ('scenic-import','liana-import'):
        q=s.add_parser(n);q.add_argument('--input',type=Path,required=True);q.add_argument('--sha256',required=True);q.add_argument('--data-kind',required=True,choices=['synthetic','public_deidentified']);q.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.cmd in ('cobra','liana','scenic-aucell'): print(json.dumps({'cobra':cobra_demo,'liana':liana_demo,'scenic-aucell':scenic_demo}[a.cmd](a.out),indent=2));return
    if a.cmd=='download-sbml': print(json.dumps(download_sbml(load(a.record),a.filename,a.out),indent=2));return
    if a.cmd=='fetch': r=fetch(a.source,a.id,a.academic_use)
    elif a.cmd=='sbml': r=sbml_check(a.model)
    elif a.cmd=='cobra-model': r=cobra_model(a.model,a.sha256,a.reactions,a.data_kind)
    elif a.cmd=='dynamics': r={'parameter_sha256':sha(a.parameters),'data_kind':'synthetic','dynamics':sensitivity(load(a.parameters)),'coupling_scenarios':scenario_coupling(load(a.parameters))}
    elif a.cmd.endswith('-import'): r=(import_scenic if a.cmd=='scenic-import' else import_liana)(a.input,a.sha256,a.data_kind)
    else: r=catalog() if a.cmd=='verify' else demo()
    save(a.out,r);print(a.out)
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,ImportError,RuntimeError) as e: print('Error:',e,file=sys.stderr);sys.exit(1)
