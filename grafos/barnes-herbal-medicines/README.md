# Herbal Medicines como grafo

**Libro:** *Herbal Medicines*, 3.ª edición. Joanne Barnes, Linda A. Anderson y J. David Phillipson. Pharmaceutical Press (RPS Publishing), Londres, 2007. ISBN 978 0 85369 623 0.

## Qué cubre
- 13 capítulos, 41 secciones, 157 ítems (130 plantas y 27 conceptos), 89 prerrequisitos, 6 apéndices y 16 alertas de seguridad.
- 7 bloques: Marco general, regulación y calidad · Seguridad y evidencia · Química de plantas · Monografías: sistema nervioso · Monografías: cardiovascular, digestivo y respiratorio · Monografías: genitourinario, mujer, locomotor y piel · Monografías: tóxicas o desaconsejadas.
- Los capítulos 0 a 5 siguen las partes generales del libro: prefacio, cómo usarlo, introducción (regulación, calidad, seguridad, eficacia) y constituyentes químicos.
- Los capítulos 6 a 12 son una agrupación **temática propia** de unas 130 de las 152 monografías, que en el libro están en orden alfabético. En cada planta, `formula` resume "constituyentes clave · usos · interacciones principales".

## Metodología
Partimos del texto extraído del PDF (721 páginas, 2 con OCR). Leímos completos el prefacio, la guía de uso, la introducción y el capítulo de química. Con un script dividimos las 152 monografías por sus encabezados y muestreamos en cada una el resumen y comentario farmacéutico, la especie, las partes usadas, el uso herbario, las interacciones y el embarazo; en las principales (hipérico, kava, cimicífuga, ginkgo, equinácea, regaliz, petasites, celidonia y otras) leímos también los efectos adversos. Las páginas son las impresas (página del PDF menos 11). Las alertas se verificaron con búsquedas web (EMA, MHRA, FDA, Cochrane, NTP, LiverTox); el detalle está en `alertas.md`.

## Limitaciones
- No leímos las monografías completas, sino sus apartados clave. Quedaron fuera del grafo unas veinte monografías menores, la mayoría con escasos datos: avens, bayberry, burnet, clivers, euphorbia, eyebright, figwort, fumitory, horseradish, hydrangea, lemon verbena, myrrh, parsley piert, pilewort, prickly ash (norte y sur), shepherd's purse, skunk cabbage, stone root y wild carrot; para ellas hay que acudir al libro.
- Los apéndices de preparados y proveedores se describen pero no se vuelcan.
- Edición de 2007: las recomendaciones del libro no son guías clínicas vigentes. La regulación europea (periodo transitorio hasta 2011) y la evidencia han cambiado desde entonces; ver las alertas.

## Archivos
- `grafo.json`: datos del grafo
- `grafo_barnes_herbal_medicines.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: verificación de las alertas

Contenido educativo; no sustituye consejo médico.
