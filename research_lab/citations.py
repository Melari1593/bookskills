import re
from engine.literature import get_json

def verify_pmid(pmid):
    pmid=str(pmid)
    if not re.fullmatch(r'[0-9]+',pmid):raise ValueError('Invalid PMID')
    data=get_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi',{'db':'pubmed','id':pmid,'retmode':'json'}).get('result',{})
    record=data.get(pmid,{})
    if not record.get('title'):return {'status':'not_found','pmid':pmid}
    return {'status':'metadata_found','pmid':pmid,'title':record['title'],'date':record.get('pubdate'),'journal':record.get('fulljournalname'),'note':'Metadata match does not verify a scientific claim.'}

def audit_source_ids(text,allowed):
    ids=set(re.findall(r'\b[LP]\d+\b',text))
    return {'referenced':sorted(ids),'unknown':sorted(ids-set(allowed)),'note':'Checks identifier existence, not entailment or citation completeness.'}
