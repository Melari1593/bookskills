# Single-Cell & Spatial Biology Engine v0.7
## Fuentes y procedencia
- HCA Azul: https://data.humancellatlas.org/apis/api-documentation/data-browser-api ; proyecto 8c4e43fb-f7f3-4446-8367-a3fe9e0b8fd7 (distal airways/COPD).
- CELLxGENE Discover: https://cellxgene.cziscience.com/collections/06986b4c-5b42-4397-a684-4da9711d3707 (LuCA, Salcher et al. 2022). API pública curation/v1/collections/{collection_id}. La página pública indexada confirma la colección; el endpoint agotó el tiempo de espera durante desarrollo. No hay snapshot fabricado; reintentar fetch. No tratar dos atlas que reutilizan estudios como validación independiente.
- Single Cell Expression Atlas: https://www.ebi.ac.uk/gxa/sc/experiments/E-MTAB-8221 ; conector por archivo de metadatos BioStudies/ArrayExpress (no expresión ni resultados de Atlas). Confirmar disponibilidad de archivos y resultados.
- HuBMAP: https://docs.hubmapconsortium.org/apis ; dataset público 4b5dc6d04aa30a6eb0b224a7ab7d03b3, HBM253.ZBGF.863. No acceder a datasets protegidos ni descargar secuencias, credenciales o datos clínicos.
- Cada snapshot contiene URL, fecha UTC, campos seleccionados, hash bruto (no se guarda el bruto) y hash del registro. No almacenar contactos, identificadores ni variables demográficas individuales. Los conectores no descargan matrices. Confirmar organismo, tejido, ensayo, licencia, restricciones y procedencia.
## Matriz local
CSV: cell,donor,condition,cell_type,section,x,y y 2–200 genes (conteos enteros no negativos). Hasta 2000 células y 16 donantes para prueba exacta; identificadores pseudónimos, una condición por donante, una sección por donante, coordenadas finitas y unidades documentadas. Manifest JSON con SHA256, data_kind, unit, coordinate_unit, provenance, target_cell_type, radius, min_counts, min_genes. Solo datos sintéticos o públicos desidentificados autorizados. Etiquetas de tipo son de entrada: confirmar con marcadores positivos/negativos, contexto tisular, ontología CL, revisión experta y validación independiente; el clúster no es diagnóstico.
QC local: conteos y genes detectados; en datos reales añadir porcentaje mitocondrial, dobletes, RNA ambiental, lotes, calidad tisular y sesgo de captura. No aplicar automáticamente los umbrales didácticos. Un panel pequeño no equivale al transcriptoma completo: CPM y diferencias son composicionales.
## Análisis
- Composición por donante: fracciones de células capturadas, no proporciones absolutas de tejido.
- Pseudobulk: sumar conteos por donante y tipo; log2(CPM+1); diferencia case-control y permutación exacta por donante (>=3 por grupo), BH en el panel preespecificado. Supone intercambiabilidad y ausencia de confusores; no ajusta covariables. Para datos grandes usar DESeq2/edgeR pseudobulk con diseño y control de lotes, donantes y covariables. No efectuar pruebas por célula ignorando pseudo-replicación.
- Espacial: pares euclídeos en radio dentro de la misma sección, recuentos por tipos, Moran I descriptivo por sección para log1p de conteos normalizados del panel. No comparar sistemas no registrados, ni interpretar proximidad como comunicación; no calcular p sin modelo espacial y réplicas. Spots multicélula requieren deconvolución independiente.
- Grafo candidato: umbrales exploratorios q<=0.05 y |efecto|>=0.5; aristas U con hash, efecto, q, tipo de dato y falsador. Los genes DEMO_* son ficticios. Ninguna afirmación de biomarcador real o clínico.
## Scanpy/AnnData opcional
Instalar Python 3.12 en venv y ejecutar pip install -r references/singlecell-requirements.txt. Documentación: https://scanpy.scverse.org/ y https://anndata.readthedocs.io/. El núcleo y LAB29–LAB33 usan biblioteca estándar; la práctica avanzada assets/notebooks/scanpy-workflow.ipynb necesita dependencias. Construye AnnData con counts preservados en layers, coordenadas en obsm['spatial'], QC Scanpy, normalize_total, log1p, PCA y KMeans exploratorio (2 clústeres fijados para ejemplo). Escritura/lectura H5AD, hashes de entrada y salida, versiones. No usa Leiden/UMAP ni anotación inferida; validar independencia y elegir métodos según datos. No subir H5AD privados.
## CLI
- python scripts/singlecell.py fetch --source hca --id 8c4e43fb-f7f3-4446-8367-a3fe9e0b8fd7 --out hca.json
- python scripts/singlecell.py verify --out catalog.json
- python scripts/singlecell.py demo --out demo.json
- python scripts/singlecell.py analyze --matrix cells.csv --manifest manifest.json --out report.json
- python scripts/singlecell.py scanpy --matrix references/singlecell-examples/cells.csv --manifest references/singlecell-examples/manifest.json --out scanpy-result
Usar salida nueva. Evaluar hipótesis mediante datos públicos realmente independientes, sin duplicación de cohortes. No sustituir el control clínico, experimental ni regulatorio.
