"""Query the local scientific graph using Python 3 standard library."""
import argparse
import json
from pathlib import Path
from collections import deque

GRAPH = Path(__file__).resolve().parents[1] / "graphs" / "biophysics-knowledge-graph.json"

def load():
    return json.loads(GRAPH.read_text(encoding="utf-8"))

def validate(g):
    ids = {n["id"] for n in g["nodes"]}
    if len(ids) != len(g["nodes"]):
        raise ValueError("Duplicate node IDs")
    for e in g["edges"]:
        if e["source"] not in ids or e["target"] not in ids:
            raise ValueError("Dangling edge")
        if e["evidence"]["reference"] not in g["references"]:
            raise ValueError("Unknown reference")
    return {"nodes": len(ids), "edges": len(g["edges"])}

def neighbors(g, node):
    return [e for e in g["edges"] if node in (e["source"], e["target"])]

def path(g, start, end):
    ids = {n["id"] for n in g["nodes"]}
    if start not in ids or end not in ids:
        raise ValueError("Unknown node")
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        node, route = queue.popleft()
        if node == end:
            return route
        for e in g["edges"]:
            if e["source"] == node and e["target"] not in seen:
                seen.add(e["target"])
                queue.append((e["target"], route + [e]))
    return None

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["validate", "neighbors", "path", "gaps", "search"])
    p.add_argument("terms", nargs="*")
    a = p.parse_args()
    g = load()
    validate(g)
    expected = {"validate":0,"neighbors":1,"path":2,"gaps":0,"search":1}
    if len(a.terms) != expected[a.mode]:
        p.error("Incorrect number of arguments")
    if a.mode == "validate":
        result = validate(g)
    elif a.mode == "neighbors":
        if a.terms[0] not in {n["id"] for n in g["nodes"]}:
            p.error("Unknown node")
        result = neighbors(g, a.terms[0])
    elif a.mode == "path":
        result = path(g, *a.terms)
    elif a.mode == "gaps":
        result = [e for e in g["edges"] if e["status"] == "hypothesis" or e["evidence"]["verification"] != "verified"]
    else:
        result = [n for n in g["nodes"] if a.terms[0].casefold() in (n["id"]+" "+n["label"]).casefold()]
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
