"""Curated educational sources and deliberately synthetic fixtures."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
sources=[
("LAB-S01","EMA — Quality HMPC Q&A, revisión noviembre 2023","https://www.ema.europa.eu/system/files/documents/other/quality-hmpc-q-a_en.pdf#page=2","DER genuino: masa tal como se usa y extracto genuino, sin excipientes posteriores; no confundir con razón seca."),
("LAB-S02","OMS — Quality control methods for herbal materials, 2011","https://www.who.int/publications/i/item/9789241500739","Controles de identidad, materia extraíble, humedad, cenizas y calidad."),
("LAB-S03","OMS TRS 1010, anexo 1 — Good herbal processing practices, 2018","https://cdn.who.int/media/docs/default-source/medicines/norms-and-standards/guidelines/production/trs1010-annex1-herbal-processing.pdf#page=56","Ejemplo de cuantificación HPLC con estándar, calibración y aptitud del sistema."),
("LAB-S04","OMS TRS 1010, anexo 2 — GMP herbal medicines, 2018","https://www.who.int/docs/default-source/medicines/norms-and-standards/guidelines/production/trs1010-annex2-who-gmp-manufacture-herbal-medicines.pdf#page=20","Identidad y huellas cromatográficas, variación entre lotes."),
("LAB-S05","FDA — Botanical Drug Development, 2016","https://www.fda.gov/files/drugs/published/Botanical-Drug-Development--Guidance-for-Industry.pdf#page=28","Consistencia de múltiples lotes; caracterización ortogonal y necesidad de puente para cambios."),
("LAB-S06","OMS TRS 1010, buenas prácticas farmacopeicas para productos herbales, 2018","https://www.who.int/docs/default-source/medicines/norms-and-standards/guidelines/quality-control/trs1010-annex6-who-good-pharmacopoeial-practices-herbal.pdf#page=5","Marcadores, especificaciones y métodos indicadores de estabilidad validados."),
("LAB-S07","EMA — especificaciones de estabilidad de sustancias y productos existentes","https://www.ema.europa.eu/en/scientific-guidelines/stability-testing-existing-active-substances-related-finished-products","Estabilidad requiere datos y condiciones, no extrapolar desde un ejercicio."),
]
sources=[dict(id=i,title=t,url=u,scope=s,checked="2026-12-28") for i,t,u,s in sources]
lots=[
dict(id="LOT-A",plant_id="PL06",part="hoja (escenario ficticio)",preparation="extracto seco A",solvent="medio A (simulado)",raw_g=100,raw_water_pct=0,extract_g=20,extract_water_pct=0,excipient_g=5,solvent_ml=500,marker_raw_mg_g=10,marker_extract_mg_g=30),
dict(id="LOT-B",plant_id="PL06",part="hoja (escenario ficticio)",preparation="extracto líquido B",solvent="medio B (simulado)",raw_g=125,raw_water_pct=20,extract_g=50,extract_water_pct=60,excipient_g=0,solvent_ml=500,marker_raw_mg_g=10,marker_extract_mg_g=12),
dict(id="LOT-C",plant_id="PL07",part="rizoma (escenario ficticio)",preparation="extracto seco C",solvent="medio C (simulado)",raw_g=80,raw_water_pct=10,extract_g=18,extract_water_pct=5,excipient_g=12,solvent_ml=320,marker_raw_mg_g=None,marker_extract_mg_g=20)]
methods=[
dict(id="LAB-F01",title="Balance, humedad y DER genuino",scope="Separa masa tal como se emplea, materia seca y excipientes; asume extracto con agua como único volátil y excipiente sin marcador.",sources=["LAB-S01","LAB-S02"]),
dict(id="LAB-F02",title="Marcador y mezcla",scope="Masa de marcador, concentración por gramo y recuperación aparente; no mide actividad clínica.",sources=["LAB-S01","LAB-S03","LAB-S06"]),
dict(id="LAB-F03",title="HPLC: calibración lineal",scope="Datos simulados, unidades mg/L; ajustar recta por mínimos cuadrados y no extrapolar.",sources=["LAB-S03","LAB-S04"]),
dict(id="LAB-F04",title="TLC: factor de retención",scope="Distancia de mancha/frente; comparar solo condiciones idénticas. Coincidencia no confirma identidad.",sources=["LAB-S02","LAB-S04"]),
dict(id="LAB-F05",title="Estabilidad y calidad documental",scope="Retención de marcador y requisitos de dossier. No predice vida útil ni libera lotes.",sources=["LAB-S04","LAB-S06","LAB-S07"]),
dict(id="LAB-F06",title="Comparabilidad entre preparaciones",scope="No transferir eficacia, seguridad o equivalencia entre lotes por taxón, DER o marcador.",sources=["LAB-S01","LAB-S05"])]
quality=[{"id":k,"label":t} for k,t in [
("identity","Identificación botánica / parte / trazabilidad"),("fingerprint","Huella cromatográfica y método validado"),("assay","Cuantificación y aptitud del sistema"),("moisture","Humedad y materia extraíble/cenizas, según matriz"),("micro","Calidad microbiológica"),("contaminants","Contaminantes (metales, pesticidas, micotoxinas, etc.)"),("residual","Evaluación de solventes residuales, si aplica"),("stability","Datos de estabilidad y envase"),("specs","Especificaciones justificadas y evaluación profesional")]]
cases=[
dict(id="LAB-C01",method="LAB-F01",title="¿Qué cambia al añadir excipiente?",question="Lote A: calcula rendimiento seco, DER genuino y masa de mezcla. Luego cambia solo excipiente a 10 g.",answer="20 %, 5:1, 25 g; al añadir 10 g: 30 g de mezcla, DER y rendimiento no cambian.",lot="LOT-A"),
dict(id="LAB-C02",method="LAB-F02",title="Recuperación del marcador",question="Lote A: calcula la masa de marcador recuperado y concentración en mezcla.",answer="600 mg recuperados, 60 % aparente, 24 mg/g en mezcla; no mide potencia clínica.",lot="LOT-A"),
dict(id="LAB-C03",method="LAB-F03",title="Calibración sin extrapolar",question="Calibración fija con áreas sintéticas. Evalúa área 510 y factor de dilución 2; luego área 1200.",answer="25 mg/L en vial y 50 mg/L antes de dilución; área 1200 fuera de intervalo, no cuantificar."),
dict(id="LAB-C04",method="LAB-F04",title="TLC: posición de manchas",question="Mancha 3 cm, frente 6 cm; compara con Rf 0.5 de una referencia simulada.",answer="Rf=0.5; compatibilidad de migración, no identidad; requiere condiciones iguales y métodos adicionales."),
dict(id="LAB-C05",method="LAB-F05",title="Estabilidad incompleta",question="Marcador inicial 30 mg/g y final 24 mg/g. Marca únicamente identidad y humedad documentadas.",answer="80 % retenido; 7 aspectos no documentados. No concluir vida útil ni liberación."),
dict(id="LAB-C06",method="LAB-F06",title="Dos preparaciones del mismo taxón",question="Compara A y B. ¿Coinciden rendimiento seco y DER genuino? ¿Se transfiere eficacia?",answer="20 % de rendimiento seco en ambos; DER genuino A 5:1 y B 2.5:1. No se transfiere evidencia.",lot="LOT-B"),
dict(id="LAB-C07",method="LAB-F02",title="Dato faltante",question="Lote C: ¿se puede calcular recuperación sin marcador de partida?",answer="No evaluada: falta concentración inicial. No sustituir por cero.",lot="LOT-C")]
forms=[
("Infusión","Preparación acuosa; diferencias de exposición térmica y extractabilidad."),
("Decocción","Preparación acuosa con mayor exposición térmica; posible alteración de compuestos sensibles."),
("Maceración","Contacto con un medio de extracción; composición depende de matriz, medio y tiempo."),
("Extracto hidroalcohólico","Perfil dependiente de composición del medio; documentar base de concentración."),
("Extracto oleoso","Perfil condicionado por afinidad con fase oleosa; no equivale a aceite esencial."),
("Extracto seco","Estado sólido tras proceso; distinguir masa genuina de excipientes."),
("Aceite esencial","Fracción volátil; química y riesgos diferentes de extractos acuosos u oleosos.")]
certificates=[
dict(id="COA-A",title="Certificado A · identidad ausente",documented=["fingerprint","assay","moisture","micro","contaminants","residual","stability","specs"],prompt="Falta la identidad botánica y trazabilidad; una huella aislada no sustituye esa información."),
dict(id="COA-B",title="Certificado B · contaminantes ausentes",documented=["identity","fingerprint","assay","moisture","micro","residual","stability","specs"],prompt="Falta evaluación de contaminantes; el marcador no permite descartar metales o pesticidas."),
dict(id="COA-C",title="Certificado C · dossier completo ficticio",documented=[q["id"] for q in quality],prompt="La presencia de documentos no verifica autenticidad, método, resultados ni especificaciones aplicables. No libera el lote.")]
cases.append(dict(id="LAB-C08",method="LAB-F05",title="Auditoría de tres certificados",question="Selecciona COA-A, B y C. Identifica el documento omitido y explica por qué ninguno permite una liberación real.",answer="A: identidad; B: contaminantes; C: lista completa, sin verificación de contenido ni decisión de liberación."))
data=dict(schema_version="0.5.0",synthetic=True,notice="Todos los lotes, masas, cromatogramas y lecturas son ficticios. No constituyen receta, especificación, dosis, equivalencia, validación clínica ni autorización de fabricación.",sources=sources,lots=lots,methods=methods,quality=quality,cases=cases,forms=forms,certificates=certificates,calibration={"concentration_mg_l":[0,10,20,30,40],"area":[10,210,410,610,810]})
(P/"lab.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
