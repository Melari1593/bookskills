from pathlib import Path
from .graphify_adapter import load_graph, concept_matches

class Retrieval:
    def __init__(self, root, search):
        self.root=Path(root)
        self.search=search
        self.graph=load_graph(self.root/'skills-knowledge-graph.json')

    def query(self, question, k=8):
        evidence=self.search.query(question,k)
        related=[]
        for hit in evidence:
            n=hit['id']
            if n not in self.graph: continue
            for neighbor in set(self.graph.successors(n)) | set(self.graph.predecessors(n)):
                related.append(dict(seed=n,related=neighbor,status='inferred thematic relation'))
        concepts=[]
        path=self.root/'Graphify/graph.json'
        if path.exists():
            concepts=concept_matches(load_graph(path),question)
        return dict(question=question,evidence=evidence,related=related,graphify_concepts=concepts,
                    caveat='Retrieval only; verify source passages and inferred relationships.')
