# Mocktails: dos libros como grafo

[`grafo_mocktails.html`](grafo_mocktails.html) es el mapa interactivo de dos libros de bebidas sin alcohol:

- **Libro A:** Kathrin Narrell, *Mocktails: Modern Recipes of Fresh Non-Alcoholic Mocktails, Lemonades, and Other Drinks to Make at Home* (2021). Capítulo 1 (por qué elegir mocktails), capítulo 2 (herramientas, técnicas e ingredientes) y 70 recetas: 30 mocktails, 20 limonadas y 20 smoothies.
- **Libro B:** Dominique Sauvages, *Mocktails, jus, smoothies, milk-shakes & Co. 100 recettes inratables* (Mango, 2015). 100 recetas: 36 mocktails, 29 smoothies y jugos, 26 milk-shakes y 9 bebidas caseras, con equivalencias y tres índices por fruta.

El grafo tiene 10 capítulos, 196 secciones, 25 técnicas y bases, 14 alertas de evidencia y 5 tablas o índices. Tiene buscador, tres vistas (capítulos, técnicas y alertas, completo), "Trazar prerrequisitos" y el recuadro «Atención» en cada alerta.

## Cómo se conecta

- Cada receta de los dos libros enlaza la sección del libro A que presenta su técnica (licuadora, sirope, burbujas, cítricos, hierbas, fruta congelada, coctelera, colador…). El enlace entre libros es una interpretación.
- Cada receta enlaza las alertas del capítulo Z que le aplican. Las alertas se asignaron por palabras clave de los ingredientes; se revisaron a mano las de cafeína y frutos secos.
- Los libros no numeran las secciones: la numeración (A3.1, B2.4…) es del grafo. El capítulo 3 del libro A se dividió en A3 (mocktails), A4 (limonadas) y A5 (smoothies).
- Los resúmenes de receta se generaron con los ingredientes y la técnica detectados; no copian el texto de los libros.

## Alertas (capítulo Z, verificadas en PubMed el 2026-11-28)

| Sección | Alerta | Recetas o secciones que la enlazan |
|---|---|---|
| Z.1 | Pomelo e interacciones con fármacos | 9 |
| Z.2 | Azúcar y jugos | 128 |
| Z.3 | Miel en menores de 12 meses | 20 |
| Z.4 | Cafeína en tés, café y cacao | 18 |
| Z.5 | Bebidas que imitan cócteles y recuperación | 35 |
| Z.6 | Kombucha, amargos y "sin alcohol" con trazas | 4 |
| Z.7 | Acedera, espinaca, ruibarbo y remolacha: oxalato | 12 |
| Z.8 | Espirulina | 1 |
| Z.9 | Canela cassia y cumarina | 11 |
| Z.10 | Cúrcuma con pimienta | 1 |
| Z.11 | Alérgenos | 23 |
| Z.12 | Hibisco (jamaica) | 1 |
| Z.13 | Afirmaciones de salud | 6 |
| Z.14 | Huevo en batidos | 2 |

El texto completo y las fuentes con DOI están en [`alertas.json`](alertas.json). El log de búsqueda está en [`log_busqueda.md`](log_busqueda.md).

## Archivos

| Archivo | Contenido |
|---|---|
| `grafo_mocktails.html` | Mapa interactivo (plantilla con recuadro «Atención», d3 desde cdnjs) |
| `grafo_mocktails.json` | Datos del grafo |
| `alertas.json` | Texto de cada alerta por id de nodo |
| `log_busqueda.md` | Búsquedas en PubMed con fecha, query y artículos usados |
| `extraer.py` | Extrae las recetas de los textos de los EPUB (`parsed.json`) |
| `construir.py` | Construye `grafo_mocktails.json` desde `parsed.json` |
