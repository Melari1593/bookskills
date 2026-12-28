"""Phytotherapy v0.5 — modelado docente offline; no recetas ni decisiones de calidad reales."""
import argparse,csv,json,math
import engine
ROOT=engine.ROOT;DATA=engine.DATA

def number(x,name,lo=0,hi=None,positive=False):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<lo or (hi is not None and x>hi) or (positive and x==0):
        raise ValueError(f"{name}: valor inválido")
    return x

def mass(l):
    r=number(l["raw_g"],"masa inicial",positive=True)
    e=number(l["extract_g"],"extracto genuino",positive=True)
    w=number(l["raw_water_pct"],"humedad inicial",hi=100)
    v=number(l["extract_water_pct"],"humedad extracto",hi=100)
    ex=number(l["excipient_g"],"excipiente")
    sv=number(l["solvent_ml"],"solvente",positive=True)
    rd=r*(1-w/100);ed=e*(1-v/100)
    if not rd or not ed or ed>rd+1e-9:raise ValueError("Balance seco imposible en este modelo")
    m0=l.get("marker_raw_mg_g");m1=l.get("marker_extract_mg_g")
    # concentración por g de masa como se recibe, no por g seco.
    if m0 is not None:
        number(m0,"marcador inicial",hi=1000)
        if r*m0>rd*1000+1e-8:raise ValueError("Marcador inicial mayor que sólidos")
    if m1 is not None:
        number(m1,"marcador extracto",hi=1000)
        if e*m1>ed*1000+1e-8:raise ValueError("Marcador de extracto mayor que sólidos")
    recovered=None if m1 is None else e*m1
    recovery=None if m0 in (None,0) or recovered is None else 100*recovered/(r*m0)
    return dict(raw_dry_g=rd,extract_dry_g=ed,yield_dry_pct=100*ed/rd,der_genuine=r/e,der_dry=rd/ed,blend_g=e+ex,solvent_ml_g=sv/r,marker_recovered_mg=recovered,marker_blend_mg_g=None if recovered is None else recovered/(e+ex),recovery_pct=recovery,recovery_flag="no evaluada" if recovery is None else "revisar: supera 100 %" if recovery>100+1e-9 else "aparente, simulada")

def calibrate(x,y,area,dilution):
    if len(x)!=len(y) or len(x)<3 or len(set(x))<3:raise ValueError("Calibración insuficiente")
    for v in x:number(v,"concentración")
    for v in y:number(v,"área patrón")
    number(area,"área muestra");number(dilution,"dilución",lo=1)
    mx=sum(x)/len(x);my=sum(y)/len(y);ssx=sum((v-mx)**2 for v in x);ssy=sum((v-my)**2 for v in y)
    if not ssx or not ssy:raise ValueError("Calibración degenerada")
    b=sum((u-mx)*(v-my) for u,v in zip(x,y))/ssx;a=my-b*mx
    if b<=0:raise ValueError("Pendiente no positiva")
    r2=1-sum((v-(a+b*u))**2 for u,v in zip(x,y))/ssy
    c=(area-a)/b
    inside=min(x)-1e-9<=c<=max(x)+1e-9 and min(y)<=area<=max(y)
    return dict(slope=b,intercept=a,r2=r2,status="intervalo simulado" if inside else "fuera de intervalo; no cuantificar",vial_mg_l=c if inside else None,original_mg_l=c*dilution if inside else None)
def tlc(spot,front):
    number(front,"frente",positive=True);number(spot,"mancha",hi=front)
    return spot/front
def stability(initial,final):
    number(initial,"inicial",positive=True);number(final,"final")
    return dict(retention_pct=100*final/initial,change_pct=100*(final-initial)/initial,note="Solo comparación de lecturas; no vida útil")
def quality(d,documented):
    ids={x["id"] for x in d["quality"]}
    if not set(documented)<=ids:raise ValueError("Control desconocido")
    return dict(documented=len(set(documented)),missing=sorted(ids-set(documented)),status="sin decisión de liberación; revisión requerida")
def load():return engine.load(DATA/"lab.json")
def validate(d):
    assert d["synthetic"] is True
    atlas=engine.load();plants={p["id"] for p in atlas["plants"]}
    sources={s["id"] for s in d["sources"]};methods={m["id"] for m in d["methods"]};lots={l["id"] for l in d["lots"]}
    for key,ids in [("sources",sources),("methods",methods),("lots",lots)]:assert len(d[key])==len(ids)
    assert all(s["url"].startswith("https://") for s in d["sources"])
    for m in d["methods"]:assert set(m["sources"])<=sources and m["sources"]
    for l in d["lots"]:assert l["plant_id"] in plants;mass(l)
    assert len({c["id"] for c in d["cases"]})==len(d["cases"])
    for c in d["cases"]:assert c["method"] in methods and ("lot" not in c or c["lot"] in lots)
    assert len({c["id"] for c in d["certificates"]})==3
    for c in d["certificates"]:quality(d,c["documented"])
    return dict(lots=len(lots),certificates=len(d["certificates"]),methods=len(methods),cases=len(d["cases"]),sources=len(sources),quality_checks=len(d["quality"]))
def graph(d):
    base=engine.load(DATA/"safety_graph.json");nodes={n["id"]:n for n in base["nodes"]};edges=list(base["edges"])
    def n(i,k,l,**kw):
        assert i not in nodes;nodes[i]=dict(id=i,type=k,label=l,**kw)
    def e(s,t,r,refs):
        edges.append(dict(id="LE-"+str(len(edges)+1),source=s,target=t,relation=r,sources=refs,scope="simulación docente o método; sin inferencia clínica"))
    n("LAB-M03","módulo docente","M03: extracción, formulación y calidad")
    for s in d["sources"]:n(s["id"],"fuente laboratorio",s["title"],url=s["url"],metadata=s)
    for m in d["methods"]:
        n(m["id"],"método docente",m["title"],metadata=m);e("LAB-M03",m["id"],"estudia método",m["sources"])
        for s in m["sources"]:e(m["id"],s,"referencia metodológica",[s])
    for l in d["lots"]:
        n(l["id"],"lote ficticio",l["id"]+" · "+l["preparation"],synthetic=True,metadata=l)
        e(l["id"],l["plant_id"],"taxón de contexto ficticio; no evidencia",[])
        for m in ["LAB-F01","LAB-F02","LAB-F06"]:e(l["id"],m,"ejercicio de cálculo",[])
    for c in d["cases"]:
        n(c["id"],"caso docente",c["title"],synthetic=True);e(c["id"],c["method"],"practica",[])
        if "lot" in c:e(c["id"],c["lot"],"usa lote ficticio",[])
    for c in d["certificates"]:
        n(c["id"],"certificado ficticio",c["title"],synthetic=True);e(c["id"],"LAB-F05","auditoría documental simulada",[])
    for q in d["quality"]:
        i="LAB-Q:"+q["id"];n(i,"control documental",q["label"]);e("LAB-F05",i,"aspecto a documentar",["LAB-S02","LAB-S04"])
    assert len({e["id"] for e in edges})==len(edges)
    assert all(e["source"] in nodes and e["target"] in nodes and set(e["sources"])<=set(nodes) for e in edges)
    return dict(schema_version="0.5.0",kind="Atlas + molecular + seguridad + laboratorio; no causal",nodes=list(nodes.values()),edges=edges)
def build():
    d=load();stats=validate(d);g=graph(d);stats.update(nodes=len(g["nodes"]),edges=len(g["edges"]))
    results=[dict(lot=l["id"],**mass(l)) for l in d["lots"]];engine.save_json(DATA/"lab_results.json",results)
    with (DATA/"lab_results.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    engine.save_json(DATA/"lab_graph.json",g);engine.graphml(g,DATA/"lab_graph.graphml");engine.save_json(DATA/"lab_summary.json",stats)
    payload=json.dumps(dict(data=d,stats=stats,graph=g,plants=[dict(id=p["id"],name=p["name"],taxon=p["taxon"]) for p in engine.load()["plants"]]),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    (ROOT/"lab.html").write_text((ROOT/"assets/lab.template.html").read_text().replace("__DATA__",payload),encoding="utf-8")
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=["build","validate","lots"]);a=p.parse_args()
    o=build() if a.action=="build" else validate(load()) if a.action=="validate" else [dict(lot=l["id"],**mass(l)) for l in load()["lots"]]
    print(json.dumps(o,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
