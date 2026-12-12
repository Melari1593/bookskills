# 101 Creative Journaling Prompts como grafo

[`grafo_creative_journaling_prompts.html`](grafo_creative_journaling_prompts.html) es el mapa interactivo de Kristal Norton, *101 Creative Journaling Prompts: Inspiration for Journaling and an Introduction to Art Journaling* (2012).

El grafo tiene 8 partes, 25 grupos, 26 técnicas, 4 materiales extra y 42 prerrequisitos. Tiene buscador, tres vistas (partes, técnicas, completo), "Trazar prerrequisitos" y leyenda filtrable por bloque.

## Contenido

| Parte | Bloque | Consignas |
|---|---|---|
| 1. Introducción, uso del libro y la magia del art journaling | Fundamentos | — |
| 2. Esperanzas, sueños y metas | Futuro y metas | 13 |
| 3. Momentos de la vida | Memoria e identidad | 19 |
| 4. Ser tú | Memoria e identidad | 22 |
| 5. Crecimiento personal | Crecimiento | 15 |
| 6. Contar historias | Imaginación y formatos rápidos | 14 |
| 7. Termina la frase | Imaginación y formatos rápidos | 18 |
| 8. Consignas de arte | Arte visual | 20 |

## Cómo se construyó

- El libro no tiene subsecciones ni páginas impresas (EPUB). Los 25 grupos temáticos y su numeración `parte.orden` son del grafo.
- Las técnicas (carta a otro yo, obituario anticipado, collage, acuarela con sal, dibujo feo a propósito…) son una selección propia de las consignas.
- Los prerrequisitos son una interpretación: el libro está pensado para abrirse en cualquier punto. La dependencia fuerte es que las consignas de arte (parte 8) se apoyan en la introducción al art journaling (1.3).
- Los resúmenes describen los temas con palabras propias. No reproducen las consignas.
- Construido con la skill `grafo-de-libro`. Para actualizarlo, edita `grafo_creative_journaling_prompts.json` y vuelve a construir el HTML con `build_graph.py`.
