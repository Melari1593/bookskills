# Biomedical Discovery Engine v0.5
## Objetivo y límites
Motor de triaje de investigación biomédica reproducible, no diagnóstico, herramienta clínica ni prescriptor. Partir de una pregunta, fenotipo, tejido, especie humana y lista pequeña de candidatos ENSG. No buscar ni inferir datos personales. Usar solo fuentes públicas y revisión independiente; mantener por separado evidencia observada, anotaciones, predicciones y falsación de hipótesis. El motor se apoya en ChatGPT para reflexión crítica, no contiene un modelo entrenado de descubrimiento. Lecturas de catálogos no son pruebas clínicas ni mecanismos causales.

## Fuentes de datos y consultas
| Fuente | Operación | Unidad / alcance |
|---|---|---|
| [Ensembl REST](https://rest.ensembl.org/documentation/info/lookup) | gene | ENSG estable, especie, ensamblaje, versión actual |
| [Open Targets GraphQL](https://platform-docs.opentargets.org/data-access/graphql-api) | association | ENSG y MONDO/EFO, score de asociación directa con filtro explícito (sin propagación indirecta) |
| [Human Protein Atlas](https://www.proteinatlas.org/about/download) | gene | ENSG, evidencia y anotaciones de especificidad ARN/proteína; no medición tumoral emparejada |
| [GTEx v2](https://gtexportal.org/api/v2/redoc) | reference, expression | GENCODE v26 GRCh38/hg38 para GTEx v8, mediana TPM de tejidos normales |
| [ChEMBL REST](https://www.ebi.ac.uk/chembl/api/data/docs) | targets, mechanisms | UniProt→diana humana SINGLE PROTEIN; mecanismos, fase máxima catalogada y variante cuando anotada, no indicación clínica |

Open Targets usa POST de consulta GraphQL fija, no mutación. GTEx se fija en v8 y la referencia GENCODE v26; no usar la versión actual de Ensembl como versión GTEx. ChEMBL filtra las dianas monoproteicas humanas con accesión exacta. Si paginación incompleta, declarar resultado parcial; no suponer ausencia. HPA y GTEx pueden compartir evidencia, no contar como dos replicaciones independientes. El acceso público puede tener licencias y cambios; citar fecha de recuperación y consultar condiciones de cada fuente.

```bash
python scripts/discovery.py fetch --source ensembl --kind gene --id ENSG00000157764 --out ensembl.json
python scripts/discovery.py fetch --source opentargets --kind association --id ENSG00000157764 --disease MONDO_0005075 --out ot.json
python scripts/discovery.py fetch --source hpa --kind gene --id ENSG00000157764 --out hpa.json
python scripts/discovery.py fetch --source gtex --kind reference --id ENSG00000157764 --out gtex-ref.json
python scripts/discovery.py fetch --source gtex --kind expression --id ENSG00000157764.12 --out gtex-expression.json
python scripts/discovery.py fetch --source chembl --kind targets --id P15056 --out targets.json
python scripts/discovery.py fetch --source chembl --kind mechanisms --id CHEMBL5145 --out mechanisms.json
```
No reutilizar P15056 o la versión GENCODE del ejemplo para otro gen. El motor automatiza la resolución del caso usando la intersección de UniProt Swiss-Prot Open Targets y HPA:
```bash
python scripts/discovery.py case --genes ENSG00000157764 ENSG00000115705 --disease MONDO_0005075 --out caso-nuevo
python scripts/discovery.py verify --records references/discovery-data/*.json --out verified.json
python scripts/discovery.py prioritize --records references/discovery-data/*.json --manifest references/discovery-examples/thyroid.json --out report.json
```
Los registros incluyen URL, método, parámetros GraphQL, fecha UTC, SHA-256 de respuesta y registro normalizado. No guardan respuesta bruta ni secuencias, ni información de donantes. No confundir hash de integridad con verificación de veracidad. Cada recuperación puede producir nuevas versiones; usar carpetas nuevas y evitar mezclar snapshots sin justificar.

## Priorización y trazabilidad
- Identidad ENSG y símbolo concordantes en Ensembl, Open Targets, HPA y GTEx reference. Concordancia de accesión UniProt revisada entre OT y HPA para ChEMBL. No fusionar por símbolo solo.
- Biomarcadores: score exploratorio = 0,6 × asociación directa Open Targets + 0,4 × (mediana TPM tejido de interés / máximo TPM entre tejidos medidos). Esto no es especificidad de enfermedad. HPA aporta contexto (sin sumarlo al score). Validar discriminación, utilidad incremental, reproducibilidad y confusores en cohortes independientes.
- Dianas: score exploratorio = 0,7 × asociación directa + 0,3 × indicador presencia de mecanismo directo catalogado. Cero significa que en consulta completa de dianas monoproteicas no se encontró mecanismo directo; no significa ausencia biológica ni intratabilidad. Fase máxima no implica aprobación para esta enfermedad. No se incluyen dosis, pautas ni selección de tratamientos.
- Pesos fijos, elección metodológica heurística no calibrada. No comparar scores de distintos propósitos, enfermedades o universos. Mostrar componentes, faltantes y ranking solo de elementos con componentes completos; valor nulo no es cero. El informe recalcula rankings con peso de asociación 0,5/0,7/0,9 para evaluar sensibilidad; no calibrados. Revisar antes de tomar decisiones de investigación. Si todos los valores faltan, no inventar ranking.
- Cada hipótesis expone afirmación a contrastar, tipo, criterio de prueba con datos públicos, falsador y hashes de procedencia; sigue sin validar. Sin evidencia primaria, los enlaces científicos quedan nivel U (no evaluado). No promocionar por puntuación.
- Exportar report.graph como JSON autónomo mediante `python scripts/discovery.py graph --records references/discovery-data/*.json --manifest references/discovery-examples/thyroid.json --out graph.json` y abrir el visor assets/research-graph.html. No mezclar con grafo curricular. No inferir que un compuesto indicado en un catálogo trate la enfermedad del caso.

## Laboratorios
LAB19: identidad y versiones; LAB20: normalización tisular; LAB21: asociación vs mecanismo; LAB22: priorización, faltantes e hipótesis; LAB23: grafo trazable y revisión crítica. Todos usan instantáneas seleccionadas, sin consultas en vivo; la prueba del motor no valida clínicamente los resultados.
