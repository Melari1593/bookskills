# The Cartoon Introduction to Economics, vol. 2: Macroeconomía como grafo

**Libro:** *The Cartoon Introduction to Economics, Volume Two: Macroeconomics*, de Yoram Bauman y Grady Klein (Hill and Wang / Farrar, Straus and Giroux, 2012).

## Qué cubre
Grafo de lectura de una introducción a la macroeconomía en forma de cómic, organizada en tres partes: una sola macroeconomía, comercio internacional y macroeconomía global.

- 16 capítulos, 55 secciones, 40 ítems, 1 recurso (glosario) y 86 prerrequisitos.
- 4 bloques: Visiones de la macroeconomía (cap. 1 y 16) · Una sola macroeconomía · Comercio internacional · Macroeconomía global.
- Ítems: modelos y conceptos (visión clásica y keynesiana, tipos de desempleo, neutralidad del dinero, operaciones de mercado abierto, IPC, regla del 70, PIB, ventaja comparativa, trinidad imposible, riesgo moral, convergencia, precio al carbono…).

## Metodología
El PDF es un escaneo sin capa de texto (la extracción automática dio un `texto.txt` vacío). Se renderizaron las páginas con `pdftoppm` (150 ppp, escala de grises) y se pasaron por OCR con Tesseract; el índice se leyó directamente de la imagen. El cómic no tiene secciones numeradas: las secciones (`capítulo.orden`) se definieron a partir de los cambios de tema dentro de cada capítulo. `page` es la página impresa, calculada como página del PDF − 10 y contrastada con las referencias del glosario; las de sección son aproximadas (±1).

## Limitaciones
- El OCR sobre rotulación de cómic es ruidoso: los bocadillos se leyeron de forma parcial y los chistes visuales no se recogen. Resúmenes y secciones se basan en el texto narrativo reconocible.
- Las secciones son una división propia, no del libro.
- Los prerrequisitos son una interpretación; el libro remite a menudo al volumen 1 (microeconomía), que no se modela.

## Archivos
`grafo.json`, `grafo_bauman_cartoon_macroeconomics.html` (visor interactivo), `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`, `README.md`.
