"""v0.7: teaching calculators, public metadata and scoped documentary graph."""
import argparse,csv,hashlib,json,math,statistics
import engine
ROOT=engine.ROOT;DATA=engine.DATA
ADDUCTS={'[M-H]-':-1.007276466621,'[M+H]+':1.007276466621,'[M+Na]+':22.989218}
def number(x,name,lo=0,positive=False,hi=None):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<lo or (positive and x==0) or (hi is not None and x>hi):raise ValueError(name+": valor inválido")
    return x
def theoretical(mass,adduct):
    number(mass,"masa neutra",positive=True)
    if adduct not in ADDUCTS:raise ValueError("Aducto no incluido")
    x=mass+ADDUCTS[adduct];number(x,"m/z teórico",positive=True);return x
def ppm(observed,expected):
    number(observed,"m/z observado",positive=True);number(expected,"m/z teórico",positive=True)
    return 1e6*(observed-expected)/expected
def mass_match(mz,adduct,tol,compounds):
    number(mz,"m/z",positive=True);number(tol,"tolerancia",positive=True,hi=100)
    if adduct not in ADDUCTS:raise ValueError("Aducto no incluido")
    rows=[]
    for c in compounds:
        if c["status"] not in ("exact_previous_identity","named_comparator"):continue
        expected=theoretical(c["mass"],adduct);error=ppm(mz,expected)
        if abs(error)<=tol:rows.append(dict(cid=c["cid"],label=c["label"],formula=c["formula"],theoretical_mz=expected,ppm=error))
    return sorted(rows,key=lambda x:(abs(x["ppm"]),x["cid"]))
def qc(feature):
    area=number(feature["area"],"área",positive=True);blank=number(feature["blank"],"blanco");vals=feature["qc"]
    if len(vals)<3:raise ValueError("Tres lecturas QC requeridas")
    for x in vals:number(x,"QC")
    mean=statistics.mean(vals)
    if not mean:raise ValueError("Media QC nula")
    cv=100*statistics.stdev(vals)/mean;ratio=blank/area
    return dict(blank_ratio=ratio,cv_pct=cv,status="pasa filtro docente" if ratio<=.2 and cv<=20 else "revisar QC")
def feature_result(f,compounds,tol=5):
    q=qc(f);rows=mass_match(f["mz"],f["adduct"],tol,compounds) if q["status"]=="pasa filtro docente" else []
    status="QC insuficiente; no anotar" if q["status"]!="pasa filtro docente" else "sin candidato en panel" if not rows else "compatibilidad de masa; no identificación"
    return dict(id=f["id"],qc=q,candidates=rows,status=status)
def similarity(a,b):
    if a["adduct"].endswith("-")!=b["adduct"].endswith("-"):return None
    x,y=a["fragments"],b["fragments"]
    if len(x)!=len(y) or not x:raise ValueError("Bins incompatibles")
    for v in x+y:number(v,"intensidad")
    den=math.sqrt(sum(v*v for v in x)*sum(v*v for v in y))
    return None if not den else sum(i*j for i,j in zip(x,y))/den
def culture(group):
    days=number(group["days"],"días",positive=True);rs=group["replicates"]
    if len(rs)<3:raise ValueError("Tres réplicas requeridas")
    yields=[]
    for b,c in rs:number(b,"biomasa");number(c,"contenido",hi=1000);yields.append(b*c)
    return dict(id=group["id"],biomass_mean=statistics.mean(r[0] for r in rs),content_mean=statistics.mean(r[1] for r in rs),titre_mean=statistics.mean(yields),titre_sd=statistics.stdev(yields),productivity_mean=statistics.mean(yields)/days)
def zprime(controls):
    h,l=controls["high"],controls["low"]
    if min(len(h),len(l))<3:raise ValueError("Controles insuficientes")
    for x in h+l:number(x,"señal")
    diff=statistics.mean(h)-statistics.mean(l)
    if diff<=0:raise ValueError("Ventana sin separación correcta")
    return 1-3*(statistics.stdev(h)+statistics.stdev(l))/diff
def screen(h,controls):
    z=zprime(controls);high=statistics.mean(controls["high"]);low=statistics.mean(controls["low"])
    if len(h["primary"])<3:raise ValueError("Réplicas insuficientes")
    for x in h["primary"]:number(x,"señal")
    primary=100*(high-statistics.mean(h["primary"]))/(high-low)
    o=h["orthogonal_pct"];v=h["viability_pct"];flag=h["interference"]
    if o is not None:number(o,"respuesta ortogonal",hi=100)
    if v is not None:number(v,"viabilidad",hi=100)
    if flag is not None and not isinstance(flag,bool):raise ValueError("Interferencia inválida")
    reasons=[]
    if z<.5:reasons.append("ventana insuficiente")
    if primary<50:reasons.append("respuesta primaria inferior al umbral docente")
    if flag is True:reasons.append("interferencia")
    if v is not None and v<80:reasons.append("viabilidad reducida")
    if o is not None and o<50:reasons.append("sin confirmación ortogonal docente")
    if None in (o,v,flag):reasons.append("controles faltantes")
    return dict(id=h["id"],zprime=z,primary_pct=primary,reasons=reasons,status="revisar/descartar hipótesis docente" if reasons else "candidato ficticio a revisión adicional")
def load():return engine.load(DATA/"discovery.json"),engine.load(DATA/"discovery_snapshot.json")
def validate(d,s):
    ids={x["id"] for x in d["sources"]};assert len(ids)==len(d["sources"])
    for c in s["compounds"]:
        if c["status"] in ("exact_previous_identity","named_comparator"):number(c["mass"],"masa",positive=True);assert c["inchikey"] and c["formula"]
    reqs=[c["request"] for c in s["compounds"]]+[r for p in s["projects"] for r in [p["search"],p.get("summary",{})]]
    for r in reqs:
        if r.get("status")=="retrieved":assert hashlib.sha256((DATA/"discovery_raw"/r["file"]).read_bytes()).hexdigest()==r["sha256"]
    for p in s["projects"]:
        if p["status"]=="exact_metadata":assert p["record"]["project_acc"]==p["accession"] and p["record"]["taxid"]==94328
    for f in d["features"]:feature_result(f,s["compounds"]);assert len(f["fragments"])==len(d["fragment_bins"])
    for c in d["groups"]:culture(c)
    for h in d["screens"]:screen(h,d["controls"])
    for r in d["relations"]:assert set(r["sources"])<=ids
    return dict(compounds=len([c for c in s["compounds"] if c["status"] in ("exact_previous_identity","named_comparator")]),projects=sum(p["status"]=="exact_metadata" for p in s["projects"]),genes=len(d["genes"]),features=len(d["features"]),culture_groups=len(d["groups"]),screen_cases=len(d["screens"]),cases=len(d["cases"]),sources=len(d["sources"]))
def graph(d,s):
    base=engine.load(DATA/"network_graph.json");n={x["id"]:x for x in base["nodes"]};e=list(base["edges"])
    def node(i,k,label,**meta):assert i not in n;n[i]=dict(id=i,type=k,label=label,**meta)
    def edge(a,b,r,refs,scope):e.append(dict(id="DE-"+str(len(e)+1),source=a,target=b,relation=r,sources=refs,scope=scope,evidence="N/A contextual o simulación; no prueba eficacia"))
    scope="documentación de biosíntesis vegetal; no resultado clínico";sim="simulación docente; no medición ni identificación experimental"
    node("DISC-M12","módulo docente","M12: biotecnología vegetal y descubrimiento")
    for src in d["sources"]:node(src["id"],"fuente descubrimiento",src["title"],url=src["url"],metadata=src)
    for c in s["compounds"]:
        if c["status"] not in ("exact_previous_identity","named_comparator"):continue
        i="CID:"+str(c["cid"]);src="DISC-PC:"+str(c["cid"])
        if i not in n:node(i,"comparador estructural de masa",c["label"],url="https://pubchem.ncbi.nlm.nih.gov/compound/"+str(c["cid"]))
        node(src,"fuente masa PubChem",c["label"]+" · masa monoisotópica",url=c["request"]["url"],metadata=c)
        edge(i,src,"masa e identidad de registro",["DISC-S01",src],"metadato químico; no detección en lote")
    for p in s["projects"]:
        if p["status"]!="exact_metadata":continue
        i=p["accession"];node(i,"BioProject NCBI",p["record"]["project_title"],url="https://www.ncbi.nlm.nih.gov/bioproject/"+i,metadata=p["record"])
        edge("PL07",i,"proyecto de datos de especie",["DISC-S06"],scope)
        if i in ("PRJNA751270","PRJNA751274"):edge(i,"DISC-S04","acceso citado por artículo",["DISC-S04","DISC-S06"],scope)
    for x in d["genes"]:node(x["id"],x["kind"],x["label"],metadata=x);edge("PL07",x["id"],"símbolo de artículo de jengibre",["DISC-S04"],scope)
    for r in d["relations"]:edge(r["source"],r["target"],r["relation"],r["sources"],r["evidence"])
    node("DISC-PATH","ruta propuesta de biosíntesis","Biosíntesis de gingeroles · 12 familias propuestas")
    edge("PL07","DISC-PATH","ruta propuesta por estudio multiómico",["DISC-S05"],scope)
    edge("DISC-PATH","CID:442793","contexto de biosíntesis de gingeroles",["DISC-S04","DISC-S05"],scope)
    for x in d["genes"][2:]:edge(x["id"],"DISC-PATH","gen situado en contexto de biosíntesis por autores",["DISC-S04"],scope)
    for f in d["families"]:
        i="DISC-FAM:"+f;node(i,"familia en ruta propuesta",f);edge("DISC-PATH",i,"familia propuesta por autores",["DISC-S05"],scope)
    for x in d["features"]:
        node(x["id"],"señal LC-MS ficticia",x["label"],synthetic=True);edge("DISC-M12",x["id"],"práctica de desreplicación",["DISC-S02","DISC-S03"],sim)
        for c in feature_result(x,s["compounds"])["candidates"]:edge(x["id"],"CID:"+str(c["cid"]),"compatibilidad de masa en panel a 5 ppm",["DISC-S01"],sim)
    for i,a in enumerate(d["features"]):
        for b in d["features"][i+1:]:
            v=similarity(a,b)
            if v is not None and v>=.8 and qc(a)["status"]==qc(b)["status"]=="pasa filtro docente":edge(a["id"],b["id"],"similitud de vectores ficticios; coseno ≥0.8",["DISC-S03"],sim)
    for g in d["groups"]:node(g["id"],"cultivo hipotético",g["label"],synthetic=True);edge("DISC-M12",g["id"],"práctica productividad",["DISC-S07"],sim)
    for h in d["screens"]:node(h["id"],"cribado ficticio",h["label"],synthetic=True);edge("DISC-M12",h["id"],"práctica controles",["DISC-S08","DISC-S09"],sim)
    for c in d["cases"]:node(c["id"],"caso docente",c["title"],synthetic=True);edge("DISC-M12",c["id"],"práctica",[],sim)
    assert len({x["id"] for x in e})==len(e) and all(x["source"] in n and x["target"] in n and set(x["sources"])<=set(n) for x in e)
    return dict(schema_version="0.7.0",kind="Capas anteriores + biotecnología vegetal y descubrimiento",nodes=list(n.values()),edges=e)
def build():
    d,s=load();stats=validate(d,s);g=graph(d,s);stats.update(nodes=len(g["nodes"]),edges=len(g["edges"]))
    results=dict(features=[feature_result(f,s["compounds"]) for f in d["features"]],cultures=[culture(c) for c in d["groups"]],screens=[screen(h,d["controls"]) for h in d["screens"]],similarities=[dict(a=a["id"],b=b["id"],cosine=similarity(a,b)) for i,a in enumerate(d["features"]) for b in d["features"][i+1:]])
    engine.save_json(DATA/"discovery_results.json",results);engine.save_json(DATA/"discovery_graph.json",g);engine.graphml(g,DATA/"discovery_graph.graphml");engine.save_json(DATA/"discovery_summary.json",stats)
    with (DATA/"discovery_mass_matches.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["feature","status","cid","candidate","formula","theoretical_mz","ppm"])
        for x in results["features"]:
            for c in x["candidates"] or [{}]:w.writerow([x["id"],x["status"],c.get("cid"),c.get("label"),c.get("formula"),c.get("theoretical_mz"),c.get("ppm")])
    payload=json.dumps(dict(data=d,snapshot=s,stats=stats,graph=g),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    (ROOT/"discovery.html").write_text((ROOT/"assets/discovery.template.html").read_text().replace("__DATA__",payload),encoding="utf8")
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=["build","validate","match"]);p.add_argument("--mz",type=float,default=285.0405);p.add_argument("--adduct",choices=ADDUCTS,default="[M-H]-");p.add_argument("--ppm",type=float,default=5);a=p.parse_args();d,s=load()
    out=build() if a.action=="build" else validate(d,s) if a.action=="validate" else mass_match(a.mz,a.adduct,a.ppm,s["compounds"])
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
