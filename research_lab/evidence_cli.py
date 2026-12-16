import argparse,json
from pathlib import Path
from .evidence import classify,risk_of_bias,grade_outcome,screening
from .citations import verify_pmid

def main():
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('--verify-pmid',action='store_true')
    a=p.parse_args()
    data=json.loads(a.input.read_text(encoding='utf-8'))
    studies=[]
    for s in data.get('studies',[]):
        item={'id':s['id'],'stage':classify(s),'bias':risk_of_bias(s)}
        if a.verify_pmid and s.get('pmid'):
            try:item['citation']=verify_pmid(s['pmid'])
            except Exception as exc:item['citation']={'status':'error','type':type(exc).__name__}
        studies.append(item)
    print(json.dumps({'studies':studies,'outcomes':[grade_outcome(o) for o in data.get('outcomes',[])],'screening':screening(data.get('screening',[]))},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
