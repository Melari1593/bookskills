#!/usr/bin/env python3
"""Deterministic local course bookkeeping; no network or automatic scientific grading."""
import argparse
import csv
import datetime as dt
import json
import math
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET

REF = Path(__file__).resolve().parents[1] / "references"
def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def write(path, data, overwrite=False):
    p = Path(path)
    if p.exists() and not overwrite:
        raise ValueError(f"Ya existe: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=p.parent, delete=False) as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
        temp = Path(f.name)
    temp.replace(p)
def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))
def check(condition, message):
    if not condition:
        raise ValueError(message)
def date(s=None):
    return dt.date.fromisoformat(s) if s else dt.date.today()
CONFIG = read(REF/"config.json")
CURRICULUM = read(REF/"curriculum.json")
PROJECTS = read(REF/"projects.json")["projects"]
MODULES = CURRICULUM["modules"]
WEEKS = {x["week"]: dict(x, module=m["id"], competence=m["competency_id"]) for m in MODULES for x in m["weeks"]}
ASSESS = CONFIG["assessment"]
def validate():
    check(len(MODULES)==18 and len(WEEKS)==48 and sorted(WEEKS)==list(range(1,49)), "Currículo incompleto")
    seen=set()
    check(len({m["competency_id"] for m in MODULES})==18,"Competencias duplicadas")
    for m in MODULES:
        check(m["id"] not in seen and set(m["prerequisites"])<=seen,"Módulo duplicado o prerrequisito no secuencial")
        seen.add(m["id"])
        check(all(8<=w["hours"]<=10 and w["artifact"] and w["objective"] for w in m["weeks"]),"Semana inválida")
    check(sum(ASSESS["weights"].values())==100 and sum(CONFIG["time_allocation_percent"].values())==100,"Pesos inválidos")
    check(len(PROJECTS)==10 and len({p["id"] for p in PROJECTS})==10,"Proyectos duplicados")
    check(all(set(p["prerequisite_modules"])<=seen for p in PROJECTS),"Prerrequisito proyecto inexistente")
    check({q["module"] for q in read(REF/"diagnostic.json")["questions"]}==seen,"Diagnóstico incompleto")
    graph=seed_graph()
    validate_graph(graph)
    return {"modules":len(MODULES),"weeks":len(WEEKS),"hours":sum(w["hours"] for w in WEEKS.values()),"projects":len(PROJECTS),"nodes":len(graph["nodes"]),"edges":len(graph["edges"]),"result":"ok"}

def init_state(track):
    return {"version":"0.1.0","track":track,"attempts":[],"reviews":[]}
def state(path):
    s=read(path)
    check(s.get("version")=="0.1.0" and s.get("track") in CONFIG["tracks"] and isinstance(s.get("attempts"),list) and isinstance(s.get("reviews"),list),"Estado incompatible")
    return s
def mastered(s):
    return {a["week"] for a in s["attempts"] if a["mastered"]}
def next_week(s):
    done=mastered(s)
    pending=next((i for i in sorted(WEEKS) if i not in done),None)
    module_progress={m["id"]:{"mastered":sum(w["week"] in done for w in m["weeks"]),"total":len(m["weeks"])} for m in MODULES}
    return {"weeks_mastered":len(done),"weeks_total":len(WEEKS),"module_progress":module_progress,"next":WEEKS[pending] if pending else None,"note":"Revisión final de proyecto y módulo por tutor; no certificación automática."}
def record(s, week, quiz, practice, reasoning, safety, artifact, today):
    check(week in WEEKS,"Semana fuera del currículo")
    check(week not in mastered(s),"Semana ya dominada; usar review para repasar")
    check(all(i in mastered(s) for i in range(1,week)), "Prerrequisitos semanales pendientes")
    values={"quiz":quiz,"practice":practice,"reasoning":reasoning}
    check(all(math.isfinite(x) and 0<=x<=100 for x in values.values()),"Puntajes deben ser finitos y estar entre 0 y 100")
    check(bool(artifact.strip()),"Se requiere identificar un artefacto revisado")
    score=sum(values[k]*v for k,v in ASSESS["weights"].items())/100
    passed=score>=ASSESS["mastery_threshold"] and min(values.values())>=ASSESS["minimum_component"] and safety=="pass"
    attempt={"week":week,"date":today.isoformat(),**values,"weighted_score":round(score,2),"safety":safety,"artifact":artifact,"mastered":passed}
    s["attempts"].append(attempt)
    if passed:
        for n in ASSESS["review_days"]:
            s["reviews"].append({"week":week,"due":(today+dt.timedelta(days=n)).isoformat(),"completed":None})
    return attempt
def review(s,today):
    return [x for x in s["reviews"] if not x["completed"] and x["due"]<=today.isoformat()]
def complete_review(s,week,due,today):
    found=[x for x in s["reviews"] if x["week"]==week and x["due"]==due and not x["completed"]]
    check(len(found)==1,"Repaso no encontrado o ya completado")
    check(date(due)<=today,"No completar un repaso antes de vencimiento")
    found[0]["completed"]=today.isoformat()
    return found[0]
def seed_graph():
    nodes=[]; edges=[]
    def node(i,t,l): nodes.append({"id":i,"type":t,"label":l})
    def edge(s,t,r): edges.append({"source":s,"target":t,"relation":r,"kind":"pedagogical","evidence":"NA","source_ref":"references/curriculum.json","status":"curricular","context":"Currículo v0.1","rationale":"Relación de aprendizaje, no evidencia biológica."})
    for m in MODULES:
        node(m["id"],"module",m["title"]); node(m["competency_id"],"competency",m["competency"])
        edge(m["id"],m["competency_id"],"develops")
        for p in m["prerequisites"]: edge(p,m["id"],"prerequisite_for")
        for w in m["weeks"]:
            i=f"W{w['week']:02d}"; node(i,"week",w["topic"]); edge(m["id"],i,"contains")
            c=f"T{w['week']:02d}"; node(c,"concept",w["topic"]); edge(i,c,"covers")
    for p in PROJECTS:
        node(p["id"],"project",p["title"])
        for m in p["prerequisite_modules"]: edge(m,p["id"],"prepares_for")
    return {"schema_version":"1.0","nodes":nodes,"edges":edges}
NODE_TYPES=set("module week competency concept project gene protein metabolite organism pathway biophysical_property biomaterial technique disease application publication hypothesis".split())
def edge_key(e):
    return (e["source"],e["target"],e["relation"],e["kind"],e["source_ref"],e["context"])
def validate_graph(g, allow_external=False):
    check(g.get("schema_version")=="1.0","Versión de grafo incompatible")
    ids=set()
    for n in g["nodes"]:
        check(isinstance(n.get("id"),str) and bool(n["id"].strip()) and n["id"] not in ids and n.get("type") in NODE_TYPES and isinstance(n.get("label"),str) and bool(n["label"].strip()),"Nodo inválido o duplicado")
        ids.add(n["id"])
    edgeids=set()
    for e in g["edges"]:
        for k in ("source","target","relation","kind","evidence","source_ref","status","context","rationale"):
            check(isinstance(e.get(k),str) and bool(e[k].strip()),f"Arista sin {k}")
        check(allow_external or {e["source"],e["target"]}<=ids,"Arista huérfana")
        check(edge_key(e) not in edgeids,"Arista duplicada"); edgeids.add(edge_key(e))
        kind,ev,status=e["kind"],e["evidence"],e["status"]
        if kind=="pedagogical": check(ev=="NA" and status=="curricular","Evidencia pedagógica inválida")
        elif kind=="hypothesis": check(ev in ("D","U") and status=="pending","Hipótesis marcada como verificada")
        elif kind=="empirical":
            check((ev in ("A","B","C") and status=="verified" and bool(re.match(r"^(doi:10\.\d{4,9}/\S+|PMID:\d+|https://\S+)$",e["source_ref"],re.I))) or (ev=="U" and status=="pending"),"Evidencia empírica sin estado o referencia válida")
        else: raise ValueError("Tipo de arista desconocido")
    return True
def merge(base,addition):
    validate_graph(base)
    validate_graph(addition,allow_external=True)
    nodes={n["id"]:n for n in base["nodes"]}
    edges={edge_key(e):e for e in base["edges"]}
    for n in addition["nodes"]:
        check(n["id"] not in nodes or nodes[n["id"]]==n,"Colisión de nodo")
        nodes[n["id"]]=n
    for e in addition["edges"]:
        k=edge_key(e)
        check(k not in edges or edges[k]==e,"Colisión de arista: conservar revisión en registro nuevo")
        edges[k]=e
    g={"schema_version":"1.0","nodes":list(nodes.values()),"edges":list(edges.values())}
    validate_graph(g)
    return g
def export(g,out):
    validate_graph(g)
    out=Path(out)
    names=["graph.json","nodes.csv","edges.csv","graph.graphml","graph.mmd"]
    check(not any((out/n).exists() for n in names),"Destino contiene exportaciones: usar carpeta nueva")
    out.mkdir(parents=True,exist_ok=True)
    write(out/"graph.json",g)
    nkeys=["id","type","label"]
    ekeys=["source","target","relation","kind","evidence","source_ref","status","context","rationale"]
    for name,keys,items in [("nodes.csv",nkeys,g["nodes"]),("edges.csv",ekeys,g["edges"])]:
        with (out/name).open("w",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore"); writer.writeheader(); writer.writerows(items)
    ns="http://graphml.graphdrawing.org/xmlns"
    root=ET.Element("graphml",xmlns=ns)
    for prefix,scope,keys in [("n","node",nkeys[1:]),("e","edge",ekeys[2:])]:
        for k in keys: ET.SubElement(root,"key",{"id":prefix+k,"for":scope,"attr.name":k,"attr.type":"string"})
    graph=ET.SubElement(root,"graph",id="academy",edgedefault="directed")
    id_map={n["id"]:f"n{i}" for i,n in enumerate(g["nodes"])}
    # Preserve original stable IDs as node IDs in GraphML.
    for n in g["nodes"]:
        el=ET.SubElement(graph,"node",id=n["id"])
        for k in nkeys[1:]: ET.SubElement(el,"data",key="n"+k).text=n[k]
    for i,e in enumerate(g["edges"]):
        el=ET.SubElement(graph,"edge",id=f"e{i}",source=e["source"],target=e["target"])
        for k in ekeys[2:]: ET.SubElement(el,"data",key="e"+k).text=e[k]
    ET.ElementTree(root).write(out/"graph.graphml",encoding="utf-8",xml_declaration=True)
    def safe(s): return re.sub(r'["|<>\[\]{}\r\n]'," ",s)
    lines=["flowchart LR"]
    lines.extend(f'  {id_map[n["id"]]}["{safe(n["label"])}"]' for n in g["nodes"])
    lines.extend(f'  {id_map[e["source"]]} -->|{safe(e["relation"])}| {id_map[e["target"]]}' for e in g["edges"])
    (out/"graph.mmd").write_text("\n".join(lines)+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("validate")
    p=sub.add_parser("init"); p.add_argument("--state",required=True); p.add_argument("--track",choices=CONFIG["tracks"],default=CONFIG["tracks"][0])
    for name in ["next","review","record","complete-review"]:
        p=sub.add_parser(name); p.add_argument("--state",required=True)
        if name!="next": p.add_argument("--date",help="YYYY-MM-DD")
        if name in ("record","complete-review"): p.add_argument("--week",type=int,required=True)
        if name=="record":
            for k in ASSESS["weights"]: p.add_argument("--"+k,type=float,required=True)
            p.add_argument("--safety",choices=["pass","fail"],required=True); p.add_argument("--artifact",required=True)
        if name=="complete-review": p.add_argument("--due",required=True)
    p=sub.add_parser("graph"); p.add_argument("--out",required=True)
    p=sub.add_parser("merge-graph"); p.add_argument("--base",required=True); p.add_argument("--addition",required=True); p.add_argument("--out",required=True)
    a=parser.parse_args()
    if a.cmd=="validate": emit(validate())
    elif a.cmd=="init": write(a.state,init_state(a.track)); emit(next_week(state(a.state)))
    elif a.cmd=="graph": export(seed_graph(),a.out); emit({"exported":a.out})
    elif a.cmd=="merge-graph": export(merge(read(a.base),read(a.addition)),a.out); emit({"exported":a.out})
    else:
        s=state(a.state)
        if a.cmd=="next": emit(next_week(s))
        elif a.cmd=="review": emit(review(s,date(a.date)))
        elif a.cmd=="record":
            result=record(s,a.week,a.quiz,a.practice,a.reasoning,a.safety,a.artifact,date(a.date))
            write(a.state,s,overwrite=True); emit(result)
        elif a.cmd=="complete-review":
            result=complete_review(s,a.week,a.due,date(a.date))
            write(a.state,s,overwrite=True); emit(result)
if __name__=="__main__":
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print(f"Error: {exc}",file=sys.stderr); sys.exit(1)
