# Materia médica china de los Tierra como grafo

**Libro:** *Chinese Traditional Herbal Medicine, Vol. II: Materia Medica and Herbal Resource*, de Michael Tierra y Lesley Tierra. Lotus Press (Twin Lakes, Wisconsin), 1.ª edición, 1998.

## Qué cubre
Grafo de conocimiento del libro con **16 capítulos, 59 secciones, 147 ítems** (98 hierbas y sustancias, 29 fórmulas, 18 conceptos y 2 técnicas), **4 apéndices**, **203 prerrequisitos** y **19 alertas de seguridad**, en **7 bloques**: Fundamentos · Exterior y calor · Humedad, flema y drenaje · Qi, sangre e interior · Tónicos y astringentes · Espíritu, viento y uso externo · Fórmulas y clínica.

Cada hierba indica en `formula` la parte usada, la naturaleza y el sabor, los meridianos y la importancia (1–3) que le asignan los autores. Las fórmulas indican sus ingredientes principales y están enlazadas con ellos como prerrequisitos.

## Metodología
- El texto se extrajo del PDF (476 páginas, sin OCR adicional). Se usan los números de página impresos (página del PDF menos 9).
- El PDF no traía índice en los metadatos. La estructura se reconstruyó a partir del índice del libro y de los encabezados de categoría.
- **Numeración propia:** el libro tiene tres capítulos (materia médica, fórmulas, enfermedades). Aquí la materia médica se divide en 13 capítulos por categoría terapéutica (cap. 1–13), las fórmulas forman el cap. 14 y las enfermedades el cap. 15. Las secciones 14.4–14.6 agrupan por temas las fórmulas básicas (marcadas con asterisco en el libro), que en el original siguen orden alfabético.
- Se priorizaron las hierbas de importancia 1 y las que aparecen en las fórmulas básicas o tienen relevancia de seguridad; no están todas las cerca de 300 sustancias del libro.
- Todos los textos están parafraseados en español. No se incluyen dosis ni recetas completas.
- Las alertas se verificaron con fuentes externas (FDA, IARC, MHRA, EMA/HMPC, LiverTox, CITES y revisiones). Están documentadas en `alertas.md`.

## Limitaciones
- Edición de 1998: **las recomendaciones del libro no son guías clínicas vigentes**. El libro incluye sustancias hoy prohibidas o tóxicas (aristoloquias, cinabrio, rejalgar, calomelanos) y productos de especies protegidas (rinoceronte, pangolín, almizcle, caballito de mar).
- La extracción del texto tiene erratas de reconocimiento de caracteres (p. ej. «Q!» por «Qi»), pero son menores.
- Muchas hierbas secundarias de cada categoría y la mayoría de las más de 200 fórmulas del formulario no se modelan como ítems. En el capítulo de enfermedades solo se enlazan las fórmulas básicas.

## Archivos
- `grafo.json`: datos del grafo
- `grafo_tierra_materia_medica_china.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: verificación de las alertas de seguridad

> Contenido educativo; no sustituye consejo médico.
