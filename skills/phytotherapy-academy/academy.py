"""Self-study engine; latest graded attempt, non-compensable safety and portable progress."""
import argparse,datetime,json,math
import engine
ROOT=engine.ROOT;DATA=engine.DATA
DATE=datetime.date
def load():return engine.load(DATA/"academy.json")
def fresh(track="core"):return dict(schema_version="1.0.0",track=track,weeks={},quizzes={},monographs={},final=None)
def exact(o,keys):
    if not isinstance(o,dict) or set(o)!=set(keys):raise ValueError("Campos incorrectos")
def score(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=100:raise ValueError("Puntaje fuera de 0–100")
    return x
def date(x):
    if not isinstance(x,str):raise ValueError("Fecha inválida")
    try:r=DATE.fromisoformat(x)
    except ValueError:raise ValueError("Fecha inválida")
    if r.isoformat()!=x or not 2000<=r.year<=2099:raise ValueError("Fecha inválida")
    return r
def quiz(d,mid,answers):
    qs=[q for q in d["questions"] if q["module"]==mid]
    if len(qs)!=6 or not isinstance(answers,dict) or set(answers)!={q["id"] for q in qs}:raise ValueError("Se requieren las seis respuestas válidas")
    wrong=[];critical=[]
    for q in qs:
        v=answers[q["id"]]
        if type(v) is not int or not 0<=v<len(q["options"]):raise ValueError("Opción inválida")
        if v!=q["correct"]:
            wrong.append(q["id"])
            if q["critical"]:critical.append(q["id"])
    pct=100*(len(qs)-len(wrong))/len(qs)
    return dict(score=pct,wrong=wrong,safety_misses=critical,passed=pct>=d["threshold"] and not critical)
def review_record(record,rubric):
    exact(record,["scores","safety","date"]);exact(record["scores"],[r["id"] for r in rubric])
    if type(record["safety"]) is not bool:raise ValueError("Revisión de seguridad inválida")
    date(record["date"])
    v=sum(score(record["scores"][r["id"]])*r["weight"]/100 for r in rubric)
    return dict(score=v,safety_ok=record["safety"] and record["scores"]["safety"]>=80,passed=v>=80 and record["safety"] and record["scores"]["safety"]>=80)
def validate_state(d,p):
    exact(p,["schema_version","track","weeks","quizzes","monographs","final"])
    if p["schema_version"]!="1.0.0" or p["track"] not in [t["id"] for t in d["tracks"]]:raise ValueError("Versión o ruta desconocida")
    for k in ["weeks","quizzes","monographs"]:
        if not isinstance(p[k],dict):raise ValueError("Registro inválido")
    wm={w["id"]:w for w in d["weeks"]}
    for key,r in p["weeks"].items():
        if key not in wm:raise ValueError("Semana desconocida")
        exact(r,["score","safety","date"]);score(r["score"]);date(r["date"])
        if type(r["safety"]) is not bool:raise ValueError("Seguridad inválida")
    mm={m["id"] for m in d["modules"]}
    for key,r in p["quizzes"].items():
        if key not in mm:raise ValueError("Módulo desconocido")
        exact(r,["answers","attempts","date"]);quiz(d,key,r["answers"]);date(r["date"])
        if type(r["attempts"]) is not int or not 1<=r["attempts"]<=100000:raise ValueError("Número de intentos inválido")
    for key,r in p["monographs"].items():
        if key not in ["MON01","MON02","MON03"]:raise ValueError("Monografía desconocida")
        review_record(r,d["rubric"])
    if p["final"] is not None:review_record(p["final"],d["final_rubric"])
    return p
def week_ok(d,p,w):
    r=p["weeks"].get(w["id"]);return bool(r and r["score"]>=d["threshold"] and (not w["critical"] or r["safety"]))
def status(d,p,today):
    validate_state(d,p);today=date(today)
    complete=[];states=[];next_step=None;reviews=[]
    for m in d["modules"]:
        mid=m["id"];qs=p["quizzes"].get(mid);q=quiz(d,mid,qs["answers"]) if qs else None
        weeks=[w for w in d["weeks"] if w["module"]==mid];missing=[w["id"] for w in weeks if not week_ok(d,p,w)]
        prereq=all(i in complete for i in m["prerequisites"]);mastered=prereq and not missing and q is not None and q["passed"]
        if mastered:
            complete.append(mid);due=date(qs["date"])+datetime.timedelta(days=d["review_days"])
            if due<=today:reviews.append(dict(module=mid,due=due.isoformat()))
        states.append(dict(module=mid,mastered=mastered,prerequisites_met=prereq,missing_weeks=missing,quiz=q))
        if not mastered and next_step is None:
            if missing:next_step=dict(kind="week",id=missing[0],reason="Revisar práctica y criterio de seguridad",module=mid)
            elif q is None:next_step=dict(kind="quiz",id=mid,reason="Resolver minievaluación",module=mid)
            else:next_step=dict(kind="remediation",id=mid,reason="Revisar las preguntas incorrectas y repetir",module=mid,wrong=q["wrong"])
    mono={k:review_record(v,d["rubric"]) for k,v in p["monographs"].items()}
    final=review_record(p["final"],d["final_rubric"]) if p["final"] else None
    if next_step is None:
        for k in ["MON01","MON02","MON03"]:
            if not mono.get(k,{}).get("passed"):
                next_step=dict(kind="monograph",id=k,reason="Autoevaluar monografía y seguridad");break
    if next_step is None and not (final and final["passed"]):next_step=dict(kind="final",id="FINAL",reason="Autoevaluar proyecto y seguridad")
    quizzes=[quiz(d,k,v["answers"])["score"] for k,v in p["quizzes"].items()]
    practices=[r["score"] for r in p["weeks"].values()]
    def avg_if(values,n):return sum(values)/n if len(values)==n else None
    comps=dict(quiz=avg_if(quizzes,12),practice=avg_if(practices,24),monograph=avg_if([r["score"] for r in mono.values()],3),final=final["score"] if final else None)
    weighted=sum(comps[k]*v/100 for k,v in d["components"].items()) if all(v is not None for v in comps.values()) else None
    mastered=bool(len(complete)==12 and len(mono)==3 and all(r["passed"] for r in mono.values()) and final and final["passed"] and weighted is not None and weighted>=80)
    if next_step is None:next_step=dict(kind="review" if reviews else "complete",id=reviews[0]["module"] if reviews else "ACADEMY",reason="Repaso espaciado sugerido" if reviews else "Portafolio autoevaluado completo")
    return dict(complete_modules=len(complete),complete_weeks=sum(week_ok(d,p,w) for w in d["weeks"]),modules=states,next=next_step,reviews=reviews,components=comps,weighted_score=weighted,mastered=mastered)
def validate(d):
    assert [w["week"] for w in d["weeks"]]==list(range(1,25))
    assert len(d["modules"])==12 and sum(w["hours"] for w in d["weeks"])==96
    assert len(d["questions"])==72 and len({q["id"] for q in d["questions"]})==72
    refs={r["id"] for r in d["resources"]};assert len(refs)==len(d["resources"])
    for w in d["weeks"]:assert set(w["resources"])<=refs and (ROOT/w["lab"]).is_file()
    for q in d["questions"]:assert len(q["options"])==4 and len(set(q["options"]))==4 and 0<=q["correct"]<4 and set(q["resources"])<=refs and q["explanation"]
    for m in d["modules"]:
        assert len([q for q in d["questions"] if q["module"]==m["id"]])==6
        for w in m["weeks"]:assert len([q for q in d["questions"] if q["week"]==w])==3
    assert sum(d["components"].values())==100 and sum(r["weight"] for r in d["rubric"])==100 and sum(r["weight"] for r in d["final_rubric"])==100
    return dict(modules=12,weeks=24,hours=96,questions=72,critical_questions=sum(q["critical"] for q in d["questions"]),tracks=len(d["tracks"]))
def graph(d):
    b=engine.load(DATA/"discovery_graph.json");n={x["id"]:x for x in b["nodes"]};e=list(b["edges"])
    def node(i,k,l,**kw):assert i not in n;n[i]=dict(id=i,type=k,label=l,**kw)
    def edge(a,b,r):e.append(dict(id="AE-"+str(len(e)+1),source=a,target=b,relation=r,sources=[],scope="curricular; no evidencia científica ni dato de estudiante"))
    node("ACADEMY","curso","Phytotherapy Academy v1.0")
    for m in d["modules"]:
        i="ACA-"+m["id"];node(i,"módulo curricular",m["title"]);edge("ACADEMY",i,"contiene módulo")
        for pre in m["prerequisites"]:edge("ACA-"+pre,i,"prerrequisito curricular")
    for w in d["weeks"]:
        i="ACA-"+w["id"];node(i,"semana curricular",w["title"]);edge("ACA-"+w["module"],i,"incluye semana")
    for q in d["questions"]:
        i="ACA-"+q["id"];node(i,"pregunta formativa",q["id"],critical=q["critical"]);edge("ACA-W"+f'{q["week"]:02}',i,"evalúa semana")
    for t in d["tracks"]:
        i="ACA-TRACK:"+t["id"];node(i,"ruta curricular de énfasis",t["label"]);edge("ACADEMY",i,"opción de énfasis")
        for m in t["modules"]:edge(i,"ACA-"+m,"prioriza repaso opcional")
    assert len({x["id"] for x in e})==len(e) and all(x["source"] in n and x["target"] in n and set(x["sources"])<=set(n) for x in e)
    return dict(schema_version="1.0.0",kind="Grafo integrado científico y capa curricular explícitamente distinta",nodes=list(n.values()),edges=e)
def build():
    d=load();stats=validate(d);g=graph(d);stats.update(nodes=len(g["nodes"]),edges=len(g["edges"]))
    engine.save_json(DATA/"academy_graph.json",g);engine.graphml(g,DATA/"academy_graph.graphml");engine.save_json(DATA/"academy_summary.json",stats);engine.save_json(DATA/"progress_template.json",fresh())
    payload=json.dumps(dict(data=d,stats=stats,graph=g),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    (ROOT/"academy.html").write_text((ROOT/"assets/academy.template.html").read_text().replace("__DATA__",payload),encoding="utf8")
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=["build","validate","status"]);p.add_argument("--progress",default=str(DATA/"progress_template.json"));p.add_argument("--today",default=DATE.today().isoformat());a=p.parse_args()
    out=build() if a.action=="build" else validate(load()) if a.action=="validate" else status(load(),engine.load(a.progress),a.today)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
