import re, json, sys
def parse_a(path):
    L=[l.rstrip() for l in open(path,encoding='utf-8')]
    # titles from TOC between line 31 and 181
    toc=[]
    for l in L[30:182]:
        m=re.match(r'\[(.+?)\]\(',l.strip())
        if m: toc.append(m.group(1).strip())
    groups={'MOCKTAILS':[], 'LEMONADES':[], 'SMOOTHIE DRINKS':[]}
    cur=None
    for t in toc:
        if t in groups: cur=t; continue
        if cur and t not in ('CONCLUSION','CONVERSION TABLES'): groups[cur].append(t)
    body=L[431:1966]
    recs=[]
    starts=[]
    for i,l in enumerate(body):
        if l.strip().startswith('SERVINGS'):
            starts.append(i-1)
    for k,s in enumerate(starts):
        e=starts[k+1] if k+1<len(starts) else len(body)
        title=body[s].strip()
        block=[x.strip() for x in body[s:e] if x.strip()]
        txt='\n'.join(block)
        carbs=re.search(r'CARBS\s*:\s*([\d.]+)',txt); kcal=re.search(r'CALORIES\s*:\s*([\d.]+)',txt)
        serv=re.search(r'SERVINGS\s*:\s*([\w\-]+)',txt)
        ing=[]; mode=None
        for x in block:
            if x.startswith('Ingredients'): mode='i'; continue
            if x.startswith('Directions'): mode='d'; continue
            if mode=='i' and x.startswith('-'): ing.append(x[1:].strip())
        recs.append(dict(title=title,carbs=carbs and carbs.group(1),kcal=kcal and kcal.group(1),servings=serv and serv.group(1),ing=ing,text=txt))
    return groups,recs
def parse_b(path):
    L=[l.rstrip() for l in open(path,encoding='utf-8')]
    end=[i for i,l in enumerate(L) if l.startswith('## Équivalences')][0]
    recs=[]; i=0
    heads=[i for i,l in enumerate(L[:end]) if l.startswith('#### ')]
    for k,h in enumerate(heads):
        e=heads[k+1] if k+1<len(heads) else end
        block=[x.strip() for x in L[h:e] if x.strip()]
        recs.append(dict(raw=block))
    return recs
if __name__=='__main__':
    g,ra=parse_a(sys.argv[1]); rb=parse_b(sys.argv[2])
    json.dump(dict(groups=g,a=ra,b=rb),open(sys.argv[3],'w'),ensure_ascii=False,indent=1)
    print({k:len(v) for k,v in g.items()}, len(ra), len(rb))
