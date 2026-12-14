# Healing Herbal Infusions — grafo de conocimiento

**Libro:** *Healing Herbal Infusions: Simple and Effective Home Remedies for Colds, Muscle Pain, Upset Stomach, Stress, Skin Issues and More*, de Colleen Codekas (Page Street Publishing, 2018).

## Qué cubre
- 10 capítulos, 98 secciones, 174 ítems, 449 prerrequisitos, 12 alertas de seguridad y 2 apéndices.
- 7 bloques: Fundamentos y perfiles · Inmunidad · Dolor y primeros auxilios · Dolencias comunes · Digestión · Bienestar, piel y cabello · Madre e hijo.
- Ítems: 65 plantas (`p_`), 76 recetas (`r_`: tés, tinturas, amargos, mieles, oximel, vinagres, jarabes, electuario, gliceritos, aceites, ungüentos, bálsamos y mantecas), 23 técnicas (`t_`) y 10 conceptos (`c_`).
- Cada receta requiere las plantas y las técnicas que usa; las técnicas encadenan sus propios prerrequisitos (p. ej., ungüento → aceite infusionado en frío + ceras y mantecas + baño maría). No se copian cantidades ni pasos.
- Complementa la skill `healing-herbal-infusions/` del repo, que ya contiene capítulos y la carpeta `evidencia/`.

## Metodología
- Texto extraído del EPUB (98 secciones, sin paginación: se omite `page`). Sin OCR.
- Numeración propia: capítulo 0 (introducción), 1 (fundamentos, 15 secciones según el índice), 2–8 (una sección por receta, en el orden del libro) y 9 (perfiles de plantas agrupados alfabéticamente en 6 secciones).
- Las plantas sin ficha propia en el libro (fenogreco, aloe, picea, hierbabuena) se definen en la receta donde aparecen.
- Resúmenes redactados con palabras propias; las afirmaciones terapéuticas se atribuyen a la autora.
- Alertas verificadas con fuentes (EMA/HMPC, NCCIH, Cochrane, LiverTox, LactMed, MedlinePlus); detalle en `alertas.md`.

## Limitaciones
- No se cubren agradecimientos, boletín, índice detallado ni consejos de regalo o de uso culinario.
- Las recomendaciones del libro no son guías clínicas vigentes; varias afirmaciones de eficacia no están respaldadas por evidencia sólida.
- Las edades mínimas y dosis infantiles son las del libro y no se reproducen.

## Archivos
- `grafo.json` — datos del grafo.
- `grafo_healing_herbal_infusions.html` — visualización interactiva.
- `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml` — exportaciones.
- `stats.json` — cifras.
- `alertas.md` — tabla de verificación de alertas.

> Contenido educativo; no sustituye consejo médico.
