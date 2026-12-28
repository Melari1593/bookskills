# Phytotherapy Academy v0.3 — Molecular Discovery Engine

**27 de diciembre de 2026 · 24 semanas, 96 horas · módulo de práctica de investigación (M02/M04)**
Se conserva íntegra la base v0.2 (10 taxones, 24 afirmaciones delimitadas, 37 referencias y currículo original). Los nodos clínicos no se reclasifican. Esta versión separa explícitamente identificación química, bioactividad de laboratorio e investigación clínica.

## Cómo comenzar

1. Descomprime el ZIP. Abre `atlas.html` o `molecular.html` en un navegador. El visor funciona sin red; los enlaces requieren internet.
2. Selecciona quercetina, kaempferol, vitexina, orientina, 6-gingerol o 6-shogaol. Examina la identidad PubChem y los registros ChEMBL. Abre el artículo vinculado si está disponible.
3. Consulta el grafo contextual ampliado con CID/ChEMBL/UniProt/PMID. Una asociación bibliográfica no es una interacción confirmada.
4. Ejecuta `python molecular.py validate` y `python molecular.py build` para reproducir el grafo JSON, GraphML, tabla CSV y visor desde las respuestas guardadas.

## Conectores realmente consultados

- PubChem PUG REST: identidad preseleccionada por CID y verificación del InChIKey completo (incluye información estereoquímica). Se recupera fórmula, masa molar y SMILES. El vínculo al nombre en una muestra vegetal es candidato, no confirma estereoisómero ni cantidad.
- ChEMBL: correspondencia exacta de InChIKey; se conserva la ambigüedad si hay más de un registro. Consulta de bioactividad con filtros: ensayo B (binding), IC50, nM, relación =, diana anotada Homo sapiens; se seleccionan los dos primeros registros por identificador ascendente, no por potencia. La anotación del organismo de la diana no equivale al organismo del ensayo. Se conserva la descripción, posibles advertencias, identificador, tipo de diana, componentes UniProt y documento/PMID anotado cuando existe.
- PubMed E-utilities: busca el nombre del compuesto en título/resumen y pharmacology o mechanism, recuperando hasta tres resultados por compuesto. Son candidatos bibliográficos U, no textos completos examinados ni revisión sistemática. No se infieren relaciones causales con enfermedades a partir de coocurrencias.
- Cada respuesta se conserva con URL y fecha UTC en `data/molecular_raw/`, vinculada mediante identificador local hash de URL. La caché no implica una consulta más reciente. Para obtener nuevas respuestas, trabaja en una copia del paquete, renombra la carpeta molecular_raw como archivo histórico y ejecuta `python molecular.py fetch`. Se limitan peticiones concurrentes y se registra el error de cada proveedor sin inventar resultados.

## Instantánea de ejemplo

| Compuesto | CID | ChEMBL |
|---|---:|---|
| Quercetina | 5280343 | CHEMBL50 |
| Kaempferol | 5280863 | CHEMBL150 |
| Vitexina | 5280441 | CHEMBL487417 |
| Orientina | 5281675 | CHEMBL520866 |
| 6-Gingerol | 442793 | CHEMBL402978 |
| 6-Shogaol | 5281794 | CHEMBL25948 |

6 identificaciones, 6 coincidencias exactas de ChEMBL, 10 bioensayos recuperados y 18 resultados bibliográficos (16 PMIDs únicos). Orientina no devolvió actividades para estos filtros: no significa que carezca de actividad. Quercetina muestra por qué se debe contrastar el organismo citado en la descripción experimental con la anotación de diana. Algunos registros contienen la advertencia “Outside typical range”. Conservar el registro no es validarlo. La capa clínica permanece igual; no se recomienda dosificación, indicación terapéutica ni uso en pacientes.

## Práctica de dos horas: de la planta a la hipótesis molecular

**Objetivos:** distinguir identidad estructural, ensayo, anotación y evidencia clínica; reproducir una consulta; documentar límites.

- 20 min: localizar guayaba, curuba y jengibre en el atlas. Copiar el identificador de afirmación y su fuente; comprobar parte y preparación.
- 25 min: comparar fórmula, InChIKey y SMILES de vitexina y orientina. ¿Qué diferencia de composición se observa? No deducir biodisponibilidad solo de la fórmula.
- 30 min: elegir una actividad de jengibre y abrir su documento identificado. Identificar el organismo del ensayo, preparación experimental, tipo de valor y advertencias. Si el texto original no está disponible, anotar no evaluado; no inventar.
- 25 min: en la tabla molecular_activities.csv filtrar las advertencias y convertir nM a µM (dividir entre 1.000). No ordenar compuestos de diferentes ensayos como si fueran comparables.
- 20 min: formular una pregunta PICO separada y enlistar qué evidencia faltaría para trasladar el hallazgo a un extracto estandarizado. Sin recomendaciones clínicas.

**Entregable evaluable:** una tabla de 3 filas: identidad, bioensayo y pregunta clínica. Por fila, registrar fuente, observación, contexto y límite. Rúbrica 10 puntos: identificación 2, trazabilidad 3, lectura correcta del ensayo 2, separación de niveles 3.

**Clave breve:** orientina tiene un átomo de oxígeno más que vitexina; sus fórmulas no establecen absorción. Un valor de 125.000 nM corresponde a 125 µM, no a una dosis terapéutica. Un resultado positivo sobre una proteína no prueba el efecto clínico de una planta ni de una preparación de jengibre.

## Datos, fuentes y licencia

- [PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest), NCBI. [Citación y condiciones de reutilización](https://pubchem.ncbi.nlm.nih.gov/docs/citation-guidelines).
- [ChEMBL Data Web Services](https://chembl.gitbook.io/chembl-interface-documentation/web-services/chembl-data-web-services), EMBL-EBI. Los datos ChEMBL guardados y sus transformaciones se atribuyen a ChEMBL, bajo [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/); consultar [ChEMBL](https://www.ebi.ac.uk/chembl/) para sus términos. Las anotaciones en el grafo son transformaciones de la instantánea, no una aprobación por ChEMBL.
- [PubMed E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25500/), NCBI/NLM. Se guardan metadatos bibliográficos, no textos completos ni resúmenes.
- El atlas base conserva las atribuciones anteriores. Para una futura publicación, verificar derechos de los materiales originales y las condiciones de cada fuente.
