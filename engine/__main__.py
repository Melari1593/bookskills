import argparse,json
from pathlib import Path
from .semantic_search import Search
from .graph_rag import Retrieval
p=argparse.ArgumentParser()
p.add_argument('question')
p.add_argument('--k',type=int,default=8)
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
print(json.dumps(Retrieval(root,Search(root)).query(a.question,a.k),ensure_ascii=False,indent=2))
