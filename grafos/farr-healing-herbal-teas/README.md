# Healing Herbal Teas como grafo

**Libro:** *Healing Herbal Teas: Learn to Blend 101 Specially Formulated Teas for Stress Management, Common Ailments, Seasonal Health, and Immune Support*, de Sarah Farr (Storey Publishing, 2016).

## Qué cubre
- 8 capítulos (introducción + 7), 43 secciones, 211 ítems, 2 apéndices, 845 relaciones de prerrequisito y 20 alertas de seguridad.
- 6 bloques: Fundamentos del oficio, Sabor y formulación, Tónicos, Tés remediales, Tés de temporada, Huerto y recolección.
- Ítems: las 101 mezclas del libro (`r_`), 67 plantas y hongos (`p_`) y 43 conceptos y técnicas (`c_`, `t_`). Cada mezcla requiere las plantas del grafo que contiene y su técnica de preparación (infusión caliente o fría, decocción, té solar). No se copian proporciones ni pasos.

## Metodología
Texto extraído del PDF (273 páginas, 54 con OCR, casi todas fotografías sin texto). Se leyeron los capítulos de teoría, las fichas de hierbas y los recuadros; las 101 recetas se identificaron de forma automática a partir de su estructura (título, ingredientes, preparación, acciones) y se revisaron a mano. Las páginas son las impresas del libro. Solo en la introducción, que usa numeración romana, se da la página del PDF. Resúmenes redactados en español con palabras propias. Las alertas se verificaron con fuentes (EMA/HMPC, LiverTox, LactMed, NCCIH, MSKCC, BfR, IARC, PubMed) y están en `alertas.md`.

## Limitaciones
- Las plantas secundarias que aparecen en una sola receta (shiso, hisopo, valeriana, agripalma, eufrasia, trébol rojo, mahonia, ñame silvestre, muira puama, tomillo, salvia y otras) solo se mencionan en el resumen de su mezcla; no tienen nodo propio.
- El grafo supera los ~150 ítems orientativos porque se incluyen las 101 mezclas.
- Algunas páginas OCR (plano del huerto) son ilegibles. Las fotografías no aportan texto.
- Las recomendaciones del libro no son guías clínicas vigentes. Varias afirmaciones terapéuticas son de la autora y no están contrastadas.

## Archivos
- `grafo.json`: datos del grafo
- `grafo_farr_healing_herbal_teas.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: tabla de verificación de alertas

> Contenido educativo; no sustituye consejo médico.
