import json, re
from pathlib import Path
root = Path(__file__).resolve().parents[2]
index = json.loads((root/'skills-index.json').read_text())
graph = json.loads((root/'skills-knowledge-graph.json').read_text())
ids = [s['id'] for s in index['skills']]
assert len(ids) == len(set(ids)), 'Duplicate IDs'
for s in index['skills']:
    manifest = root/s['path']
    assert manifest.is_file(), s['path']
    if 'version' in s:
        match = re.search(r'^# .+ v(\d+\.\d+\.\d+)\s*$', manifest.read_text(), re.M)
        assert match and match.group(1) == s['version'], f"Version mismatch: {s['id']}"
assert {n['id'] for n in graph['nodes']} == set(ids)
assert {n['id']: n for n in graph['nodes']} == {s['id']: s for s in index['skills']}, 'Catalog/graph mismatch'
for e in graph['edges']:
    assert e['source'] in ids and e['target'] in ids
print(f'OK: {len(ids)} skills')
