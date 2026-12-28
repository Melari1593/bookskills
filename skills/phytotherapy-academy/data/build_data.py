"""Curated seed data. Run from any directory. No network, no clinical prescribing."""
import json
from pathlib import Path
ROOT=Path(__file__).parent
DATE="2026-12-27"
sources={}
def src(i,title,url,kind):
    sources[i]={"id":i,"title":title,"url":url,"kind":kind,"consulted":DATE}
def kew(i,t,u): src(i,"Kew POWO — "+t,u,"taxonomía")
def pub(i,t,pmid): src(i,t,"https://pubmed.ncbi.nlm.nih.gov/"+str(pmid)+"/","resumen de artículo")
def auth(i,t,u): src(i,t,u,"evaluación institucional")
kew("K01","Psidium guajava","https://powo.science.kew.org/taxon/600841-1")
kew("K02","Theobroma cacao","https://powo.science.kew.org/taxon/320783-2")
kew("K03","Bixa orellana","https://powo.science.kew.org/taxon/33335-2")
kew("K04","Lippia alba","https://powo.science.kew.org/taxon/141020-2")
kew("K05","Passiflora tripartita var. mollissima","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:282224-2")
kew("K05b","Passiflora tripartita, especie","https://powo.science.kew.org/taxon/675547-1")
kew("K06","Mentha × piperita","https://powo.science.kew.org/taxon/450969-1")
kew("K07","Zingiber officinale","https://powo.science.kew.org/taxon/798372-1")
kew("K08","Calendula officinalis","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:187894-1/general-information")
kew("K09","Sabdariffa gossypiifolia","https://powo.science.kew.org/taxon/77361038-1/general-information")
kew("K09s","Hibiscus sabdariffa, sinónimo en POWO","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:326388-2")
kew("K10","Hypericum perforatum","https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:433719-1/general-information")
pub("P01","Liang et al. (2005). Flavonoid identification in guava leaves",15947448)
pub("P02","Birdi et al. (2020). Open randomized guava leaf decoction trial",32507357)
pub("P03","Sesso et al. (2022). COSMOS cocoa extract trial",35294962)
pub("P04","Bouvier et al. (2003). Bixin biosynthesis",12829782)
pub("P05","Jaramillo-Colorado et al. (2012). Colombian essential oils",21936639)
pub("P06","Simirgiotis et al. (2013). Fruit flavonoids in P. tripartita",23358325)
pub("P07","Ingrosso et al. (2022). Peppermint oil in IBS",35942669)
pub("P08","Chemical constituents of Zingiber officinale rhizomes (2010)",20506819)
pub("P09","Ellis et al. (2022). Hibiscus and cardiometabolic markers",34927694)
pub("P10","Opletal et al. (2017). Calyx anthocyanin analysis",30549821)
pub("P11","Ng et al. (2017). Meta-analysis of Hypericum in depression",28064110)
auth("N01","NCCIH: peppermint oil","https://www.nccih.nih.gov/health/peppermint-oil")
auth("N02","NCCIH: ginger","https://www.nccih.nih.gov/health/ginger")
auth("N03","NCCIH: herb–drug interactions","https://www.nccih.nih.gov/health/providers/digest/herb-drug-interactions-science")
auth("E01","EMA monograph — peppermint oil","https://www.ema.europa.eu/en/medicines/herbal/menthae-piperitae-aetheroleum")
auth("E02","EMA monograph — Calendula flos","https://www.ema.europa.eu/en/documents/herbal-monograph/final-european-union-herbal-monograph-calendula-officinalis-l-flos-revision-1_en.pdf")
auth("E03","EMA assessment — Calendula flos","https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-calendula-officinalis-l-flos-revision-1_en.pdf")
auth("E04","EMA assessment — Hypericum herba","https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-hypericum-perforatum-l-herba-revision-1_en.pdf")
# Bookskills navigation, from the previously verified v0.1 inventory; not a substitute for primary evidence.
bookskills=[
("BS01","Manual de fitoterapia — Castillo y Martínez Solís","grafos/castillo-manual-fitoterapia/README.md"),
("BS02","Herbal Medicines — Barnes et al.","grafos/barnes-herbal-medicines/README.md"),
("BS03","Enciclopedia de fitoterapia — Berdonces","grafos/enciclopedia-fitoterapia/README.md"),
("BS04","Healing Herbal Infusions","grafos/healing-herbal-infusions/README.md"),
("BS05","Materia medica china — Tierra","grafos/tierra-materia-medica-china/README.md"),
("BS06","Chinese Herbal Medicine — Liu et al.","grafos/liu-tseng-yang-formulas-chinas/README.md"),
("BS07","Nutracéuticos"," .claude/skills/nutraceuticos/SKILL.md".strip())]
for i,t,u in bookskills:
    src(i,t,"https://github.com/Melari1593/bookskills/blob/main/"+u,"apoyo curricular v0.1")
plants=[]
def plant(i,name,taxon,family,group,region,habit,synonyms,organs,refs,books,modules,practice):
    p=dict(id=i,name=name,taxon=taxon,family=family,group=group,region=region,habit=habit,aliases=synonyms,organs=organs,taxonomy_sources=refs,bookskills=books,modules=modules,exercise=practice,claims=[])
    plants.append(p);return p
def claim(p,i,kind,level,part,preparation,context,statement,limit,refs,entities=None):
    p["claims"].append(dict(id=i,kind=kind,level=level,part=part,preparation=preparation,context=context,statement=statement,limitation=limit,sources=refs,entities=entities or []))
def ent(kind,label):return {"kind":kind,"label":label}
p=plant("PL01","Guayaba","Psidium guajava L.","Myrtaceae","Colombia: cultivada","POWO: cultígeno originario de Perú, introducido en Colombia.","Arbusto o árbol",[],["hoja","fruto"],["K01"],["BS01","BS07"],[1,2,5,11],"Comparar el extracto alcohólico analítico con la decocción ensayada; construir PICO y evaluar sesgo por falta de cegamiento.")
claim(p,"CL01","analítica","N/A","hoja","extracto alcohólico de hojas","HPLC-UV y HPLC-MS, muestra del estudio","Se identificaron quercetina y kaempferol en el extracto de hojas.","No se puede atribuir la composición de esa muestra a todas las decocciones o al fruto.",["P01"],[ent("compuesto","Quercetina"),ent("compuesto","Kaempferol")])
claim(p,"CL02","clínica","B","hoja","decocción de hojas, variedad Sardar india","109 adultos incluidos; ensayo aleatorizado abierto de cinco días","El ensayo reportó menor tiempo hasta normalización de deposiciones en un grupo de intervención.","Estudio abierto, registro retrospectivo y variedad específica; no demuestra equivalencia con guayaba colombiana ni sustituye rehidratación.",["P02"],[ent("indicación investigada","Diarrea aguda no complicada"),ent("desenlace","Normalización de deposiciones")])
p=plant("PL02","Cacao","Theobroma cacao L.","Malvaceae","Colombia: nativa","Nativo de América tropical, incluida Colombia, según POWO.","Árbol",[],["semilla"],["K02"],["BS07"],[2,5,7,11,12],"Distinguir desenlace primario, secundarios y análisis por protocolo de COSMOS.")
claim(p,"CL03","analítica","N/A","semilla","extracto de cacao usado en COSMOS","Producto específico del ensayo clínico","El extracto estudiado aportaba flavanoles, incluida epicatequina.","No equivale a chocolate comercial ni a todas las variedades.",["P03"],[ent("compuesto","Epicatequina"),ent("clase química","Flavanoles")])
claim(p,"CL04","clínica","B","semilla","extracto de cacao usado en COSMOS","21 442 adultos mayores, ensayo doble ciego contra placebo","No se demostró una reducción estadísticamente significativa del desenlace cardiovascular compuesto primario.","No interpretar subgrupos o análisis secundarios como éxito primario. Sin extrapolación a cacao alimentario.",["P03"],[ent("indicación investigada","Prevención cardiovascular"),ent("desenlace","Eventos cardiovasculares compuestos")])
p=plant("PL03","Achiote","Bixa orellana L.","Bixaceae","Colombia: nativa","Nativa de México a América tropical, incluida Colombia.","Arbusto o árbol",[],["semilla"],["K03"],["BS07"],[2,10,11,12],"Diseñar una ficha de identidad y caracterización de pigmento; distinguir colorante de medicamento.")
claim(p,"CL05","analítica","N/A","semilla","pigmento de semilla estudiado","Trabajo de investigación de biosíntesis","La bixina es un pigmento de semillas utilizado en alimentos y cosmética.","La identificación de un pigmento o la ruta biosintética no establece eficacia clínica ni seguridad de un extracto.",["P04"],[ent("compuesto","Bixina")])
claim(p,"CL06","clínica","U","semilla","extracto no definido","No se evaluó evidencia humana terapéutica en esta edición","No se clasifica ningún beneficio clínico de achiote.","Buscar una preparación y un desenlace definidos. U no significa ineficacia.",[],[])
p=plant("PL04","Prontoalivio (identidad elegida)","Lippia alba (Mill.) N.E.Br. ex Britton & P.Wilson","Verbenaceae","Colombia: nativa","Nativa de América tropical y subtropical, incluida Colombia.","Subarbusto o arbusto",[],["material vegetal para aceite; órgano no especificado en resumen"],["K04"],["BS01","BS03"],[1,2,3,11,12],"Comparar quimiotipos registrados y explicar por qué el nombre común no identifica un lote.")
claim(p,"CL07","analítica","N/A","órgano no especificado en resumen","aceites esenciales de muestras colombianas","GC-MS en investigación de aceites esenciales","Se distinguieron quimiotipos limoneno-carvona y citral (geranial-neral).","El quimiotipo y órgano deben autenticarse en cada muestra; composición no implica indicación.",["P05"],[ent("compuesto","Limoneno"),ent("compuesto","Carvona"),ent("compuesto","Citral")])
claim(p,"CL08","preclínica","C","órgano no especificado en resumen","aceites esenciales de muestras colombianas","Ensayos bacterianos in vitro descritos en el resumen","Se reportó actividad sobre comunicación bacteriana en el sistema experimental.","No es prueba de eficacia frente a infección humana; sin instrucciones de cultivo ni aplicación.",["P05"],[ent("proceso","Quorum sensing")])
claim(p,"CL09","clínica","U","no definida","producto no definido","Sin evaluación clínica humana en esta edición","No se atribuye eficacia clínica al aceite ni a una infusión.","La actividad in vitro no reemplaza ensayos humanos.",[],[])
p=plant("PL05","Curuba","Passiflora tripartita var. mollissima (Kunth) Holm-Niels. & P.M.Jørg.","Passifloraceae","Colombia: nativa","Variedad nativa de Panamá a Venezuela y Perú, incluida Colombia.","Trepadora",["Passiflora mollissima (Kunth) L.H.Bailey"],["fruto"],["K05","K05b"],["BS07"],[1,2,5,11,12],"Separar evidencia a nivel de especie de evidencia de la variedad colombiana.")
claim(p,"CL10","analítica","N/A","cáscara y jugo del fruto de P. tripartita; variedad no establecida en resumen","extractos analíticos de fruto de P. tripartita en Chile","Estudio de especie; HPLC-DAD/ESI-MS-MS, aislamiento","En muestras chilenas de la especie se aislaron orientina y vitexina, entre otros flavonoides.","No confirma identidad varietal ni presencia en todos los lotes de curuba colombiana.",["P06"],[ent("compuesto","Orientina"),ent("compuesto","Vitexina")])
claim(p,"CL11","clínica","U","fruto","preparación no definida","Sin evaluación humana terapéutica en esta edición","No se concluye beneficio terapéutico del consumo ni de un extracto.","Los datos químicos y antioxidantes no establecen eficacia clínica.",[],[])
p=plant("PL06","Menta piperita","Mentha × piperita L.","Lamiaceae","Referencia internacional","Híbrido aceptado en POWO. No se presume origen colombiano.","Hierba híbrida",[],["hojas y partes floridas"],["K06"],["BS01","BS02"],[1,3,4,5],"Contrastar cápsula gastroresistente, aceite sin recubrimiento e infusión; revisar efectos adversos.")
claim(p,"CL12","clínica","B","hojas y partes floridas","aceite de menta; formas ensayadas","10 ensayos aleatorizados, 1030 participantes, metaanálisis 2022","Mejoría de síntomas de intestino irritable frente a placebo en la síntesis; certeza muy baja (autores).","No extrapolar a hojas o preparados caseros. Los eventos adversos fueron más frecuentes.",["P07","N01","E01"],[ent("indicación investigada","Síndrome de intestino irritable"),ent("desenlace","Síntomas globales")])
claim(p,"CL13","seguridad","N/A","hojas y partes floridas","aceite de menta oral estudiado","Revisión y resumen NCCIH","Se reportan reflujo y dispepsia, entre otros efectos adversos.","No asumir seguridad de todos los aceites ni vías; revisar ficha de producto y paciente.",["N01","P07"],[ent("riesgo","Reflujo y dispepsia")])
p=plant("PL07","Jengibre","Zingiber officinale Roscoe","Zingiberaceae","Referencia internacional","Origen asiático; cultivado también en partes de Sudamérica.","Geófita rizomatosa",[],["rizoma"],["K07"],["BS01","BS07"],[2,5,9],"Diferenciar náusea gestacional, cinetosis y náusea por quimioterapia como PICO independientes.")
claim(p,"CL14","analítica","N/A","rizoma","fracciones químicas de rizoma","Aislamiento y datos espectrales","Se identificaron 6-gingerol y 6-shogaol en el estudio.","No identifica concentraciones en el alimento ni equivalencia de suplementos.",["P08"],[ent("compuesto","6-Gingerol"),ent("compuesto","6-Shogaol")])
claim(p,"CL15","clínica","B","rizoma","suplementos de jengibre estudiados","Síntesis NCCIH; gestantes con náuseas y vómitos","La síntesis refiere posible utilidad en náusea y vómito gestacional; no equivale a utilidad en todas las causas.","No es revisión sistemática propia. Evaluar en contexto prenatal y sin extrapolar a lactancia.",["N02"],[ent("indicación investigada","Náusea y vómito gestacional")])
claim(p,"CL16","seguridad","N/A","rizoma","suplementos orales","Resumen NCCIH","Puede causar molestias gastrointestinales; información limitada para lactancia.","Revisar medicamentos, forma y contexto. No establecer dosis o recomendación obstétrica.",["N02"],[ent("riesgo","Molestias gastrointestinales")])
p=plant("PL08","Caléndula","Calendula officinalis L.","Asteraceae","Colombia: registrada","Kew recoge registros colombianos; no es planta nativa de Colombia.","Hierba anual o bienal",[],["flores"],["K08"],["BS01","BS03","BS04"],[3,4,10,11],"Clasificar por separado uso tradicional EMA y evidencia clínica contemporánea; detectar riesgo alérgico.")
claim(p,"CL17","analítica","N/A","flores","droga vegetal Calendulae flos","Informe de evaluación EMA / farmacopea citada","Se describen flavonoides y saponinas triterpénicas como constituyentes.","Un marcador farmacopeico no demuestra cicatrización clínica.",["E03"],[ent("clase química","Flavonoides"),ent("clase química","Saponinas triterpénicas")])
claim(p,"CL18","tradición","U","flores","preparaciones de Calendulae flos de la monografía","EMA: uso tradicional, no uso bien establecido","La monografía recoge uso tradicional en inflamaciones cutáneas menores y como ayuda en heridas menores.","Uso tradicional no equivale a alta certeza clínica ni autoriza uso de cualquier producto.",["E02"],[ent("uso tradicional","Inflamación cutánea menor")])
claim(p,"CL19","seguridad","N/A","flores","preparaciones de Calendulae flos de la monografía","Advertencias de la monografía EMA","Hipersensibilidad a Asteraceae es contraindicación; seguridad en embarazo y lactancia no establecida.","No inferir seguridad de una formulación casera; consultar evaluación específica.",["E02"],[ent("riesgo","Hipersensibilidad a Asteraceae")])
p=plant("PL09","Flor de Jamaica","Sabdariffa gossypiifolia (Mill.) M.M.Hanes & R.L.Barrett","Malvaceae","Colombia: cultivada","POWO: África tropical occidental a Sudán; cultivada y naturalizada en Colombia según fuentes incorporadas.","Hierba o subarbusto",["Hibiscus sabdariffa L. (sinónimo en POWO 2026; nombre usado en literatura)"],["cáliz"],["K09","K09s"],["BS07"],[1,2,7,11],"Buscar ambos nombres en bases bibliográficas y discutir heterogeneidad estadística.")
claim(p,"CL20","analítica","N/A","cáliz","concentrado de antocianinas de cálices","Método HPLC validado en artículo","Se identificaron derivados sambubiósidos de delfinidina y cianidina en el concentrado.","No extrapolar composición al té, otros lotes ni otras especies de hibisco.",["P10"],[ent("compuesto","Delfinidina-3-sambubiósido"),ent("compuesto","Cianidina-3-sambubiósido")])
claim(p,"CL21","clínica","B","cáliz; caracterización por ensayo requiere revisión del texto completo","preparaciones estudiadas bajo nombre Hibiscus sabdariffa","Metaanálisis de 17 estudios crónicos en adultos; revisión 2022","La estimación de presión arterial sistólica frente a placebo fue −7,10 mmHg (IC 95% −13,00 a −1,20); heterogeneidad I²=95%.","Alta heterogeneidad, formas variables y desenlace intermedio; no prueba reducción de eventos ni equivalencia terapéutica.",["P09"],[ent("indicación investigada","Presión arterial"),ent("desenlace","Presión arterial sistólica")])
p=plant("PL10","Hipérico","Hypericum perforatum L.","Hypericaceae","Referencia internacional","Origen euroasiático y norafricano según POWO; no se presume origen colombiano.","Hierba perenne",[],["sumidades floridas"],["K10"],["BS01","BS02"],[2,4,8],"Simular conciliación en paciente trasplantado; diferenciar exposición a extractos y riesgo de interacción.")
claim(p,"CL22","analítica","N/A","sumidades floridas secas","Hyperici herba","Informe EMA","Se describen hiperforina e hipericina entre los constituyentes.","Contenido dependiente de material y preparación; no define eficacia por sí solo.",["E04"],[ent("compuesto","Hiperforina"),ent("compuesto","Hipericina")])
claim(p,"CL23","clínica","B","sumidades floridas","extractos de hipérico estudiados","Síntesis NCCIH de evidencia clínica humana y metaanálisis","La síntesis informa posible beneficio en depresión de intensidad leve a moderada.","No generalizar a depresión grave, períodos largos o cualquier extracto. No sustituir atención de salud mental.",["N03","P11"],[ent("indicación investigada","Depresión leve a moderada")])
claim(p,"CL24","seguridad","N/A","sumidades floridas","productos de hipérico","Interacciones clínicas documentadas en resumen NCCIH","La inducción enzimática y de P-glicoproteína puede afectar exposición a ciclosporina y otros medicamentos; algunos antidepresivos presentan riesgo serotoninérgico.","No recomendar inicio de combinación ni cambios autónomos de medicación; consultar equipo tratante.",["N03"],[ent("diana farmacológica","Citocromo P450"),ent("transportador","P-glicoproteína"),ent("medicamento","Ciclosporina"),ent("riesgo","Interacción farmacológica relevante")])
for p in plants:
    p["regulatory_status"]="No se verificó registro de un producto concreto en Colombia."
    p["safety_note"]="Inventario educativo. La falta de datos de seguridad no demuestra inocuidad; no contiene prescripción."
modules=[
("M01","Farmacognosia"),("M02","Fitoquímica molecular"),("M03","Tecnología farmacéutica"),("M04","Evidencia y seguridad"),("M05","Sistema digestivo"),("M06","Respiratorio e inmunidad"),("M07","Cardiometabolismo"),("M08","Neurofitoterapia"),("M09","Salud femenina"),("M10","Dermatología y fitocosmética"),("M11","MTC y etnobotánica colombiana"),("M12","Biotecnología vegetal")]
d={"schema_version":"0.2.0","date":DATE,"title":"Phytotherapy Academy — Atlas botánico y evidencia","disclaimer":"Educativo, revisión inicial de fuentes seleccionadas; no es guía clínica ni revisión sistemática. No administrar preparados a partir de este atlas.","levels":{"A":"Alta confianza clínica, no asignada en esta edición","B":"Evidencia humana con limitaciones","C":"Preclínica","D":"Hipótesis computacional","U":"No evaluada/insuficiente/tradición","N/A":"Hecho analítico o de seguridad; no nivel de eficacia"},"sources":list(sources.values()),"plants":plants,"modules":[{"id":i,"title":t,"weeks":[2*n+1,2*n+2]} for n,(i,t) in enumerate(modules)]}
(ROOT/"atlas.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
