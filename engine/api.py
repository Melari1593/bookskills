from pathlib import Path
from functools import lru_cache
from fastapi import FastAPI, Query
from .semantic_search import Search
from .graph_rag import Retrieval
from .skill_recommender import recommend
from .research import plan
from .literature import search_literature

app=FastAPI(title='Bookskills Knowledge Engine',version='0.4.0')
@lru_cache(maxsize=1)
def engine():
    root=Path(__file__).resolve().parents[1]
    return Retrieval(root,Search(root))
@app.get('/health')
def health():
    return {'status':'ok','version':'0.4.0'}
@app.get('/search')
def search(q:str=Query(min_length=1),k:int=Query(8,ge=1,le=50)):
    return engine().query(q,k)
@app.get('/recommend')
def recommendations(q:str=Query(min_length=1)):
    return recommend(engine().search.query(q,20))
@app.get('/research')
def research(q:str=Query(min_length=1),literature:bool=False):
    report=plan(q,engine())
    if literature:report['external_search']=search_literature(q)
    return report
