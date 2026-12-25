"""Deterministic quiz selection; public form excludes keys and feedback."""
import argparse,json,random,sys
from pathlib import Path
import academy
BANK=academy.read(academy.REF/'question-bank.json')['questions']
BY_ID={x['id']:x for x in BANK}
def validate():
    assert len(BY_ID)==len(BANK)==180
    for m in academy.MODULES:
        assert sum(q['module']==m['id'] for q in BANK)==10
    for q in BANK:
        assert set(q['options'])=={'A','B','C'} and q['answer'] in q['options']
        assert len(set(q['options'].values()))==3 and q['stem'] and q['feedback']
    return len(BANK)
def create(module,count,seed):
    choices=[q for q in BANK if q['module']==module]
    academy.check(1<=count<=len(choices),'Cantidad fuera del banco del módulo')
    qs=random.Random(seed).sample(choices,count)
    return {'version':'0.2.0','module':module,'questions':[{k:q[k] for k in ('id','stem','options')} for q in qs]}
def grade(form,answers):
    academy.check(form.get('version')=='0.2.0','Versión de cuestionario incompatible')
    qs=form['questions']; ids=[q['id'] for q in qs]
    academy.check(bool(ids) and len(ids)==len(set(ids)),'Formulario vacío o IDs repetidos')
    academy.check(set(answers)==set(ids),'Responder todos los ítems y no incluir IDs extra')
    details=[]
    for q in qs:
        b=BY_ID[q['id']]
        academy.check(b['module']==form['module'] and q['stem']==b['stem'] and q['options']==b['options'],'Formulario alterado')
        a=answers[q['id']]
        academy.check(a in b['options'],'Opción inválida')
        details.append({'id':q['id'],'selected':a,'correct':a==b['answer'],'answer':b['answer'],'feedback':b['feedback']})
    correct=sum(d['correct'] for d in details)
    return {'correct':correct,'total':len(qs),'quiz_percent':round(100*correct/len(qs),2),'items':details,'note':'Puntaje de quiz; no certifica dominio. Registrar práctica, razonamiento y seguridad por separado.'}
def main():
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='cmd',required=True)
    s.add_parser('validate')
    q=s.add_parser('create'); q.add_argument('--module',required=True); q.add_argument('--count',type=int,default=10); q.add_argument('--seed',type=int,default=42);q.add_argument('--out',required=True)
    q=s.add_parser('grade');q.add_argument('--quiz',required=True);q.add_argument('--answers',required=True)
    a=p.parse_args()
    if a.cmd=='validate':academy.emit({'questions':validate()})
    elif a.cmd=='create':academy.write(a.out,create(a.module,a.count,a.seed));academy.emit({'saved':a.out})
    else:academy.emit(grade(academy.read(a.quiz),academy.read(a.answers)['answers']))
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,TypeError,AssertionError) as e: print(f'Error: {e}',file=sys.stderr);sys.exit(1)
