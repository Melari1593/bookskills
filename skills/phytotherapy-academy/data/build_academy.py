"""Generate adaptive learning assets from exact existing curriculum and curated question bank."""
import json,re,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent
atlas=json.loads((P/'atlas.json').read_text())
curr=(ROOT/'curriculum-v0.1.md').read_text()
week_blocks=re.findall(r"\*\*Semana (\d+) — ([^\n]+)\*\*\n(.*?)(?=\n\*\*Semana |\n### Módulo |\n## 5\.)",curr,re.S)
refs=[
["BS01","BS02","K06","E01"],["BS01","BS03","K01","K05","K05b"],["BS01","BS07","P01","DISC-S01"],["DISC-S01","NET-S10","NET-S11"],["LAB-S01","LAB-S02"],["LAB-S03","LAB-S04","LAB-S06"],["N01","P07","ACA-S01"],["N03","ACA-S02","ACA-S03"],["N01","E01","P07"],["BS07","P01","P03"],["BS01","BS02","ACA-S01"],["NET-S11","BS07"],["N03","P09","P03"],["N03","BS07"],["BS02","K05","N03"],["P11","E04","ACA-S02"],["N02","BS02"],["N02","ACA-S01","ACA-S02"],["E02","E03","ACA-S01"],["LAB-S04","ACA-S04"],["NET-S02","NET-S04","NET-S08"],["NET-S01","NET-S05","NET-S09"],["DISC-S01","DISC-S04","DISC-S09"],["DISC-S10","NET-S01","ACA-S04"]]
resources={}
for s in atlas['sources']:resources[s['id']]=dict(id=s['id'],title=s['title'],url=s['url'])
for name in ['safety','lab','tradition','discovery']:
 obj=json.loads((P/(name+'.json')).read_text())
 for s in obj['sources']:resources[s['id']]=dict(id=s['id'],title=s['title'],url=s['url'])
for i,t,u in [('ACA-S01','EMA: monografías y categorías de uso','https://www.ema.europa.eu/en/human-regulatory-overview/herbal-medicinal-products/european-union-monographs-list-entries'),('ACA-S02','NCCIH: hipérico, utilidad y seguridad','https://www.nccih.nih.gov/health/st-johns-wort'),('ACA-S03','OMS: causalidad en farmacovigilancia','https://www.who.int/docs/default-source/documents/publications/gmp/a-practical-handbook-on-the-pharmacovigilance-of-antimalarial-medicines.pdf?download=true#page=59'),('ACA-S04','INVIMA: consulta de registros sanitarios','https://www.invima.gov.co/consulta-registros-sanitarios')]:resources[i]=dict(id=i,title=t,url=u,checked="2026-12-28")
examples=json.loads((P/'monograph_examples.json').read_text())
for source in examples['sources']:
 assert source['id'] not in resources
 resources[source['id']]=dict(source,checked=examples['checked'])
lablinks=['atlas.html','atlas.html','molecular.html','network.html','lab.html','lab.html','atlas.html','safety.html','atlas.html','network.html','atlas.html','network.html','safety.html','atlas.html','atlas.html','safety.html','safety.html','safety.html','atlas.html','lab.html','network.html','network.html','discovery.html','discovery.html']
critical_weeks={1,2,4,6,7,8,9,11,13,14,15,16,17,18,19,20,21,22,23,24}
weeks=[]
for n,title,block in week_blocks:
 i=int(n);items=[]
 for line in block.strip().splitlines():
    if line.startswith('- ') and not line.startswith('- Minievaluación:'):items.append(line[2:])
 weeks.append(dict(id=f"W{i:02}",week=i,module=f"M{(i+1)//2:02}",title=title,hours=4,items=items,resources=refs[i-1],lab=lablinks[i-1],critical=i in critical_weeks))
assert len(weeks)==24
questions=[]
for line in (P/'quiz_bank.txt').read_text().splitlines():
 if not line or line.startswith('#'):continue
 week,crit,prompt,correct,w1,w2,w3,why=line.split('|')
 i=int(week);q=f"Q{i:02}-{1+sum(x['week']==i for x in questions)}";opts=[correct,w1,w2,w3];random.Random(q).shuffle(opts)
 questions.append(dict(id=q,week=i,module=f"M{(i+1)//2:02}",critical=crit=='Y',prompt=prompt,options=opts,correct=opts.index(correct),explanation=why,resources=refs[i-1]))
modules=[dict(id=m['id'],title=m['title'],weeks=m['weeks'],prerequisites=[] if i==0 else [atlas['modules'][i-1]['id']]) for i,m in enumerate(atlas['modules'])]
tracks=[dict(id="core",label="Curso general",focus="Integra identidad, calidad, evidencia, seguridad y proyecto.",modules=["M01","M02","M03","M04","M05","M06","M07","M08","M09","M10","M11","M12"]),dict(id="clinical",label="Clínica y seguridad",focus="Énfasis en lectura PICO, conciliación y casos ficticios. No certificar competencia clínica.",modules=["M04","M05","M06","M07","M08","M09"]),dict(id="biotech",label="Biotecnología e investigación",focus="Énfasis en candidato químico, redes, ómicas y falsación.",modules=["M02","M03","M11","M12"]),dict(id="product",label="Ingredientes y dermocosmética",focus="Énfasis en identidad, control de calidad, estabilidad y clasificación de claims.",modules=["M01","M03","M04","M10","M11","M12"])]
rubric=[dict(id="identity",label="Identidad",weight=15),dict(id="quality",label="Preparación y calidad",weight=20),dict(id="evidence",label="Evaluación clínica / evidencia",weight=25),dict(id="safety",label="Seguridad",weight=25),dict(id="provenance",label="Trazabilidad e incertidumbre",weight=15)]
final_rubric=[dict(id="identity",label="Identidad y caracterización",weight=20),dict(id="quality",label="Calidad y grafo",weight=20),dict(id="evidence",label="Evidencia y falsación",weight=20),dict(id="safety",label="Seguridad y límites",weight=20),dict(id="provenance",label="Trazabilidad y defensa",weight=20)]
d=dict(schema_version="1.0.0",title="Phytotherapy Academy",notice="Formación autónoma. No acreditación, prescripción, validación clínica ni sustitución de tratamiento. Usa solo casos ficticios; registra únicamente autoevaluación académica.",modules=modules,weeks=weeks,questions=questions,resources=list(resources.values()),tracks=tracks,examples=examples,rubric=rubric,final_rubric=final_rubric,threshold=80,review_days=7,components={"quiz":20,"practice":30,"monograph":20,"final":30})
(P/'academy.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
