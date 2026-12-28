# Phytotherapy Academy v1.0.1 — Adaptive Academy + monografías modelo

**Entrada:** abrir [academy.html](academy.html). [Guía v1.0](ACADEMY.md), 12 módulos/24 semanas (96 h), 72 preguntas formativas (22 críticas), 4 rutas de énfasis, portafolio, rúbricas y seguimiento local con respaldo JSON. Incluye [SKILL.md](SKILL.md) para uso reutilizable; publicado en Bookskills, sin instalación automática. Se preservan motores previos. [Tres monografías de ejemplo y plantilla](MONOGRAFIAS.md), integradas también en el visor offline.

# Phytotherapy Academy v0.7 — Plant Biotechnology & Drug Discovery Engine

**Nuevo:** [laboratorio interactivo de descubrimiento](discovery.html), [guía M12](DISCOVERY.md) y notebook reproducible. Nueve masas químicas y tres BioProjects consultados realmente, cinco señales LC-MS sintéticas, cuatro genes de artículo con procedencia, tres cultivos hipotéticos y cuatro cribados ficticios. Mantiene las etapas previas.

# Phytotherapy Academy v0.6 — Traditional Medicine & Network Pharmacology Engine

**Nuevo:** [explorador de tradición y redes](network.html), [guía de investigación](NETWORK.md), 13 accesiones UniProt exactas y 79 rutas Reactome mapeadas con doble fuente. Incluye cinco registros documentales, fórmula nominal sin cantidades y ocho prácticas. Conserva las etapas anteriores.

# Phytotherapy Academy v0.5 — Virtual Extraction & Formulation Laboratory

**Nuevo:** [laboratorio virtual](lab.html) y [guía M03](LABORATORY.md). Cálculos de balance, DER, marcadores, HPLC/TLC, estabilidad y auditoría con 3 lotes y 3 certificados ficticios; 8 prácticas. Mantiene las etapas anteriores y corrige resultados obsoletos del simulador de seguridad al editar entradas.

# Phytotherapy Academy v0.4 — Clinical Safety & Interaction Engine

**Nuevo:** [guía de seguridad](CLINICAL_SAFETY.md), [visor](safety.html), 27 reglas educativas de 17 fuentes, grafo integrado, casos ficticios y farmacovigilancia openFDA. Se conservan las capas anteriores.

# Phytotherapy Academy v0.3 — Molecular Discovery Engine

**Nuevo:** [guía del motor molecular](MOLECULAR.md), [visor](molecular.html), grafo ampliado JSON/GraphML y actividades CSV. El currículo y el atlas base de v0.2 se conservan; los comandos de abajo siguen siendo válidos para esa capa.

# Phytotherapy Academy v0.2 — Botanical Atlas & Evidence Graph
**27 de diciembre de 2026 · Material educativo para formación clínica, molecular e integrativa**

## Desarrollo sobre v0.1
Se conserva íntegro el programa original de 24 semanas y 96 horas en `curriculum-v0.1.md`. Esta versión agrega un atlas inicial de diez taxones (especies, un híbrido y una variedad), 24 afirmaciones delimitadas, cuatro actividades de visualización y un motor reproducible. Es el primer paso de la arquitectura modular propuesta, no una revisión clínica integral.

## Empezar
1. Abrir `atlas.html` en un navegador moderno. No necesita servidor, instalación ni red para consultar el contenido. Los enlaces a fuentes, incluidos especímenes e imágenes, requieren conexión.
2. Buscar por nombre científico, nombre común, compuesto o tema, y filtrar por contexto geográfico o nivel de alguna afirmación.
3. Consultar la ficha y abrir su grafo; inspeccionar la tabla de relaciones y fuentes.
4. Recorrer módulos y resolver los cinco casos de autoevaluación, sin almacenar datos personales.
5. Leer el currículo original para continuar las clases. El visor no califica ni persiste el avance.

## Contenido verificado
- 10 taxones. Cinco de foco inicial colombiano (cuatro nativos según POWO y guayaba cultivada/introducida según esa autoridad); cinco comparadores internacionales o cultivados/registrados.
- 24 afirmaciones: seis clínicas de nivel B (una con resultado primario no significativo), una preclínica C, cuatro U — brechas o uso tradicional — y 13 hechos analíticos o de seguridad N/A. No se asigna nivel A sin una evaluación exhaustiva.
- 37 referencias: 12 registros taxonómicos, 11 artículos (resúmenes consultados), 7 documentos institucionales, 7 lecturas Bookskills heredadas del inventario v0.1.
- Grafo contextual: 159 nodos y 170 aristas. Grafo curricular separado: 29 nodos y 58 aristas.
- Decisión taxonómica: POWO 2026 considera Hibiscus sabdariffa un sinónimo de Sabdariffa gossypiifolia. Se conservan nombre aceptado y nombre usado en la literatura para recuperar evidencia. Para curuba se respeta la variedad, sin imputar composición de muestras de especie a la variedad colombiana.
- Preparaciones, contextos y limitaciones explícitas en todas las afirmaciones. Los estudios de PubMed fueron revisados en sus resúmenes y las monografías institucionales en las secciones pertinentes; no se hizo revisión sistemática, evaluación integral de sesgo ni auditoría completa del estado regulatorio colombiano. La categoría B es una asignación docente conservadora, no una calificación GRADE.
- Las referencias Bookskills sirven de lectura pedagógica y no son respaldo de las afirmaciones clínico-moleculares de esta edición. Consultar inventario y hashes ya documentados en v0.1.
- No se redistribuyen fotografías ni láminas botánicas de terceros; en su lugar, las fichas enlazan catálogos taxonómicos donde se pueden consultar imágenes cuando existan. El visor incluye diagramas del grafo y fichas, no identificación fotográfica de muestras.

## Estructura
| Archivo | Uso |
|---|---|
| atlas.html | Visor autocontenido, filtros, grafo, ejercicios, fuentes. |
| curriculum-v0.1.md | 24 semanas de formación original, sin sobrescritura. |
| data/atlas.json | Datos de fichas, afirmaciones, referencias, módulos. |
| data/evidence.csv | Evidencia tabular, importable en herramientas de datos. |
| data/graph.json y data/graph.graphml | Grafo de documentación, afirmaciones, entidades y fuentes. |
| data/curricular_graph.json y .graphml | Grafo pedagógico independiente, sin causalidad clínica. |
| data/build_data.py | Datos curados reproducibles. |
| engine.py | Motor Python 3, solo biblioteca estándar. |
| assets/atlas.template.html | Plantilla del visor. |
| tests/ | Validación de datos y pruebas de interfaz. |
| validation.md | Resultados de verificación y límites. |

> GraphML se exporta con metadatos JSON en los atributos. Puede visualizarse en lectores compatibles, por ejemplo Gephi, y conservarse para futuras ampliaciones del grafo global. El HTML ofrece una vista de las relaciones locales por ficha y tabla completa local. No es un grafo de causalidad ni un motor de tratamiento.

## Comandos
Desde la carpeta descomprimida:

```sh
python engine.py validate
python engine.py search "Hibiscus sabdariffa"
python engine.py plant PL01
python engine.py claims --level B
python engine.py build
python -m unittest discover -s tests -p 'test_*.py' -v
node tests/ui_logic.cjs
```

Para regenerar datos semilla: `python data/build_data.py`, seguido de `python engine.py build`. Para agregar datos, editar el generador o directamente los datos JSON (en ese caso no regenerar semillas hasta trasladar cambios). El motor no consulta fuentes automáticamente. Prueba de navegador opcional `python tests/browser_smoke.py` requiere Playwright y un Chromium funcional; en caso necesario especificar `CHROMIUM` o usar el navegador instalado por Playwright.

## Seguridad y evolución
La escala de evidencia es por afirmación, no por taxón. N/A en hechos analíticos o seguridad no indica ausencia de riesgo. No emitir recetas, dosis ni sustituciones de tratamiento. Verificar taxón, parte, preparación, población, resultados e interacciones; confirmar producto y registro específico en INVIMA. Para nuevas aristas, guardar fuente, observación, método, población, preparación y limitaciones. No usar inferencias de dianas como prueba de eficacia.

Etapa propuesta originalmente (ya implementada en v0.3): motor de consulta a PubChem y ChEMBL con identificadores y trazabilidad, diferenciando identidad de estructura, bioensayo y efecto clínico. La edición v0.2 no integraba APIs vivas. La edición v0.3 sí las consulta; CI, instalación de skill y publicación en GitHub permanecen pendientes.
