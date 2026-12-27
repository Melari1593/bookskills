---
name: biotechnology-academy
description: Curso universitario adaptativo de biotecnología en español, 48 semanas, laboratorios, evaluación, notebooks, proyectos y grafos trazables. Investigación multiómica NCBI, UniProt, GEO, PRIDE, AlphaFold; AI Research Lab PubMed, Europe PMC, Reactome, STRING; Biomedical Discovery Open Targets, ChEMBL, Ensembl, GTEx, HPA; Epigenomics & Precision Medicine ENCODE, Roadmap, TCGA, GDC, cBioPortal; Single-Cell & Spatial Biology Engine HCA, CELLxGENE, Single Cell Expression Atlas, HuBMAP, Scanpy, AnnData, poblaciones celulares, transcriptómica espacial, pseudobulk y biomarcadores exploratorios; Systems Biology BioModels, SBML, KEGG, SCENIC, COBRApy, LIANA, regulación, metabolismo y modelos regenerativos exploratorios; tejidos FEniCSx, FiPy, PhysiCell, mecanobiología, ECM, andamios, organoides y difusión. Usar para iniciar, continuar, repasar o personalizar formación en biotecnología, bioinformática, ómicas, ingeniería tisular, terapia génica, biomateriales, bioprocesos, biosensores e innovación.
---

# Biotechnology Academy v0.9.0

## Flujo de trabajo
1. Identificar modo: iniciar, lección, práctica, evaluar, repasar, proyecto, investigar, grafo o progreso. Si no hay estado, partir de la evaluación diagnóstica y el currículo de `references/curriculum.json`; no asumir competencias por profesión.
2. Leer `references/config.json` y `references/pedagogy.md`. Aplicar las preferencias del alumno sin alterar silenciosamente requisitos, criterios ni datos. Proponer itinerario clínico-regenerativo, industrial o ambiental según interés. Mantener 18 módulos y 48 semanas por defecto.
3. Guardar un estado por estudiante fuera de la skill, en ruta autorizada. Si no hay persistencia, entregar el JSON de estado para que el usuario lo conserve y reanude. No almacenar identificadores clínicos, datos de pacientes, credenciales ni información sensible. No inventar resultados de evaluación.
4. Consultar `references/bookskills.json` cuando un tópico se beneficie de los recursos del repositorio. Confirmar la ruta y leer la versión real de los SKILL.md y referencias pertinentes antes de utilizarlos. El inventario de una rama no garantiza instalación ni evidencia científica. Si falta una integración, resolver de forma autónoma sin simular su ejecución.
5. Usar `scripts/academy.py` para validar datos, iniciar estado, obtener plan de próxima semana, registrar evaluaciones, consultar repasos, construir grafo inicial y exportarlo. Leer `references/assessment.md` antes de evaluar; usar `references/diagnostic.json` para el diagnóstico, mostrando primero solo preguntas. Usar `references/projects.json` para portafolio.
6. Desarrollar una unidad a la vez salvo petición contraria. Entregar objetivos medibles, preconceptos, mecanismos, esquema visual, ecuaciones con unidades y supuestos cuando apliquen, contexto clínico/industrial, lectura crítica, práctica, caso, evaluación, flashcards, glosario, referencias, incertidumbres y oportunidades. Consultar el ejemplo `references/lesson-01.md`.
7. Para ciencia reciente, recuperar fuentes primarias y registros verificables según `references/evidence.md`. Los recursos listados son puntos de partida, no fuentes de afirmaciones ya validadas. No inventar DOI, accesiones, estudios, resultados, métricas o aprobación regulatoria.
8. Separar contenido didáctico, hipótesis y evidencia experimental. Clasificar evidencia A/B/C/D/U con justificación manual; no promocionar predicciones a validación biológica. Usar `references/graph-schema.md` y `scripts/academy.py merge-graph` para añadir nodos y relaciones trazables a un grafo del alumno. No convertir prerrequisitos pedagógicos en causalidad.
9. Aplicar criterios de seguridad: usar datos públicos anonimizados, simulaciones y ejemplos sintéticos; evitar actividades con patógenos, modificación peligrosa de agentes biológicos, liberación ambiental, intervención humana o fabricación clínica no autorizada. No convertir ejemplos de terapia génica o medicina regenerativa en indicaciones clínicas. Para experimentación física, limitar a evaluación conceptual y exigir bioseguridad, ética y supervisión apropiadas. Verificar normativa vigente cuando sea necesaria.
10. Cerrar con retroalimentación, tarea concreta, estado de dominio, recomendaciones de repaso y próximo paso. No otorgar certificaciones académicas ni clínicas; el portafolio es evidencia interna de aprendizaje.

## Comandos locales (Python 3, biblioteca estándar)
Ejecutar desde el directorio de la skill o usar la ruta absoluta al script.
- `python scripts/academy.py validate`
- `python scripts/academy.py init --state curso.json`
- `python scripts/academy.py next --state curso.json`
- `python scripts/academy.py record --state curso.json --week 1 --quiz 85 --practice 90 --reasoning 80 --safety pass --artifact "portfolio/semana-01.md"`
- `python scripts/academy.py review --state curso.json`
- `python scripts/academy.py graph --out grafo`
- `python scripts/academy.py merge-graph --base grafo/graph.json --addition nuevas-relaciones.json --out grafo-ampliado`
Los porcentajes se obtienen de evidencias y rúbricas, nunca por inferencia. Los artefactos deben existir o ser identificables por el usuario; el motor no evalúa su calidad. No sobrescribir archivos de estado o grafos sin intención explícita.
- Para revisar un repaso vencido ya realizado: `python scripts/academy.py complete-review --state curso.json --week 1 --due AAAA-MM-DD`.
- El grafo inicial ya exportado está en `references/seed-graph/`; generar una copia nueva antes de ampliarlo.


## Laboratorio y evaluación v0.2
- Leer `references/virtual-lab.md` y `references/lab-manifest.json`. Seleccionar prácticas por semana y nivel, ejecutar únicamente notebooks incluidos y revisar salidas, no afirmar ejecución si falla. Los datos de LAB01–LAB08 y LAB15–LAB16 son sintéticos; los de LAB14, LAB17–LAB18 son instantáneas públicas de AI Research Lab; LAB19–LAB23 usan instantáneas del motor Biomedical Discovery; los de LAB09–LAB13 son campos seleccionados de registros públicos reales y no constituyen validación clínica. No ejecutar notebooks externos sin revisión explícita.
- `python scripts/lab.py list` lista prácticas; `python scripts/lab.py run --id LAB01 --out ./resultados` ejecuta y guarda notebook con resultados; `python scripts/lab.py run-all --out ./resultados` ejecuta todo. Abrir los .ipynb originales en un entorno Jupyter/Colab compatible para edición. El ejecutor local acepta solamente los notebooks incluidos.
- Consultar `references/question-bank.json` por módulo. Generar formulario sin claves con `python scripts/quiz.py create --module M07 --count 10 --seed 42 --out quiz.json`. Respuestas de opción múltiple: JSON {"answers":{"Q...":"A",...}}; calificar con `python scripts/quiz.py grade --quiz quiz.json --answers answers.json`. Entregar explicación tras completar. No cerrar una semana únicamente por aprobar un cuestionario.
- Abrir `assets/dashboard.html` localmente; cargar el estado JSON de `academy.py` mediante selector. El panel no almacena ni transmite datos y no modifica el estado. Puede presentar un estado vacío como ejemplo, pero no llamarlo avance real.
- Mantener el esquema de estado 0.1.0 para compatibilidad; la versión de la skill es 0.7.0; el currículo y la evaluación conservan sus esquemas anteriores. Continuar utilizando `academy.py record` para registrar únicamente resultados revisados y explícitos. No sustituir puntajes previos.

## Investigación con datos públicos v0.3
- Leer `references/research-workflow.md` y el manifiesto. Ejecutar solo consultas públicas de lectura con accesiones validadas, sin enviar información de pacientes ni credenciales. Consultar documentación vigente si cambia una API.
- `python scripts/research.py fetch --source ncbi --id 7173 --out gene.json` recupera campos y registra trazabilidad. Admitir también uniprot, geo, pride y alphafold; en GEO GSE devuelve metadatos y GSM devuelve vista quick, no matriz completa. No afirmar descarga de datos brutos completos.
- `python scripts/research.py case --out caso-tiroides` recupera siete registros de cinco recursos; una falla detiene el proceso y conserva las descargas previas. Usar carpeta nueva para reintentos; no simular respuestas.
- `python scripts/research.py verify --records references/public-data` valida hashes de los siete registros públicos incluidos; `python scripts/research.py integrate --records references/public-data --out informe-omico` genera reporte, tabla de evidencia y grafo de investigación separado del currículo. No tratar co-temática de estudios como asociación empírica; ninguna abundancia proteica procede del resumen PRIDE.
- `python scripts/research.py quantitative --rna rna.csv --protein protein.csv --manifest mapping.json --out resultados.json` exige datos públicos desidentificados o sintéticos, misma cohorte declarada, mapeo unívoco de muestras y características, unidades y procedencia; calcula correlación descriptiva por par con n y faltantes. No asumir el emparejamiento ni inferir la abundancia proteica desde ARN. Nunca unir GEO/PRIDE independientes como si fueran la misma cohorte.
- Ejecutar LAB09–LAB13 con snapshots públicos incluidos y sus hashes. Comparar con nuevas recuperaciones explícitas si se requiere actualidad. Los registros incluyen selección de campos, hash de respuesta bruta (no se guarda el bruto), hash de registro, fecha, fuente e identificador; no incluyen datos de contacto. Una predicción AlphaFold queda D; los metadatos/identidad se registran U para evidencia funcional no evaluada. Para afirmar evidencia A/B/C, leer publicaciones primarias independientes y justificar cada evaluación.


## AI Research Lab v0.4
- Leer `references/ai-research-lab.md` y usar `scripts/ai_lab.py` para búsquedas bibliográficas paginadas, registro trazable de candidatos, cribado humano, análisis exploratorio de expresión diferencial y ORA, mapeos Reactome y grafos STRING. No inferir inclusión, riesgo de sesgo, resultados clínicos ni relaciones causales; el motor no realiza una revisión sistemática completa automáticamente.
- Consultar fuentes públicas con `fetch --source pubmed|europepmc|reactome|string --query ... --out registro.json`. Usar consultas por fuente; no enviar información privada. Para Reactome admitir ID estable o `UniProt:P07202`; STRING requiere identificadores separados por comas, taxón explícito y umbral. No utilizar score STRING como probabilidad de validación clínica o de unión física.
- Ejecutar `review` con protocolo y decisiones explícitas, `differential` con matriz log2 normalizada de grupos independientes, `enrich` con hits, universo y conjuntos anotados homogéneos. No usar las sondas GEO quick de v0.3 para inferencia. Los ejemplos estadísticos de v0.4 son sintéticos.
- `graph --records ... --out graph.json` exporta el grafo científico, separado del currículo. Abrir `assets/research-graph.html` localmente, con el caso público integrado por defecto o cargar un grafo v0.3/v0.4; filtrar nodos y scores, consultar procedencia. No se transmiten datos.
- LAB14–LAB18 enseñan auditoría de revisión, inferencia exploratoria por permutaciones, ORA, Reactome/STRING y grafo de investigación. Para actualizar datos, recuperar nuevas instantáneas en rutas nuevas; las huellas originales y el identificador de fuente no sustituyen el examen del estudio primario.


## Biomedical Discovery Engine v0.5
- Consultar `references/biomedical-discovery.md`; definir pregunta, enfermedad MONDO/EFO verificada, tejido GTEx y candidatos ENSG. Ejecutar `scripts/discovery.py` solo para investigación; no inferir diagnóstico, tratamiento, indicación ni seguridad. Usar fuentes primarias y evaluación crítica independiente.
- `python scripts/discovery.py case --genes ENSG00000157764 ENSG00000115705 --disease MONDO_0005075 --out caso` recupera registros públicos con hashes. Confirmar ID de especie humana, concordancia ENSG/UniProt y versión GENCODE v26 específica de GTEx v8.
- `python scripts/discovery.py prioritize --records references/discovery-data/*.json --manifest references/discovery-examples/thyroid.json --out report.json` calcula dos scores heurísticos separados; faltante no es cero. Mostrar componentes, cobertura, incertidumbre y falsadores. GTEx es tejido normal; ChEMBL mecanismo catalogado no valida indicación; Open Targets score no es probabilidad.
- Usar LAB19–LAB23 para identidad molecular, expresión tisular, evidencia farmacológica, priorización e hipótesis y grafo. Exportar report.graph y abrir el visor de v0.4. Mantener evidencia de catálogo U y grafo separado del curricular. No adjudicar evidencia A/B/C sin revisar publicaciones primarias.


## Epigenomics & Precision Medicine Engine v0.6
- Leer `references/precision-medicine.md`. Consultar `scripts/precision.py fetch` y `case` para metadatos públicos trazables. Roadmap se recupera del archivo Zenodo específico; no descargar archivos grandes automáticamente. TCGA, GDC y cBioPortal TCGA no son cohortes independientes. Verificar QC de ENCODE y ensamblajes.
- `python scripts/precision.py verify --out catalog.json` valida snapshots y construye grafo contextual U. `python scripts/precision.py demo --out demo.json` ejecuta análisis epigenético, emparejamiento y modelo sintéticos. LAB24–LAB28 amplían la práctica sin cambiar las 48 semanas ni la evaluación base.
- Usar los subcomandos methylation, integrate y model con matrices autorizadas; verificar unidades, IDs, etiquetas, hashes, correspondencia biológica, confusores y diseño antes de inferencia. Nunca emplear TCGA duplicado como validación externa. Modelo investigativo exclusivamente, entrenamiento separado de evaluación externa; la demostración sintética no prueba validez clínica.

## Single-Cell & Spatial Biology Engine v0.7
- Leer references/singlecell-spatial.md. Usar scripts/singlecell.py fetch para HCA, CELLxGENE, SCEA vía BioStudies y HuBMAP público. verify indica fuentes sin snapshot; no inventar API ni asumir cohortes independientes.
- Ejecutar python scripts/singlecell.py demo --out demo.json y LAB29–LAB33 (QC, composición por donante, pseudobulk, análisis espacial y grafo). Usar analyze para matrices autorizadas con manifiesto y hash. Ejemplos cuantitativos v0.7 sintéticos, genes ficticios; distinguir proximidad, asociación y causalidad.
- Con entorno opcional Scanpy/AnnData declarado en references/singlecell-requirements.txt, usar subcomando scanpy o assets/notebooks/scanpy-workflow.ipynb. Valida H5AD, conteos, coordenadas y procedencia. No confundir clúster con tipo biológico, células con donantes ni candidatos con biomarcadores clínicos.

## Systems Biology & Computational Modeling Engine v0.8
- Leer references/systems-biology.md; ejecutar scripts/systems.py verify y demo. Recuperar metadatos BioModels con fetch y archivos SBML mediante download-sbml (checksum oficial y libSBML). KEGG solo con autorización académica explícita y sin redistribución.
- LAB34–LAB38 cubren catálogo, dinámica RK4 y sensibilidad, GRN, comunicación y grafo multicapa. Usar requirements opcionales para COBRA01 (FBA/FVA y SBML), LIANA01 (candidatos ligand-receptor) y SCENIC01 (AUCell de firma predefinida en entorno separado); no confundir importación de adjacencias o AUCell con inferencia SCENIC completa.
- Distinguir modelos sintéticos adimensionales, hipótesis y observaciones. Mantener grafos científicos separados; identificar falsadores, diseño y validación independiente. No convertir ejemplos regenerativos en predicción clínica, diseño de terapia o parámetros experimentales.

## Regenerative Medicine & Tissue Engineering Engine v0.9
- Leer references/tissue-engineering.md; usar scripts/tissue.py verify, demo y diffusion. LAB39–LAB44: transporte, ECM, mecánica, andamios, organoides, MultiCellDS y grafo. Todos los parámetros son normalizados; no dimensionamiento clínico o fabricación.
- Ejecutar FIPY01 en entorno FiPy aislado y FENICS01 en entorno DOLFINx separado; verificar convergencia contra solución analítica y balance en el motor FV. No afirmar ejecución cuando falte el backend.
- Para PhysiCell, usar fuente 1.14.2 fijada, preparar una prueba corta del template mediante physicell-prepare, compilar y ejecutar de forma explícita y aislada; importar salidas locales mediante physicell-import con hashes. No confundir smoke test y análisis de organoides reales.
- Distinguir propiedades geométricas, proxies mecánicos e hipótesis de mediciones biológicas. Exportar grafo separado del curricular y exigir validación independiente.
