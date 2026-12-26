"""Execute the bundled, reviewed standard-library notebooks; not a sandbox."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(path): return json.loads(path.read_text(encoding="utf-8"))
LABS={l['id']:l for l in load(ROOT/'references/lab-manifest.json')['labs']}
def run(lab_id,out):
    if lab_id not in LABS: raise ValueError("ID de laboratorio desconocido")
    path=ROOT/LABS[lab_id]['notebook']
    nb=load(path)
    target=Path(out)/(path.stem+'-executed.ipynb')
    if target.exists(): raise FileExistsError(target)
    cells=[c for c in nb['cells'] if c['cell_type']=='code']
    # Each notebook has one self-contained cell. Restrict this runner to that format.
    if len(cells)!=1: raise ValueError("Notebook local incompatible: se espera una celda autocontenida")
    source=''.join(cells[0]['source'])
    with tempfile.TemporaryDirectory() as d:
        p=subprocess.run([sys.executable,'-I','-c',source,str(ROOT)],cwd=d,timeout=30,capture_output=True,text=True)
    if p.returncode: raise RuntimeError(f'{lab_id}: {p.stderr}')
    cell=cells[0];cell['execution_count']=1;cell['outputs']=[{'output_type':'stream','name':'stdout','text':p.stdout.splitlines(keepends=True)}]
    if p.stderr: cell['outputs'].append({'output_type':'stream','name':'stderr','text':p.stderr.splitlines(keepends=True)})
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('x',encoding='utf-8') as f: json.dump(nb,f,ensure_ascii=False,indent=2)
    return {'id':lab_id,'status':'passed','notebook':str(target),'stdout':p.stdout}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('list')
    p=sub.add_parser('run');p.add_argument('--id',required=True,choices=LABS);p.add_argument('--out',required=True)
    p=sub.add_parser('run-all');p.add_argument('--out',required=True)
    a=parser.parse_args()
    result=list(LABS.values()) if a.cmd=='list' else run(a.id,a.out) if a.cmd=='run' else [run(x,a.out) for x in LABS]
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,RuntimeError,subprocess.TimeoutExpired) as e: print(f'Error: {e}',file=sys.stderr);sys.exit(1)
