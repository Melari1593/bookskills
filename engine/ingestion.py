from pathlib import Path
import json

def ingest(root, size=1800, overlap=250):
    root = Path(root)
    if not 0 <= overlap < size:
        raise ValueError("Invalid chunk size")
    catalog = json.loads((root/'skills-index.json').read_text())
    for skill in catalog['skills']:
        path = root/skill['path']
        text = path.read_text(encoding='utf-8')
        for start in range(0, len(text), size-overlap):
            yield dict(id=skill['id'], path=skill['path'], offset=start,
                       text=text[start:start+size])
            if start+size >= len(text): break
