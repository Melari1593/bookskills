# Plantas alucinógenas (Golden Guide) como grafo

**Libro:** *Hallucinogenic Plants* (serie A Golden Guide), de Richard Evans Schultes, con ilustraciones de Elmer W. Smith. Golden Press / Western Publishing Company, Nueva York, 1976 (ISBN 0-307-24362-1).

## Qué cubre
Es un grafo de conocimiento de esta guía de bolsillo, centrado en la etnobotánica, la botánica y la química de las plantas y hongos alucinógenos. Las cifras proceden de `stats.json`:

- **15 capítulos** (0–14), **54 secciones**, **80 ítems** (plantas y hongos `p_`, y conceptos `c_`: compuestos, rituales y categorías químicas), **2 apéndices** (bibliografía e índice), **97 prerrequisitos** y **20 alertas**.
- **5 bloques:** Fundamentos y cultura · Química y psicofarmacología · Alucinógenos del Viejo Mundo · Nuevo Mundo: hongos, rapés y lianas · Nuevo Mundo: cactos, semillas y solanáceas.

Usa criterios coherentes con el grafo de *Plants of the Gods* (mismo autor principal): los mismos prefijos de ID, bloques geográficos y químicos, y las mismas fuentes en las alertas comunes.

## Metodología
- El texto se extrajo de un PDF de 18 páginas que reproduce una edición HTML escaneada en 1999. No hizo falta OCR adicional. Las páginas del grafo son las **páginas impresas del libro** (5–158), tomadas del índice y de las referencias internas. El prólogo no tiene número.
- El libro tiene un solo capítulo por hemisferio. Este grafo usa una **numeración propia**: divide el Nuevo Mundo en cinco capítulos (8–12) y agrupa las fichas en secciones según el índice.
- Todo está redactado con palabras propias y en español. Las afirmaciones se atribuyen al libro. **No se incluyen dosis, preparaciones ni métodos de consumo**, aunque el libro los mencione.
- Las 20 alertas se verificaron en PubMed y en fuentes oficiales (Convenio de 1971, UNODC, CFR, ley pública de EE. UU.). Cubren estos temas:
  - la toxicidad anticolinérgica de las solanáceas;
  - la toxicidad de la amanita, la nuez moscada, la iboga y la ruda siria;
  - la interacción de los IMAO con antidepresivos;
  - el cannabis;
  - los datos químicos superados (psilocibina, ergina, salvinorina A);
  - el estatus legal.

  El detalle y los DOI están en `alertas.md`.

## Limitaciones
- La copia digital omite las ilustraciones y algunas páginas. Faltan el «árbol familiar del reino vegetal» y el mapa de distribución de los alucinógenos (pp. 12–15), y la ficha del **rapé dos índios** (*Maquira sclerophylla*, p. 72), que solo aparece en el índice. Nada de esto se ha incluido en el grafo. Las láminas de especies de hongos (pp. 66–67) tampoco tienen texto.
- Es una edición de **1976**: la taxonomía, la química y el marco legal han cambiado (véanse las alertas y las notas de nomenclatura). **Las recomendaciones del libro no son guías clínicas vigentes.** El vocabulario del libro («primitivo», «aborigen») solo se conserva como contexto histórico.

## Archivos
- `grafo.json`: datos del grafo
- `grafo_golden_guide_hallucinogenic_plants.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: verificación de las alertas
- `README.md`: este archivo

> Contenido educativo; no sustituye consejo médico. No es una guía de uso de plantas psicoactivas.
