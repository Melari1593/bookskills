# Cannabis y remedios caseros como grafo

**Libro:** *Beginner's Guide to Growing Cannabis and Making Your Own Healing Remedies*, de Tammi Sweet. Storey Publishing (North Adams, Massachusetts), 2023. Edición EPUB 1.0 (ISBN 978-1-63586-559-2).

## Qué cubre
Es un grafo de conocimiento del libro. Se centra en la botánica y el ciclo de vida del cannabis, el sistema endocannabinoide, los cannabinoides y terpenos, los tipos de preparado y sus riesgos. Las cifras proceden de `stats.json`:

- **10 capítulos** (el 0 es la bienvenida y el 9, el apéndice sobre cómo conseguir cannabis), **59 secciones**, **93 ítems** (conceptos `c_`, plantas `p_`, preparados `f_`, técnicas `t_` y recetas `r_`), **4 apéndices**, **97 prerrequisitos** y **15 alertas**.
- **6 bloques:** Fundamentos y enfoque · Botánica y ciclo de vida · Sanidad vegetal y cosecha · Sistema endocannabinoide y química · Tipos de preparado · Uso, riesgos y abastecimiento.

## Metodología
- El texto se extrajo del EPUB, sin necesidad de OCR. Al ser un EPUB, no se indican páginas.
- Los capítulos siguen la numeración del libro. Las secciones son propias y siguen los epígrafes.
- Todos los resúmenes están redactados con palabras propias y en español. Las afirmaciones terapéuticas se atribuyen a la autora.
- **El grafo no incluye instrucciones de cultivo paso a paso, de extracción ni de descarboxilación, ni dosis, proporciones, temperaturas o cantidades**, aunque el libro las detalla. Los capítulos de cultivo (1-5) y de preparados (7) se resumen de forma descriptiva, y se omiten las pautas de dosis del capítulo 8.
- Las 15 alertas se verificaron en PubMed y en fuentes oficiales (FDA, CFR, ACOG, AAP, DEA y Congressional Research Service). Tratan estos temas:
  - las interacciones del CBD (CYP450, clobazam y valproato, hepatotoxicidad en los ensayos de Epidiolex);
  - el embarazo y la lactancia, y la adolescencia;
  - la conducción;
  - los comestibles y la intoxicación infantil;
  - la psicosis con THC de alta potencia, la adicción, la hiperémesis y los efectos cardiovasculares;
  - el cálamo;
  - el marco legal.

  El detalle está en `alertas.md`.

## Limitaciones
- El libro apenas trata la historia y la legalidad. El grafo recoge lo que dice y añade el contexto legal actual solo en las alertas.
- Las mezclas de sustrato, las recetas de aerosoles, las fórmulas de ungüentos y comestibles y los cálculos de potencia se mencionan sin reproducirlos.
- Las propiedades que el libro atribuye a cada cannabinoide y terpeno proceden sobre todo de estudios preclínicos o de la experiencia de la autora. **Las recomendaciones del libro no son guías clínicas vigentes.**
- El marco legal que describe el libro (EE. UU., 2023) ha cambiado y depende de cada jurisdicción. En muchos lugares, cultivar o elaborar cannabis con THC es ilegal.

## Archivos
- `grafo.json`: datos del grafo
- `grafo_sweet_cannabis_remedios.html`: visor interactivo
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`: exportaciones
- `stats.json`: cifras
- `alertas.md`: verificación de las alertas
- `README.md`: este archivo

> Contenido educativo; no sustituye consejo médico. No es una guía de cultivo ni de consumo de cannabis.
