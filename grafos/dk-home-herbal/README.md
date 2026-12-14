# Home Herbal como grafo

**Libro:** *Home Herbal: The Ultimate Guide to Cooking, Brewing, and Blending Your Own Herbs*. Autoras: Susan Curtis, Louise Green, Penelope Ody y Dragana Vilinac (Neal's Yard Remedies), con nota del consultor Dr. Merlin Willcox. DK Publishing, Nueva York, primera edición estadounidense de 2011.

## Qué cubre
- 6 capítulos, 43 secciones, 150 ítems, 215 prerrequisitos, 3 apéndices y 12 alertas de seguridad (cifras de `stats.json`).
- 6 bloques: Fundamentos · Directorio de hierbas · Selectores por salud · Remedios internos y cocina · Cosmética y cuidado externo · Cultivo, recolección y preparación.
- Ítems: 78 plantas (`p_`), 12 técnicas (`t_`), 6 conceptos (`c_`) y 54 recetas representativas (`r_`) que enlazan con las plantas y técnicas que usan. No se copian cantidades ni pasos.

## Metodología
Texto extraído del PDF (354 págs.; 69 con OCR). Se leyeron el índice, la introducción, las fichas del A–Z (origen, partes usadas, acciones y precauciones), los diez selectores de recetas, la lista de recetas con sus ingredientes principales y la sección de cultivo, recolección, compra y preparaciones básicas. Las páginas son las impresas del libro. Las secciones del A–Z (agrupadas por letras) y la subdivisión de "Curar desde fuera" en 13 secciones son numeración propia. Las alertas se verificaron con Cochrane, LiverTox, NCCIH, EMA/HMPC, FDA, IARC y CDC (ver `alertas.md`).

## Limitaciones
- El directorio tiene unas 100 plantas; el grafo incluye 73 de ellas y 5 que solo aparecen en los selectores (jengibre, dang gui, palmito salvaje, damiana, árnica). De las más de 150 recetas solo se modelan 54.
- Muchas páginas son fotos sin texto y algunas tienen OCR imperfecto o texto en dos columnas mezcladas; algunas asignaciones de ingredientes se basan en el título de la receta.
- Es una edición de 2011: las recomendaciones del libro no son guías clínicas vigentes, y varias afirmaciones de eficacia (equinácea, palmito salvaje) han sido rebatidas después.

## Archivos
- `grafo.json`: grafo fuente
- `grafo_dk_home_herbal.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: verificación de alertas

> Contenido educativo; no sustituye consejo médico.
