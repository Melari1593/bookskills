# biophysics-research v0.2.0
Skill en español. Copiar la carpeta a la ubicación de skills compatible con el agente. Invocar `$biophysics-research` cuando el entorno admita skills.

Ejemplos:
- `$biophysics-research scaffold: hidrogel para cartílago`
- `$biophysics-research mechanobiology: remodelación bronquial en asma`
- `$biophysics-research experiment: caracterización de micelio y celulosa bacteriana`

Python 3, sin dependencias externas:
`python scripts/model.py test`
`python scripts/model.py diffusion 1e-10 3600` (distancia RMS unidimensional en m)
`python scripts/model.py nernst 140 5 1` (voltios)
`python scripts/model.py creep 100 1000 500 2` (deformación)
`python scripts/model.py flow 0.001 100 0.001 0.1` (m³/s)

Versión inicial: modelos analíticos y guía de investigación, no motor FEM ni simulador molecular completo. Sin validación clínica ni revisión sistemática.

## Grafo v0.2.0
48 nodos y 48 relaciones dirigidas. Consultas sin dependencias:

```sh
python scripts/graph.py validate
python scripts/graph.py search mycelium
python scripts/graph.py neighbors stiffness
python scripts/graph.py path stiffness PIEZO1
python scripts/graph.py gaps
```
Las rutas representan conexiones conceptuales, no pruebas causales. Referencias pendientes de verificación; no validación clínica. El grafo conserva los modelos analíticos de v0.1.0.
