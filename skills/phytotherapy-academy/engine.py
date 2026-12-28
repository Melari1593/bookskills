"""Phytotherapy Academy v0.2. Offline standard-library tools."""
import argparse, collections, csv, hashlib, json, re, sys, unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"
def load(path=DATA/"atlas.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def key(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c))
def validate(a):
    assert a["schema_version"]=="0.2.0"
    assert len(a["modules"])==12
    assert [w for m in a["modules"] for w in m["weeks"]]==list(range(1,25))
    src={s["id"] for s in a["sources"]}; assert len(src)==len(a["sources"])
    for s in a["sources"]:
        assert s["url"].startswith("https://") and s["consulted"] and s["kind"]
    ids=set()
    for p in a["plants"]:
        assert p["id"] not in ids; ids.add(p["id"])
        assert all(p[k] for k in ("name","taxon","region","family","habit","organs","exercise","regulatory_status"))
        assert p["taxonomy_sources"] and set(p["taxonomy_sources"]+p["bookskills"])<=src
        assert set(p["modules"])<=set(range(1,13))
        assert p["claims"]
        for c in p["claims"]:
            assert c["id"] not in ids;ids.add(c["id"])
            assert c["kind"] in {"analítica","clínica","preclínica","tradición","seguridad"}
            assert c["level"] in a["levels"]
            assert set(c["sources"])<=src
            assert all(c[k] for k in ("part","preparation","context","statement","limitation"))
            levels={"clínica":{"A","B","U"},"preclínica":{"C"},"analítica":{"N/A"},"tradición":{"U"},"seguridad":{"N/A"}}
            assert c["level"] in levels[c["kind"]]
            assert c["sources"] or (c["kind"]=="clínica" and c["level"]=="U")
    return {"taxa":len(a["plants"]),"claims":sum(len(p["claims"]) for p in a["plants"]),"sources":len(src)}
def graphs(a):
    nodes={};edges=[];curr_nodes={};curr_edges=[]
    def node(i,k,label,**attrs):
        if i not in nodes:nodes[i]={"id":i,"type":k,"label":label,**attrs}
    def edge(s,t,r,refs,**attrs):
        edges.append({"id":f"E{len(edges)+1:04}","source":s,"target":t,"relation":r,"sources":refs,**attrs})
    def term(kind,label):
        return "TERM-"+hashlib.sha256((kind+"|"+label).encode()).hexdigest()[:16]
    def cn(i,k,l):curr_nodes[i]={"id":i,"type":k,"label":l}
    def ce(s,t,r):
        curr_edges.append({"id":f"CE{len(curr_edges)+1:03}","source":s,"target":t,"relation":r})
    for s in a["sources"]:
        if s["kind"]=="apoyo curricular v0.1":cn(s["id"],"recurso curricular",s["title"])
        else:node(s["id"],"fuente",s["title"],url=s["url"],kind=s["kind"])
    for m in a["modules"]:cn(m["id"],"módulo",m["title"])
    for p in a["plants"]:
        node(p["id"],"taxón del atlas",p["taxon"],name=p["name"],family=p["family"],region=p["region"],sources=p["taxonomy_sources"])
        cn(p["id"],"taxón del atlas",p["name"])
        for r in p["taxonomy_sources"]:edge(p["id"],r,"identidad documentada en",p["taxonomy_sources"],scope="contextual")
        for m in p["modules"]:ce(f"M{m:02}",p["id"],"estudia")
        for b in p["bookskills"]:ce(p["id"],b,"lectura de apoyo")
        for c in p["claims"]:
            status="brecha" if not c["sources"] else "documentación"
            node(c["id"],"afirmación",c["statement"],**{k:c[k] for k in ("kind","level","part","preparation","context","limitation","sources")})
            edge(p["id"],c["id"],"ficha registra",c["sources"],scope=status,claim_id=c["id"])
            for k in ("part","preparation","context"):
                i=term(k,c[k]);node(i,k,c[k]);edge(c["id"],i,"delimita "+k,c["sources"],scope=status,claim_id=c["id"])
            for e in c["entities"]:
                i=term(e["kind"],e["label"]);node(i,e["kind"],e["label"]);edge(c["id"],i,"menciona en contexto",c["sources"],scope=status,claim_id=c["id"])
            for r in c["sources"]:edge(c["id"],r,"documentada en",[r],scope=status,claim_id=c["id"])
    g=dict(schema_version="0.2.0",kind="atlas contextual; no causal",nodes=list(nodes.values()),edges=edges)
    cg=dict(schema_version="0.2.0",kind="curricular; no científico",nodes=list(curr_nodes.values()),edges=curr_edges)
    for graph in (g,cg):
        n={x["id"] for x in graph["nodes"]};assert len(n)==len(graph["nodes"])
        assert all(e["source"] in n and e["target"] in n for e in graph["edges"])
    assert all(e["sources"] or e["scope"]=="brecha" for e in edges)
    return g,cg
def save_json(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def graphml(graph,p):
    ns="http://graphml.graphdrawing.org/xmlns";ET.register_namespace("",ns)
    t=lambda name:"{"+ns+"}"+name
    root=ET.Element(t("graphml"))
    for i,target,name in (("n_type","node","type"),("n_label","node","label"),("n_meta","node","metadata"),("e_rel","edge","relation"),("e_meta","edge","metadata")):
        ET.SubElement(root,t("key"),{"id":i,"for":target,"attr.name":name,"attr.type":"string"})
    g=ET.SubElement(root,t("graph"),{"id":"G","edgedefault":"directed"})
    for n in graph["nodes"]:
        el=ET.SubElement(g,t("node"),{"id":n["id"]})
        for k,v in (("n_type",n["type"]),("n_label",n["label"]),("n_meta",json.dumps(n,ensure_ascii=False))):ET.SubElement(el,t("data"),{"key":k}).text=v
    for e in graph["edges"]:
        el=ET.SubElement(g,t("edge"),{"id":e["id"],"source":e["source"],"target":e["target"]})
        for k,v in (("e_rel",e["relation"]),("e_meta",json.dumps(e,ensure_ascii=False))):ET.SubElement(el,t("data"),{"key":k}).text=v
    ET.ElementTree(root).write(p,encoding="utf-8",xml_declaration=True)
def build():
    a=load();summary=validate(a);g,cg=graphs(a)
    for filename,graph in (("graph",g),("curricular_graph",cg)):
        save_json(DATA/(filename+".json"),graph);graphml(graph,DATA/(filename+".graphml"))
    with (DATA/"evidence.csv").open("w",encoding="utf-8-sig",newline="") as f:
        cols=["plant","taxon","id","kind","level","part","preparation","context","statement","limitation","sources"]
        writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader()
        for p in a["plants"]:
            for c in p["claims"]:writer.writerow({"plant":p["name"],"taxon":p["taxon"],**{k:(";".join(c[k]) if k=="sources" else c[k]) for k in cols[2:]}})
    summary.update({"graph_nodes":len(g["nodes"]),"graph_edges":len(g["edges"]),"curricular_nodes":len(cg["nodes"]),"curricular_edges":len(cg["edges"]),"levels":dict(collections.Counter(c["level"] for p in a["plants"] for c in p["claims"]))})
    save_json(DATA/"summary.json",summary)
    template=(ROOT/"assets"/"atlas.template.html").read_text(encoding="utf-8")
    # JSON script literal with HTML tag delimiters escaped.
    payload=json.dumps({"atlas":a,"graph":g,"curricular":cg,"summary":summary},ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    (ROOT/"atlas.html").write_text(template.replace("__DATA_PAYLOAD__",payload),encoding="utf-8")
    return summary
def search(a,q):
    q=key(q)
    return [p for p in a["plants"] if q in key(json.dumps(p,ensure_ascii=False))]
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("validate");sub.add_parser("build");s=sub.add_parser("search");s.add_argument("query")
    f=sub.add_parser("plant");f.add_argument("id")
    t=sub.add_parser("claims");t.add_argument("--level",choices=["A","B","C","D","U","N/A"])
    args=parser.parse_args();a=load();validate(a)
    if args.command=="validate":out=validate(a)
    elif args.command=="build":out=build()
    elif args.command=="search":out=[{"id":p["id"],"name":p["name"],"taxon":p["taxon"]} for p in search(a,args.query)]
    elif args.command=="plant":
        out=next((p for p in a["plants"] if p["id"]==args.id),None)
        if out is None: parser.error("ID no encontrado")
    else:out=[{"plant":p["name"],**c} for p in a["plants"] for c in p["claims"] if not args.level or c["level"]==args.level]
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
