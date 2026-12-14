# Graphify — Matemáticas

Grafo de conocimiento de diez libros de matemáticas, estadística, algoritmos y razonamiento, construido con [graphify](https://github.com/Graphify-Labs/graphify) (`graphifyy`): extracción de conceptos y relaciones por libro, fusión en un grafo, detección de comunidades, reporte y visor.

- *Álgebra recreativa* y *Matemática recreativa* (Yakov Perelman)
- *All the Mathematics You Missed But Need to Know for Graduate School* (Thomas A. Garrity)
- *Calculus Made Easy* (Silvanus P. Thompson y Martin Gardner)
- *The Cartoon Guide to Calculus* (Larry Gonick)
- *The Manga Guide to Calculus* (Hiroyuki Kojima y Shin Togami)
- *The Manga Guide to Regression Analysis* (Shin Takahashi e Iroha Inoue)
- *Essential Statistics for Non-STEM Data Analysts* (Rongpeng Li)
- *First Course in Algorithms Through Puzzles* (Ryuhei Uehara)
- *GMAT Critical Reasoning*, 6.ª ed. (Manhattan Prep)

**349 nodos · 468 aristas · 24 comunidades.** Entre ellas: regresión y ANOVA, fundamentos del cálculo, cálculo en física y crecimiento, acertijos de Perelman, algoritmos de búsqueda y ordenación, preguntas de suposición del GMAT, álgebra lineal y análisis, recursión y programación dinámica, distribuciones de probabilidad, ecuaciones diofánticas y Fermat, e interés compuesto.

## Archivos

| Archivo | Qué es |
|---|---|
| `graph.html` | Visor interactivo (vis.js, se carga desde unpkg). Busca un concepto, tócalo para ver sus relaciones y filtra por comunidad. |
| `GRAPH_REPORT.md` | Nodos centrales, conexiones sorprendentes, comunidades y preguntas sugeridas. |
| `graph.json` | El grafo completo: nodos (tipo, comunidad, libro de origen), aristas (relación, confianza `EXTRACTED`/`INFERRED`/`AMBIGUOUS`) e hiperaristas. |

## Notas

- La extracción original incluyó por error el código de un conversor de PDF/EPUB a texto que estaba en la misma carpeta (23 nodos en 3 comunidades). Se quitaron antes de publicar y se regeneraron el visor y el reporte con las funciones de graphify; el resto de nodos, aristas y comunidades no cambió.
- Las relaciones provienen de una extracción automática (86 % extraídas del texto, 12 % inferidas, 2 % ambiguas): verifica en el libro antes de citar un dato. El texto de los libros no se incluye.
