import json
from pathlib import Path
root = Path(__file__).resolve().parents[2]
index = json.loads((root/'skills-index.json').read_text())
graph = json.loads((root/'skills-knowledge-graph.json').read_text())
ids = [s['id'] for s in index['skills']]
assert len(ids) == len(set(ids)), 'Duplicate IDs'
for s in index['skills']:
    assert (root/s['path']).is_file(), s['path']
assert {n['id'] for n in graph['nodes']} == set(ids)
for e in graph['edges']:
    assert e['source'] in ids and e['target'] in ids
print(f'OK: {len(ids)} skills')
