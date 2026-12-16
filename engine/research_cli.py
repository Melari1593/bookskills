import argparse,json
from pathlib import Path
from .semantic_search import Search
from .graph_rag import Retrieval
from .research import plan
from .literature import search_literature

def main():
    p=argparse.ArgumentParser()
    p.add_argument('question')
    p.add_argument('--literature',action='store_true',help='Send query to PubMed and OpenAlex')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    report=plan(a.question,Retrieval(root,Search(root)))
    if a.literature: report['external_search']=search_literature(a.question)
    text=json.dumps(report,ensure_ascii=False,indent=2)
    if a.output:a.output.write_text(text+'\n',encoding='utf-8')
    else:print(text)
if __name__=='__main__':main()
