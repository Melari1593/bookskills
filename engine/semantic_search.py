from .ingestion import ingest
from .embeddings import load_model, encode

class Search:
    def __init__(self, root):
        import faiss
        self.docs = list(ingest(root))
        if not self.docs: raise ValueError('Empty catalog')
        self.model = load_model()
        vectors = encode(self.model, [d['id']+' '+d['text'] for d in self.docs])
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def query(self, query, k=8):
        if not query.strip() or k < 1: raise ValueError('Invalid query')
        scores, ids = self.index.search(encode(self.model,[query]), min(k,len(self.docs)))
        return [dict(self.docs[i], score=float(s)) for s,i in zip(scores[0],ids[0]) if i>=0]
