import argparse,json
from pathlib import Path
from engine.semantic_search import Search
from engine.graph_rag import Retrieval
from engine.literature import search_literature
from .agents import LABS
from .providers import Provider
from .orchestrator import run
from .memory import Store

def main():
    p=argparse.ArgumentParser()
    p.add_argument('question')
    p.add_argument('--lab',choices=LABS,default='mycology')
    p.add_argument('--provider',choices=['none','ollama','openai'],default='none')
    p.add_argument('--literature',action='store_true')
    p.add_argument('--db',default='bookskills-runs.sqlite')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    provider=None if a.provider=='none' else Provider(a.provider)
    report=run(a.question,a.lab,Retrieval(root,Search(root)),provider,search_literature(a.question) if a.literature else None)
    report['run_id']=Store(a.db).save(report)
    text=json.dumps(report,ensure_ascii=False,indent=2)
    if a.output:a.output.write_text(text+'\n',encoding='utf-8')
    else:print(text)
if __name__=='__main__':main()
