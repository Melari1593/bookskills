# Guías de medicina interna 2026–2027

Grafo de guías clínicas de cardiología, diabetes, asma, EPOC y hematología. Se construyó desde las guías oficiales, PubMed y revisiones publicadas, no desde un libro. Corte: 29 de diciembre de 2026.

- **Grafo:** [`grafo-guias-medicina-interna.html`](grafo-guias-medicina-interna.html). Tiene 21 guías, 106 nodos y 222 enlaces. Abre sin servidor, pero necesita internet para cargar D3.
- **Resumen en texto:** [`resumen-guias.txt`](resumen-guias.txt). Contiene las guías y los nodos nuevos o actualizados, por especialidad.

El HTML tiene una vista por especialidad, buscador y un filtro «Solo nuevo o actualizado».

## Guías incluidas

| Especialidad | Nuevas o actualizadas | Sin cambios |
|---|---|---|
| Cardiología | ESC falla cardíaca 2026, ESC/ERA cardiovascular y ERC 2026, ESC rehabilitación 2026, ACC/AHA dislipidemia 2026, AHA/ACC embolia pulmonar 2026, CKM 2026, ACC/AHA prevención primaria 2026 | AHA/ACC hipertensión 2025, ESC/EAS lípidos 2025, ESC fibrilación auricular 2024, KDIGO ERC 2024 |
| Diabetes | ADA 2027 | |
| Asma | | GINA 2026 |
| EPOC | GOLD 2027 | |
| Hematología (ASH 2026) | Ferropenia, PTI, aplasia medular, amiloidosis AL, mielofibrosis, LLA en adolescentes y jóvenes, trombosis pediátrica (con ISTH) | |

## Nivel de verificación

| Nivel | Significado |
|---|---|
| A | Texto oficial leído: documento, resumen ejecutivo o resumen de revisiones |
| B | Extracto o revisión publicada, no el documento completo |
| C | Solo se confirmó que la guía existe; contenido sin leer |

## Límites

- **Nivel C:** no se leyeron las recomendaciones de ESC/ERA cardiovascular y ERC, ESC rehabilitación ni ACC/AHA prevención primaria.
- **Nivel B:** GOLD 2027, ESC falla cardíaca, dislipidemia y embolia pulmonar. Verificar las cifras en la guía. La ESC publicó una corrección de falla cardíaca el 21 de diciembre de 2026.
- **Fuera del grafo:** mieloma, linfoma, drepanocitosis y trombosis venosa de adultos de la ASH.
- Las etiquetas `[integración]` y `[fuera de la guía]` marcan lo que no afirma la fuente.
- Es una síntesis con palabras propias para estudio y consulta. No reemplaza la guía ni el juicio clínico. Confirmar registro INVIMA y cobertura en Colombia.

## Archivos

- `grafo.json`: nodos (`id`, `label`, `type`, `esp`, `est`, `nivel`, `txt`, `antes`, `ahora`, `link`) y enlaces (`[origen, destino, relación]`). No usa el formato de `grafo-de-libro`.
- `plantilla.html`: página y lógica.
- `construir.py`: valida los datos y genera el HTML y el resumen. Ejecutarlo después de editar `grafo.json`:

```bash
python3 grafos/guias-medicina-interna-2026/construir.py
```
