# The Business Book como grafo

**Libro:** *The Business Book* (serie Big Ideas Simply Explained), DK Publishing, 2014; editor consultor Ian Marcouse.

## Qué cubre
Grafo de lectura de una obra de divulgación que presenta las grandes ideas de la empresa, cada una encabezada por una cita y un tema.

- 7 capítulos (introducción + 6 temáticos), 99 secciones (cada "gran idea" del índice), 39 ítems, 2 recursos (directorio y glosario) y 136 prerrequisitos.
- 6 bloques: Emprender y crecer · Liderazgo y personas · Finanzas · Estrategia y operaciones · Marketing · Producción.
- Ítems: modelos y herramientas de gestión (DAFO, curva de Greiner, factores de Herzberg, cinco fuerzas, cadena de valor, matrices BCG, MABA y Ansoff, AIDA, 4P, lean, kaizen, ruta crítica…).

## Metodología
Texto extraído del PDF (355 páginas, con capa de texto). El índice a varias columnas se reconstruyó con `pdftotext -layout`. Cada tema se tituló por su subtítulo temático (no por la cita). `page` es la página impresa del libro. Los prerrequisitos entre secciones se eligieron a mano a partir de las referencias cruzadas "See also" del propio libro, quedándose solo con las que apuntan hacia atrás y son necesarias.

## Limitaciones
- Los recuadros biográficos, las citas destacadas y los ejemplos de empresas no se modelan.
- Las referencias "See also" hacia adelante se omiten para no crear ciclos.
- Los ítems son una selección (2–7 por capítulo) de los modelos más citados; muchas secciones no tienen ítem propio.

## Archivos
`grafo.json`, `grafo_dk_business_book.html` (visor interactivo), `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`, `README.md`.
