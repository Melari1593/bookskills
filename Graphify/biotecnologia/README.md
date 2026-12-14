# Graphify — Biotecnología

Grafo de conocimiento de cinco libros de biotecnología, biomateriales y tecnología médica, construido con [graphify](https://github.com/Graphify-Labs/graphify) (`graphifyy`): extracción de conceptos y relaciones por libro, fusión en un grafo, detección de comunidades, reporte y visor.

- *Biodesign: The Process of Innovating Medical Technologies* (Paul G. Yock, Stefanos Zenios, Josh Makower y otros)
- *Biomaterials for Organ and Tissue Regeneration* (Nihal Vrana, Helena Knopf-Marques y Julien Barthes, eds.)
- *Bioluminescence: Chemical Principles and Methods* (Osamu Shimomura e Ilia Yampolsky)
- *Biomimetics: A Molecular Perspective* (Raz Jelinek)
- *Biohacking: Den Geist und Körper optimieren* (Julius Kühner; en alemán)

**1047 nodos · 1314 aristas · 88 comunidades (77 con contenido suficiente para el reporte).** Entre ellas: necesidades clínicas e ideación de dispositivos, financiación y salida de empresas medtech, regulación de dispositivos cardíacos, codificación y reembolso en Medicare, estrategia de patentes, andamios de nanomateriales para tejidos, biomecánica de la ingeniería de tejidos, nanotecnología de ADN y máquinas moleculares, nanofabricación bioinspirada, bioluminiscencia de anélidos y dinoflagelados, métodos de extracción de luciferinas y prácticas de biohacking.

## Archivos

| Archivo | Qué es |
|---|---|
| `graph.html` | Visor interactivo (vis.js, se carga desde unpkg). Busca un concepto, tócalo para ver sus relaciones y filtra por comunidad. |
| `GRAPH_REPORT.md` | Nodos centrales, conexiones sorprendentes, comunidades y preguntas sugeridas. |
| `graph.json` | El grafo completo: nodos (tipo, comunidad, libro de origen), aristas (relación, confianza `EXTRACTED`/`INFERRED`/`AMBIGUOUS`) e hiperaristas. |

## Notas

- *Biodesign* aporta casi la mitad de los nodos, así que las comunidades de innovación médica, regulación y negocio pesan más que las de ciencia básica.
- La regulación, el reembolso y las patentes que describe *Biodesign* son los de EE. UU. en la fecha de su edición.
- Las afirmaciones de *Biohacking* sobre sueño, suplementos y rendimiento son las del autor, no recomendaciones de salud.
- Las relaciones provienen de una extracción automática (87 % extraídas del texto, 13 % inferidas): verifica en el libro antes de citar un dato. El texto de los libros no se incluye.
