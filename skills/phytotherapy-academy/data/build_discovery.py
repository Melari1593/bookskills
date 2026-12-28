"""Synthetic training fixtures and source-scoped plant biosynthesis observations."""
import json
from pathlib import Path
S=[
("DISC-S01","PubChem PUG REST","https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest","Masa monoisotópica, fórmula, InChIKey, CID."),
("DISC-S02","Sumner et al. 2007 — MSI, reporte mínimo químico","https://pubmed.ncbi.nlm.nih.gov/24039616/","Identificación y anotación requieren distinguir evidencias y documentar contexto."),
("DISC-S03","Wang et al. 2016 — GNPS","https://pubmed.ncbi.nlm.nih.gov/27504778/","Redes de espectros MS/MS y curación comunitaria; no se consultó GNPS en esta versión."),
("DISC-S04","Chen et al. 2024 — Genoma y biosíntesis de 6-gingerol","https://doi.org/10.1111/tpj.16625","Fig. 6 y disponibilidad de datos; ensayos de interacción promotor/TF y reportero."),
("DISC-S05","Li et al. 2021 — Genoma haplotípico y ruta de gingeroles","https://pubmed.ncbi.nlm.nih.gov/34354044/","Ruta de 12 familias propuesta con genoma, transcriptoma y metaboloma."),
("DISC-S06","NCBI BioProject: documentación","https://www.ncbi.nlm.nih.gov/bioproject/docs/faq/","Identidad del proyecto de datos; no confirma expresión de un gen."),
("DISC-S07","Elicitación de suspensiones de Piper cumanense, estudio primario","https://pubmed.ncbi.nlm.nih.gov/33335849/","Perfil metabólico dependiente de condiciones; no trasladar a jengibre."),
("DISC-S08","Zhang, Chung y Oldenburg 1999 — parámetro Z'","https://pubmed.ncbi.nlm.nih.gov/10838414/","Separación y dispersión de controles de ensayo."),
("DISC-S09","NIH Assay Guidance Manual — interferencias en HCS","https://www.ncbi.nlm.nih.gov/books/NBK615088/","Falsas respuestas por artefactos, citotoxicidad y controles ortogonales."),
("DISC-S10","FDA — Botanical Drug Development, 2016","https://www.fda.gov/files/drugs/published/Botanical-Drug-Development--Guidance-for-Industry.pdf#page=28","Identidad, consistencia de lotes y evaluación integral; no registro colombiano.")
]
sources=[dict(id=i,title=t,url=u,scope=s,checked="2026-12-28") for i,t,u,s in S]
# All feature measurements are deliberately fake. Fragment vectors use shared fictional bins.
features=[
dict(id="FEAT-01",label="Señal isobárica A",mz=285.04050,adduct="[M-H]-",rt_min=4.2,area=20000,blank=40,qc=[19600,20400,20000],fragments=[100,50,20,0,0,5]),
dict(id="FEAT-02",label="Señal isobárica B",mz=431.09840,adduct="[M-H]-",rt_min=6.1,area=16000,blank=80,qc=[15500,16000,16500],fragments=[90,45,19,0,0,8]),
dict(id="FEAT-03",label="Señal de comparación gingerol",mz=295.19050,adduct="[M+H]+",rt_min=8.0,area=30000,blank=120,qc=[30200,29400,30400],fragments=[0,10,0,90,30,8]),
dict(id="FEAT-04",label="Señal sin candidato en panel",mz=350.12340,adduct="[M+H]+",rt_min=5.7,area=20000,blank=200,qc=[19500,20000,20500],fragments=[10,0,50,0,25,5]),
dict(id="FEAT-05",label="Señal con control de calidad insuficiente",mz=447.09330,adduct="[M-H]-",rt_min=7.2,area=1200,blank=600,qc=[100,1000,2300],fragments=[100,45,30,0,0,1])]
groups=[
dict(id="CULT-A",label="Control hipotético",days=10,replicates=[[10,5],[11,5],[9,5]]),
dict(id="CULT-B",label="Condición B hipotética",days=10,replicates=[[6,9],[5,10],[7,9]]),
dict(id="CULT-C",label="Condición C hipotética",days=12,replicates=[[12,6],[11,6],[13,6]])]
screens=[
dict(id="HIT-A",label="Señal A",primary=[36,40,38],orthogonal_pct=61,viability_pct=95,interference=False),
dict(id="HIT-B",label="Señal B",primary=[20,21,19],orthogonal_pct=4,viability_pct=96,interference=True),
dict(id="HIT-C",label="Señal C",primary=[18,20,22],orthogonal_pct=80,viability_pct=41,interference=False),
dict(id="HIT-D",label="Señal D",primary=[45,46,44],orthogonal_pct=None,viability_pct=None,interference=None)]
genes=[dict(id="BIO-ZoMYB106",label="ZoMYB106",kind="factor de transcripción",scope="Símbolo del artículo; acceso de secuencia no verificado."),dict(id="BIO-ZobHLH148",label="ZobHLH148",kind="factor de transcripción",scope="Símbolo del artículo; acceso de secuencia no verificado."),dict(id="BIO-ZoCCOMT1",label="ZoCCOMT1",kind="gen de enzima anotada",scope="Gen de vía reportada; no se validó acceso ni actividad enzimática local."),dict(id="BIO-ZoCCOMT2",label="ZoCCOMT2",kind="gen de enzima anotada",scope="Gen de vía reportada; no se validó acceso ni actividad enzimática local.")]
relations=[dict(source=a["id"],target=b["id"],relation="unión a promotor y aumento de señal de reportero reportados",evidence="Y1H, EMSA y reportero en hojas de tabaco; no demuestra flujo metabólico causal in planta",sources=["DISC-S04"]) for a in genes[:2] for b in genes[2:]]
families=["PAL","C4H","4CL","CST","C3’H","C3OMT","CCOMT","CSE","PKS","AOR","DHN","DHT"]
cases=[
("DISC-C01","Masa no identifica","FEAT-01 en 5 ppm: ¿qué candidatos coinciden?","Kaempferol y luteolina, misma fórmula y masa. Confirmar con estándar y propiedades ortogonales; no hay identidad."),
("DISC-C02","Isómeros de conjugación","FEAT-02: ¿se diferencia vitexina de isovitexina por masa?","No; misma masa monoisotópica en este panel. Necesita evidencia independiente."),
("DISC-C03","Candidato único ≠ confirmado","FEAT-03: interpreta el resultado a 5 ppm.","6-gingerol es compatible en el panel, pero no se ha medido en muestra real; no hay identificación ni efecto farmacológico."),
("DISC-C04","Blanco y precisión","FEAT-05: ¿debe pasar a anotación?","No: blanco alto y CV alto. Revisar controles; no declarar ausencia ni identidad."),
("DISC-C05","Red molecular simulada","Compara FEAT-01 y FEAT-02 con FEAT-03 usando el coseno.","A/B tienen vectores ficticios similares y misma polaridad. C tiene polaridad distinta: comparación no evaluable. No son espectros publicados."),
("DISC-C06","Gen y producto","¿Qué demuestra el artículo de Chen?","Interacción con promotores y señal de reportero en modelos descritos; no validación de actividad enzimática ni concentración de producto en cualquier cultivo."),
("DISC-C07","Rendimiento celular","Compara CULT-A/B/C: concentra por g, mg/L y productividad media por día.","La mayor concentración por g no garantiza el mayor título ni productividad. C tiene más título; revisar duración, variación y balance."),
("DISC-C08","Cribado y artefactos","Evalúa HIT-A a HIT-D con los controles fijos.","A solo candidato didáctico a revisión; B interferencia, C citotoxicidad, D faltan controles. Ninguno es medicamento."),
("DISC-C09","Falsación y transferencia","Diseña un plan para validar una hipótesis de composición/actividad en jengibre.","Identidad y estándar, matriz y lote, bioensayos ortogonales, controles, replicación, exposición y seguridad. Resultado nulo reproducido o artefacto descarta la hipótesis delimitada.")]
d=dict(schema_version="0.7.0",notice="Metadatos públicos reales separados de señales, cultivos y ensayos ficticios. No se identificó una muestra real, no se ejecutó cultivo ni cribado y no se valida un medicamento.",sources=sources,features=features,fragment_bins=[75,100,125,150,175,200],groups=groups,screens=screens,controls=dict(high=[99,100,101,98,102],low=[9,10,11,8,12]),genes=genes,relations=relations,families=families,cases=[dict(id=i,title=t,question=q,answer=a) for i,t,q,a in cases])
(Path(__file__).resolve().parent/"discovery.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
