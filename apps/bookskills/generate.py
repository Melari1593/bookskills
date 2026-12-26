import json, subprocess, re
from pathlib import Path
root = Path(__file__).resolve().parents[2]
def git(*args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()
index_path = root/'skills-index.json'
old = json.loads(index_path.read_text())
categories = {s['id']:s['category'] for s in old['skills']}
tracked_versions = {s['id'] for s in old['skills'] if 'version' in s}
nodes = []
for p in sorted(root.rglob('SKILL.md')):
    rel = p.relative_to(root)
    if '.git' in rel.parts: continue
    name = p.parent.name
    node = dict(id=name,path=rel.as_posix(),category=categories.get(name,'sin-clasificar'))
    # Version tracking is opt-in via the catalog; read the current manifest title.
    if name in tracked_versions:
        match = re.search(r'^# .+ v(\d+\.\d+\.\d+)\s*$', p.read_text(), re.M)
        assert match, f'Missing versioned title: {rel}'
        node['version'] = match.group(1)
    nodes.append(node)
nodes.sort(key=lambda n:n['id'])
assert len({n['id'] for n in nodes}) == len(nodes), 'Duplicate skill IDs'
edges = [dict(source=a['id'],target=b['id'],type='shared-category',status='inferred') for i,a in enumerate(nodes) for b in nodes[i+1:] if a['category']==b['category'] and a['category']!='sin-clasificar']
def write(path,obj):
    (root/path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
write('skills-index.json',dict(version='0.2.0',classification='inferred; not audited',skills=nodes))
write('skills-knowledge-graph.json',dict(nodes=nodes,edges=edges))
print(len(nodes),'skills;',len(edges),'edges')
