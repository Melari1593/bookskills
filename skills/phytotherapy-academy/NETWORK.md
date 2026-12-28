# Phytotherapy Academy v0.6 — Traditional Medicine & Network Pharmacology Engine
28 diciembre 2026 · M11 (semanas 21–22), continuidad molecular M02 y proyecto M12.

## Qué contiene
1. **Materia médica y tradición:** cinco registros documentales, dos formas chinas del jengibre (fresco y seco), inventario nominal de cinco materias de Gui Zhi Tang, registro colombiano de achiote y categorías EMA para jengibre y caléndula. No se dan proporciones, recetas, dosis, diagnóstico tradicional ni indicaciones personalizadas. No se presume identificación taxonómica de las otras cuatro materias de la fórmula. No se traslada evidencia del jengibre a la fórmula.
2. **Motor molecular:** seis identidades candidatas de v0.3, diez bioensayos de ChEMBL recuperados entonces y 13 accesiones UniProtKB. El 28 de diciembre de 2026 se consultaron realmente todos los registros UniProtKB (release 2026_04) y el endpoint de Reactome de mapeo por identificador. 13/13 accesiones primarias humanas exactas, revisadas Swiss-Prot; 12/13 con mapeos concordantes (128 enlaces proteína–ruta, 79 rutas únicas). Q8WWL7/CCNB3: registro UniProt válido, cero referencias Reactome en la respuesta y HTTP 404 en Reactome. No se interpreta como ausencia biológica.
3. **Explorador:** filtros de ensayos, rutas y cadenas documentales, comparación por Jaccard y búsqueda del grafo completo. Datos offline; solo abrir enlaces requiere red. Los datos crudos de ambas consultas y sus hashes quedan dentro del ZIP.

## Flujo de investigación
Taxón del atlas → candidato estructural de una afirmación analítica → registro de bioensayo → diana anotada en ChEMBL → componente UniProt → vía Reactome. Cada paso conserva procedencia y su alcance. La presencia de un camino no establece detección de la molécula en un lote concreto, cantidad, biodisponibilidad, efecto de una preparación, unión directa a subunidades de complejos, dirección de regulación, selectividad, modificación de vía, eficacia, seguridad o sinergia. La vía proviene de una curación de contexto humano, no de un ensayo con el compuesto.

El mapeo de doble fuente quiere decir que el ID se encontró en la referencia cruzada de UniProtKB y en la API de Reactome. Es concordancia técnica de anotación, no dos experimentos o validaciones independientes; las dos fuentes pueden reutilizar la misma curación. Solo se exporta la intersección de IDs humanos R-HSA. Ninguna arista nueva se eleva de nivel de evidencia clínico.

### Filtros
- `all`: todos los ensayos de la muestra, incluidos comentarios de validez y especie no humana o no resuelta.
- `unflagged`: excluye todo comentario de validez y descripciones que mencionan explícitamente la especie animal no humana en la heurística. No equivale a validez, ni confirma que el sistema experimental sea humano.
- `explicit_human`: además exige la palabra «human» en la descripción; es una heurística de lectura, no una identificación experimental completa. Un sistema recombinante expresado en bacteria puede tener una proteína humana; conservar esa descripción.

Quercetina: dos ensayos con enzima descrita de oveja, aunque la diana se anota como humana. Kaempferol: complejos/grupos de complejos; no se individualiza ligando por subunidad. Orientina: ningún ensayo de esta muestra; no inferir ausencia de dianas.

### Caso gingerol–shogaol
En modo todos, dos vías anotadas compartidas: R-HSA-6785807 y R-HSA-9027604; unión de 23 y Jaccard = 2/23 (0,087). En modo sin alertas, los dos registros de gingerol quedan fuera; el cálculo de Jaccard se marca no evaluable en vez de interpretarse como ausencia de efecto. Ninguna coincidencia demuestra regulación de interleucinas ni sinergia. No se realiza enriquecimiento estadístico: recuperar una muestra de bioensayos con sesgo de cobertura no define un universo experimental. Para una futura ORA se necesitarían universo de genes elegibles medidos, consulta preespecificada, mapeo exacto, versión de base, pruebas múltiples y datos de controles.

## Prácticas académicas
Semanas 21–22: 8 casos con soluciones desplegables. Entregar (1) matriz tradicional–biomédica; (2) inventario sin cantidades de una fórmula y matriz de incertidumbres; (3) selección de una especie colombiana del atlas, fuente de uso atribuido, parte, distribución y límites; (4) ruta candidata con ID de bioensayo, contexto experimental, componentes y fuente; (5) criterio de falsación y análisis de riesgos. Respetar titularidad, consentimiento, distribución justa de beneficios y restricción de difusión del saber local. El estudio de Bogotá no se usa para imputar el uso del achiote a una comunidad concreta.

Rúbrica propuesta 20 puntos: 5 trazabilidad cultural/taxonómica y ética, 5 identidad química y evidencia experimental, 5 interpretación de redes y sensibilidad al filtro, 5 falsación y límites. No se guardan calificaciones.

## Archivos y comandos
```sh
python network.py validate
python network.py profile --cid 442793 --mode all
python network.py compare --cid 442793 --other 5281794 --mode unflagged
python network.py build
python -m unittest discover -s tests -p 'test_*.py'
node tests/network_ui.cjs
```
Abrir `network.html`. Para regenerar semillas tradicionales: `python data/build_tradition.py`. Para una nueva consulta real opcional: `python data/fetch_network.py` (red; modificaría la instantánea de trabajo; conservar la versión previa si se compara). `data/network_snapshot.json` registra procedencia, `data/network_raw/` guarda respuestas verificables, `network_paths.csv` exporta caminos anotados por bioensayo, `network_profiles.json` incluye 18 perfiles, y `network_graph.json/.graphml` añade una capa al grafo v0.5 sin borrar anteriores. No se ejecutó docking, predicción de dianas, simulación clínica, inferencia de sinergia ni validación de mecanismo.

## Fuentes y atribución
13 fuentes institucionales enlazadas en el visor y `data/tradition.json`. OMS, autoridades de Beijing/Taiwán, Ministerio de Salud de Colombia, Distrito de Bogotá, EMA y NCCIH; se han redactado paráfrasis educativas breves y no reproducido recetas, monografías completas ni conocimientos no públicos. Universidades y comunidades no se consideran avalistas.

Datos UniProt Consortium, UniProtKB release 2026_04, CC BY 4.0: https://www.uniprot.org/api-documentation/ ; licencia https://creativecommons.org/licenses/by/4.0/ . Adaptación: extracción de accesiones, nombres, genes y referencias a Reactome. Reactome Knowledgebase, datos consultados por Content Service 2026-12-28: https://reactome.org/ContentService ; atribución y condiciones https://reactome.org/license/ (datos CC0 según acuerdo; contenido CC BY 4.0). Nombres e IDs de rutas extraídos y enlazados; no redistribuye diagramas propietarios. Los registros heredados ChEMBL conservan su atribución CC BY-SA 3.0 en MOLECULAR.md. No se otorgan licencias sobre los contenidos de terceros.
