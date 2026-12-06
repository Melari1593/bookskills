# Material Selections by a Hybrid Multi-Criteria Approach (D'Errico, 2015)

Grafo del libro: 4 capítulos, 26 secciones, 24 conceptos, 3 recursos y 61 prerrequisitos. Páginas impresas del índice original. La numeración de secciones y la red de prerrequisitos son interpretaciones pedagógicas. Resúmenes con palabras propias; no reproduce figuras ni tablas del libro. Abrir `grafo_derrico_qfd4mat.html` en el navegador.

| Archivo | Para qué |
|---|---|
| `grafo_derrico_qfd4mat.html` | Grafo interactivo: buscador, tres vistas, trazado de prerrequisitos |
| `grafo_derrico_qfd4mat.json` | Datos de origen, formato `grafo-de-libro` |
| `grafo_derrico_qfd4mat.graphml` | Gephi, Cytoscape, networkx |
| `grafo_derrico_qfd4mat_nodes.csv` | 57 nodos: id, label, tipo, bloque, página, resumen |
| `grafo_derrico_qfd4mat_edges.csv` | 119 aristas: contiene, presenta, usado_en, prerrequisito |

Los cuatro últimos se regeneran desde el JSON con:

```bash
python3 grafos/exportar_csv_graphml.py grafos/derrico-qfd4mat/grafo_derrico_qfd4mat.json grafos/derrico-qfd4mat/grafo_derrico_qfd4mat
```
