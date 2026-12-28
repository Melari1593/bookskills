"""Phytotherapy 0.6 — documentary network, not causal pharmacology."""
import argparse,csv,json,hashlib
from pathlib import Path
import engine
ROOT=engine.ROOT;DATA=engine.DATA
MODES=("all","unflagged","explicit_human")
SCOPE="Contexto anotado; sin inferencia causal, clínica ni de sinergia."
def load():return engine.load(DATA/"tradition.json"),engine.load(DATA/"network_snapshot.json"),engine.load(DATA/"molecular_snapshot.json")
def assay_context(a):
    text=a["assay_description"].lower()
    if any(w in text for w in ("sheep","rat liver","mouse liver","porcine")):return "nonhuman_explicit"
    if "human" in text:return "human_explicit_in_description"
    return "not_resolved"
def allowed(a,mode):
    if mode not in MODES:raise ValueError("Filtro desconocido")
    state=assay_context(a)
    return mode=="all" or (not a["data_validity_comment"] and state!="nonhuman_explicit" and (mode!="explicit_human" or state=="human_explicit_in_description"))
def mapped(p):
    if p["status"]!="human_exact":return []
    if p.get("reactome_request",{}).get("status")!="retrieved":return []
    second={x["id"] for x in p.get("reactome_mapped",[])}
    return [x for x in p["pathways"] if x["id"] in second]
def network_data(s,m):
    prots={p["accession"]:p for p in s["proteins"]};rows=[]
    for c in m["compounds"]:
        acts=[]
        for a in c["activities"]:
            ps=[dict(accession=u,genes=prots[u].get("gene_names",[]),name=prots[u].get("name",u),status=prots[u]["status"],mapping_status=prots[u].get("reactome_request",{}).get("status","unavailable"),pathways=mapped(prots[u])) for u in a["target"]["uniprot_accessions"]]
            acts.append(dict(id=a["activity_id"],target=a["target_chembl_id"],target_name=a["target_pref_name"],target_type=a["target"]["type"],context=assay_context(a),description=a["assay_description"],assay=a["assay_chembl_id"],validity=a["data_validity_comment"],value=a["standard_value"],units=a["standard_units"],pmid=a["document"].get("pmid"),proteins=ps,modes=[mode for mode in MODES if allowed(a,mode)]))
        rows.append(dict(cid=c["cid"],label=c["label"],plant_id=c["plant_id"],claim_id=c["claim_id"],activities=acts))
    return rows
def profile(rows,cid,mode):
    if mode not in MODES:raise ValueError("Filtro desconocido")
    c=next((r for r in rows if r["cid"]==cid),None)
    if c is None:raise ValueError("CID no incluido")
    selected=[a for a in c["activities"] if mode in a["modes"]]
    proteins={p["accession"]:p for a in selected for p in a["proteins"]}
    paths={}
    for a in selected:
        for p in a["proteins"]:
            for k in p["pathways"]:
                v=paths.setdefault(k["id"],dict(id=k["id"],name=k["name"],proteins=set(),activities=set()))
                v["proteins"].add(p["accession"]);v["activities"].add(a["id"])
    items=[dict(id=v["id"],name=v["name"],proteins=sorted(v["proteins"]),activities=sorted(v["activities"])) for v in paths.values()]
    items.sort(key=lambda x:x["id"])
    return dict(cid=cid,mode=mode,activities=len(selected),targets=sorted({a["target"] for a in selected}),proteins=sorted(proteins),pathways=items,empty_reason="no hay ensayos recuperados" if not c["activities"] else "sin ensayos que pasan el filtro" if not selected else "sin rutas con doble mapeo" if not items else None)
def compare(rows,a,b,mode):
    x=profile(rows,a,mode);y=profile(rows,b,mode)
    u={p["id"] for p in x["pathways"]};v={p["id"] for p in y["pathways"]}
    # Jaccard undefined for two empty sets: do not report 0 as evidence.
    return dict(a=a,b=b,mode=mode,shared=sorted(u&v),union=len(u|v),jaccard=len(u&v)/len(u|v) if u and v else None,scope=SCOPE)
def validate(t,s,m):
    sources={x["id"] for x in t["sources"]};plants={p["id"] for p in engine.load()["plants"]}
    assert len(sources)==len(t["sources"]) and all(x["url"].startswith("https://") for x in t["sources"])
    for r in t["traditions"]:assert r["plant_id"] in plants and set(r["sources"])<=sources and r["limitation"]
    assert len({i["id"] for i in t["formula"]["ingredients"]})==5
    assert set(t["formula"]["sources"])<=sources
    expect={u for c in m["compounds"] for a in c["activities"] for u in a["target"]["uniprot_accessions"]}
    assert {p["accession"] for p in s["proteins"]}==expect and len(s["proteins"])==len(expect)
    for p in s["proteins"]:
        for r in (p["uniprot_request"],p.get("reactome_request",{})):
            if r.get("status")=="retrieved":assert hashlib.sha256((DATA/"network_raw"/r["file"]).read_bytes()).hexdigest()==r["sha256"]
        if p["status"]=="human_exact":assert p["organism"]=="Homo sapiens"
        assert all(x["id"].startswith("R-HSA-") for x in mapped(p))
    nr=network_data(s,m);pairs={(p["accession"],x["id"]) for p in s["proteins"] for x in mapped(p)}
    return dict(compounds=len(nr),activities=sum(len(c["activities"]) for c in nr),proteins=len(expect),human_exact=sum(p["status"]=="human_exact" for p in s["proteins"]),dual_mapped_proteins=sum(bool(mapped(p)) for p in s["proteins"]),pathways=len({p for _,p in pairs}),protein_pathway_links=len(pairs),traditions=len(t["traditions"]),formula_ingredients=len(t["formula"]["ingredients"]),cases=len(t["cases"]))
def graph(t,s):
    base=engine.load(DATA/"lab_graph.json");n={x["id"]:x for x in base["nodes"]};e=list(base["edges"])
    def node(i,k,label,**meta):
        assert i not in n;n[i]=dict(id=i,type=k,label=label,**meta)
    def edge(a,b,r,sources,scope=SCOPE):
        e.append(dict(id="NE-"+str(len(e)+1),source=a,target=b,relation=r,sources=sources,scope=scope,evidence="N/A contextual; no evalúa eficacia"))
    node("NET-M11","módulo docente","M11: medicina tradicional y etnobotánica")
    for x in t["sources"]:node(x["id"],"fuente red",x["title"],url=x["url"],metadata=x)
    for r in t["traditions"]:
        node(r["id"],"registro tradicional documentado",r["title"],metadata=r)
        edge(r["plant_id"],r["id"],"tradición documentada; no efecto",r["sources"])
        edge("NET-M11",r["id"],"estudia",r["sources"])
        for u in r["sources"]:edge(r["id"],u,"documentada en",[u])
    f=t["formula"];node(f["id"],"fórmula documental",f["title"],metadata={k:v for k,v in f.items() if k!="ingredients"})
    edge("NET-M11",f["id"],"inventario documental",f["sources"])
    for i in f["ingredients"]:
        node(i["id"],"materia médica nominal",i["label"],metadata=i)
        edge(f["id"],i["id"],"ingrediente nominal documentado",f["sources"])
        if i.get("tradition_id"):edge(i["id"],i["tradition_id"],"vínculo nominal, no equivalencia",["NET-S02","NET-S04"])
        for ref in i.get("sources",[]):edge(i["id"],ref,"fuente de precaución, no evaluación de mezcla",[ref])
    for p in s["proteins"]:
        u="UNIPROT:"+p["accession"];a="NET-UP:"+p["accession"];b="NET-RX:"+p["accession"]
        node(a,"fuente UniProtKB",p["accession"]+" · consulta exacta",url=p["uniprot_request"]["url"],metadata=p["uniprot_request"])
        if p.get("reactome_request"):node(b,"fuente mapeo Reactome",p["accession"]+" · mapeo Reactome",url=p["reactome_request"]["url"],metadata=p["reactome_request"])
        edge(u,a,"registro consultado; "+p["status"],[a,"NET-S10"])
        for path in mapped(p):
            i=path["id"]
            if i not in n:node(i,"vía Reactome",path["name"],url="https://reactome.org/content/detail/"+i)
            edge(u,i,"mapeo de proteína a vía (doble fuente)",[a,b,"NET-S11"])
    assert len({x["id"] for x in e})==len(e) and all(x["source"] in n and x["target"] in n and set(x["sources"])<=set(n) for x in e)
    return dict(schema_version="0.6.0",kind="Atlas + molecular + seguridad + laboratorio + red contextual y tradición",nodes=list(n.values()),edges=e)
def build():
    t,s,m=load();stats=validate(t,s,m);rows=network_data(s,m);g=graph(t,s)
    stats.update(nodes=len(g["nodes"]),edges=len(g["edges"]))
    engine.save_json(DATA/"network_graph.json",g);engine.graphml(g,DATA/"network_graph.graphml")
    engine.save_json(DATA/"network_summary.json",stats);engine.save_json(DATA/"network_profiles.json",[profile(rows,c["cid"],mode) for mode in MODES for c in rows])
    with (DATA/"network_paths.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["cid","activity_id","target","assay_context","validity_comment","uniprot","reactome","pathway","scope"])
        for c in rows:
            for a in c["activities"]:
                for p in a["proteins"]:
                    for v in p["pathways"]:w.writerow([c["cid"],a["id"],a["target"],a["context"],a["validity"],p["accession"],v["id"],v["name"],SCOPE])
    payload=json.dumps(dict(tradition=t,stats=stats,rows=rows,proteins=s["proteins"],graph=g,plants=[dict(id=p["id"],name=p["name"]) for p in engine.load()["plants"]]),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    (ROOT/"network.html").write_text((ROOT/"assets/network.template.html").read_text().replace("__DATA__",payload),encoding="utf8")
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=["build","validate","profile","compare"]);p.add_argument("--cid",type=int,default=442793);p.add_argument("--other",type=int,default=5281794);p.add_argument("--mode",choices=MODES,default="all");a=p.parse_args()
    t,s,m=load();rows=network_data(s,m)
    result=build() if a.action=="build" else validate(t,s,m) if a.action=="validate" else profile(rows,a.cid,a.mode) if a.action=="profile" else compare(rows,a.cid,a.other,a.mode)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
