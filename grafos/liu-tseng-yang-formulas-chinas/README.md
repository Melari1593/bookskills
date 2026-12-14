# Fórmulas chinas de Liu, Tseng y Yang como grafo

**Libro:** *Chinese Herbal Medicine: Modern Applications of Traditional Formulas*, de Chongyun Liu y Angela Tseng con Sue Yang. CRC Press, Boca Raton, 2005 (copyright 2004).

## Qué cubre
- **48 capítulos** (introducción y los 47 capítulos del libro), **150 secciones**, **148 ítems** (79 fórmulas `f_`, 34 hierbas, hongos o minerales `p_` y 35 patrones o conceptos `c_`), **6 recursos** (apéndices e índices) y **479 relaciones de prerrequisito**.
- **17 alertas de seguridad** verificadas (detalle en `alertas.md`).
- **7 bloques:** Fundamentos · Pulmón y exterior · Bazo y estómago · Hígado y vesícula · Corazón y riñón · Enfermedades occidentales · Tabla de hierbas.
- Parte I (cap. 1-10): fórmulas núcleo por síndrome zang fu, con sus hierbas y el patrón que tratan. Parte II (cap. 11-27): unos 190 trastornos de la medicina occidental agrupados por sistema, enlazados con las fórmulas de la Parte I que el libro recomienda. Parte III (cap. 28-47): categorías de la tabla de hierbas.
- Cada fórmula tiene, en `formula`: hierbas principales · acción en MTC · indicaciones según el libro. Cada fórmula requiere sus hierbas y el patrón que trata.

## Metodología
Texto extraído del PDF (1191 páginas, 14 con OCR). Se leyeron la introducción y el índice, la estructura de síndromes de cada capítulo y las entradas de las fórmulas núcleo. La composición de las fórmulas se sacó de forma semiautomática de sus encabezados (solo nombres, sin dosis). Para la Parte II, las fórmulas de cada sección salen de las recomendaciones del libro para los trastornos de ese grupo, ordenadas por frecuencia. Las páginas son las impresas (PDF − 17); en la introducción no se indica página. Los textos están redactados con palabras propias y se validaron contra copias literales.

## Limitaciones
- No se cubren todas las fórmulas: el libro tiene varios cientos, entre núcleo y relacionadas, y aquí se eligieron las más representativas y las más citadas en la Parte II. La tabla de más de 640 hierbas solo se resume por categorías.
- La tabla de hierbas sale fragmentada en columnas en la extracción; la asignación de algunas hierbas a su subcategoría es aproximada.
- Las secciones de la Parte II que agrupan varios trastornos pueden mezclar fórmulas de trastornos vecinos; algunas coincidencias incluyen variantes de la fórmula, como Tao Hong Si Wu Tang en Si Wu Tang.
- El libro es de 2004-2005: sus recomendaciones no son guías clínicas vigentes y omite riesgos hoy bien documentados (ácido aristolóquico, interacciones con warfarina, neumonitis por Xiao Chai Hu Tang con interferón).

## Archivos
`grafo.json` (datos), `grafo_*.html` (visor interactivo), `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml`, `stats.json`, `alertas.md`, `README.md`.

**Aviso:** contenido educativo; no sustituye consejo médico.
