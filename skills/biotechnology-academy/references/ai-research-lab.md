# AI Research Lab v0.4
## Uso
Python 3, biblioteca estándar. Desde la carpeta de la skill. El motor no necesita credenciales; utilizar únicamente consultas públicas de lectura. No introducir información de pacientes. Las respuestas seleccionan metadatos, guardan URL, fecha UTC, hash bruto y hash del registro; el bruto no se guarda. La huella detecta alteración accidental, no autentica la ciencia. Consultar nuevas respuestas cuando se necesite actualidad.

## Conectores
- PubMed ESearch + ESummary: [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25500/). Usar consulta explícita y `--offset` 0, 20... con `--limit 20`; límite de ventana PubMed 10 000, dividir por fechas si supera. Guardar traducción MeSH y resultados por página; la respuesta ESummary es independiente y enlazada al hash ESearch.
- Europe PMC: [REST](https://europepmc.org/RestfulWebService). `--cursor '*'`, después copiar next_cursor, hasta agotar resultados. No trasladar sintaxis PubMed sin adaptar. El caso incluye metadatos lite, no texto completo.
- Reactome: [Content Service](https://reactome.org/dev/content-service/). Consulta `R-HSA-209968` o `UniProt:P07202` vía data/mapping; anota pertenencias catalogadas, no activación. Para enriquecimiento usar conjuntos completos y versión verificable o construir conjuntos del universo medido con mapeos de **todos** los accessions y el release confirmado por el investigador; la release de `reactome-sets` es declarada, no comprobada por API. No confundir versiones de pathway con release global.
- STRING: [API](https://string-db.org/help/api/). Consulta `TPO,TG,DUOX2` taxón 9606, `--score 400` (0–1000; salida 0–1); sin nodos adicionales. Red funcional y scores combinados, no interacción física demostrada. El catálogo puede cambiar; guardar fecha y URL, consultar release por separado si es necesario. No equiparar nombres preferidos con cross-reference UniProt verificado.

```bash
python scripts/ai_lab.py fetch --source pubmed --query 'thyroid peroxidase[Title] AND thyroid cancer' --limit 20 --out pubmed-page1.json
python scripts/ai_lab.py fetch --source europepmc --query 'TITLE:"thyroid peroxidase" AND "thyroid cancer"' --limit 20 --out pmc-page1.json
python scripts/ai_lab.py fetch --source reactome --query UniProt:P07202 --out tpo-pathways.json
python scripts/ai_lab.py fetch --source string --query TPO,TG,DUOX2 --species 9606 --score 400 --out thyroid-network.json
python scripts/ai_lab.py verify --records references/ai-lab-data/*.json --out verified.json
```

## Revisión sistemática asistida, no automatizada
1. Formular PICO/PECO o pregunta adecuada, registrar protocolo, bases, criterios, estrategia por fuente, fechas e idiomas; valorar registro PROSPERO/OSF según elegibilidad. Añadir búsquedas suplementarias y registrar cambios.
2. Descargar páginas y guardar instantáneas. Deduplicar PMID y DOI exactos transitivamente; comprobar conflictos y casos de títulos similares manualmente. No confundir registros bibliográficos con estudios únicos. Reportar tamaños de páginas y total declarado por cada fuente, no sumarlos como estudios.
3. Dos revisores cuando sea viable: cribado título/resumen, recuperar texto completo autorizado, documentar decisiones y motivos; registrar texto completo no disponible. Usar `references/ai-lab-examples/extraction-template.json` para cada estudio incluido. Evaluar riesgo de sesgo apropiado al diseño (p. ej., RoB 2 para ECA, QUADAS-2 para diagnósticos; comprobar guía vigente), no generar juicios automáticamente. PRISMA 2020: https://www.prisma-statement.org/; los contadores facilitados son **PRISMA-style**, no un checklist completo.
4. Protocolo JSON con question,inclusion,exclusion,search_strategy (fuente→consulta),protocol_date. Decisiones JSON lista de objetos id,status,reviewer,reason,fulltext_reference (obligatorio para included). Estados mutuamente excluyentes: pending,title_excluded,fulltext_pending,fulltext_unavailable,fulltext_excluded,included. Revisar cada candidato; no inventar decisiones. Si varias estrategias por fuente, ejecutar/auditar por estrategia y reconciliar manualmente. La exportación complete=false es deliberada; solo un revisor puede cerrar la revisión. No genera meta-análisis.
```bash
python scripts/ai_lab.py review --records references/ai-lab-data/pubmed.json references/ai-lab-data/europepmc.json --protocol references/ai-lab-examples/protocol.json --decisions references/ai-lab-examples/decisions.json --out review.json
```
La primera página de cinco registros por fuente es una demostración, todos pendientes. No representa una búsqueda exhaustiva ni estudios clínicamente adjudicados.

## Expresión diferencial exploratoria
CSV ancho feature_id y muestras; exactamente dos grupos disjuntos, >=3 por grupo, valores log2 normalizados finitos, sin imputar; manifiesto explicita origen, escala, asignación, independencia e intercambiabilidad. Confirmar QC, plataforma, normalización, batch y confusores antes de usar. Diferencia de medias log2 (caso−control), prueba bilateral de permutación exacta hasta 10 000 combinaciones o 1 999 permutaciones Monte Carlo con corrección +1 y semilla; BH sobre todos los rasgos medidos. No analizar conteos crudos RNA-seq, diseño pareado, covariables o lotes con este motor; usar DESeq2/edgeR/limma o modelos especializados cuando corresponda. Si n reducido, p discretos y potencia limitada. No validar biomarcadores.
```bash
python scripts/ai_lab.py differential --matrix references/ai-lab-examples/expression.csv --manifest references/ai-lab-examples/expression-manifest.json --out de.json
```

## Enriquecimiento ORA
Hits y universo son listas JSON únicas con mismo namespace; universo = todos los rasgos realmente ensayados y mapeados, no todo genoma por defecto. gene-sets JSON incluye source_reference, release, namespace, species_taxon, data_provenance (synthetic/public_annotation), gene_sets (término→IDs). Usar conjunto completo, no seleccionar términos después de observar resultados; intersectar universo, incluir ceros, cola hipergeométrica y BH. Separar selección positiva/negativa si planificada; ORA no GSEA ni activación. Los conjuntos de ejemplo son sintéticos, independientes de matriz de expresión sintética. No usar los 20 primeros valores GEO de v0.3 como universo biológico.
```bash
python scripts/ai_lab.py enrich --hits references/ai-lab-examples/hits.json --universe references/ai-lab-examples/universe.json --sets references/ai-lab-examples/gene-sets.json --out ora.json
python scripts/ai_lab.py reactome-sets --records mappings/*.json --universe measured-uniprot.json --release RELEASE_VERIFICADO --out pathways.json
```

## Visor
```bash
python scripts/ai_lab.py graph --records references/ai-lab-data/*.json --out ai-graph.json
```
Abrir assets/research-graph.html. El ejemplo contiene los registros recuperados, no llamadas remotas; cargar graph.json v0.3 o v0.4, buscar, filtrar por tipo y score, seleccionar nodos/aristas y ver JSON de procedencia. No guarda ni transmite datos. Máximo 500 nodos, 3000 relaciones y 5 MB. Las publicaciones y vías pueden quedar aisladas: no inventar relaciones con proteínas de estudios independientes. Los nodos de STRING y UniProt no se fusionan por símbolo. Continuar usando los 13 notebooks de v0.3 y LAB14–LAB18; ejemplos estadísticos reproducibles sintéticos.
