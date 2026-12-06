# Topological Defect Propagation to Classify Knitted Fabrics (Shimamoto et al., 2025)

Grafo del paper [arXiv:2506.22369v1](https://arxiv.org/abs/2506.22369) [cond-mat.soft]: 9 secciones más el apéndice, 27 apartados, 23 conceptos, 4 figuras de referencia y 73 prerrequisitos. Páginas impresas del PDF. El paper no numera sus apartados: la numeración (`I.1`, `VIII.3`) y la red de prerrequisitos son interpretaciones pedagógicas. Resúmenes con palabras propias; no reproduce figuras ni ecuaciones. Abrir `grafo_amimono_topologia.html` en el navegador.

| Archivo | Para qué |
|---|---|
| `grafo_amimono_topologia.html` | Grafo interactivo: buscador, tres vistas, trazado de prerrequisitos |
| `grafo_amimono_topologia.json` | Datos de origen, formato `grafo-de-libro` |
| `grafo_amimono_topologia.graphml` | Gephi, Cytoscape, networkx |
| `grafo_amimono_topologia_nodes.csv` | 64 nodos: id, label, tipo, bloque, página, resumen |
| `grafo_amimono_topologia_edges.csv` | 130 aristas: contiene, presenta, usado_en, prerrequisito |

Los cuatro últimos se regeneran desde el JSON con:

```bash
python3 grafos/exportar_csv_graphml.py grafos/amimono-topologia/grafo_amimono_topologia.json grafos/amimono-topologia/grafo_amimono_topologia
```
