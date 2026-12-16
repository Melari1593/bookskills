import json
from pathlib import Path

def load_graph(path):
    import networkx as nx
    raw = json.loads(Path(path).read_text(encoding='utf-8'))
    g = nx.MultiDiGraph()
    for n in raw.get('nodes', []):
        if 'id' in n:
            g.add_node(str(n['id']), **{k:v for k,v in n.items() if k!='id'})
    for e in raw.get('edges', raw.get('links', [])):
        a,b = str(e.get('source')),str(e.get('target'))
        if a in g and b in g:
            g.add_edge(a,b,**{k:v for k,v in e.items() if k not in ('source','target','key')})
    return g

def concept_matches(g, query, limit=10):
    import re
    tokens=set(re.findall(r'\w+',query.casefold()))
    hits=[]
    for n,attrs in g.nodes(data=True):
        label=str(attrs.get('label',attrs.get('name',n)))
        score=len(tokens & set(re.findall(r'\w+',label.casefold())))
        if score: hits.append((score,n,label))
    return [dict(id=n,label=label,score=s,neighbors=list(g.neighbors(n))[:10]) for s,n,label in sorted(hits,reverse=True)[:limit]]
