"""Public bibliographic metadata, opt-in network requests."""
import json
from urllib.parse import urlencode
from urllib.request import Request,urlopen

def get_json(url,params):
    req=Request(url+'?'+urlencode(params),headers={'User-Agent':'BookskillsResearch/0.4'})
    with urlopen(req,timeout=25) as response:
        return json.load(response)

def pubmed(query,limit=10):
    base='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
    ids=get_json(base+'esearch.fcgi',{'db':'pubmed','term':query,'retmode':'json','retmax':limit})['esearchresult']['idlist']
    if not ids:return []
    data=get_json(base+'esummary.fcgi',{'db':'pubmed','id':','.join(ids),'retmode':'json'})['result']
    return [{'source':'PubMed','id':i,'title':data[i].get('title'),'date':data[i].get('pubdate'),'journal':data[i].get('fulljournalname'),'url':'https://pubmed.ncbi.nlm.nih.gov/'+i+'/', 'evidence_grade':'not appraised'} for i in ids]

def openalex(query,limit=10):
    data=get_json('https://api.openalex.org/works',{'search':query,'per-page':limit})
    return [{'source':'OpenAlex','id':w['id'],'title':w.get('display_name'),'date':w.get('publication_date'),'doi':w.get('doi'),'url':w.get('doi') or w['id'],'evidence_grade':'not appraised'} for w in data['results']]

def search_literature(query,limit=10):
    results=[]; errors=[]
    for fn in (pubmed,openalex):
        try: results.extend(fn(query,limit))
        except Exception as exc: errors.append({'source':fn.__name__,'error':str(exc)})
    return {'records':results,'errors':errors}
