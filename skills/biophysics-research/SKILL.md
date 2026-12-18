---
name: biophysics-research
description: Analiza sistemas biológicos mediante modelos físicos, mecanobiología, bioelectricidad, transporte y biomateriales. Diseña experimentos y simulaciones reproducibles para ingeniería tisular y medicina regenerativa.
---
# Biofísica aplicada

## Flujo obligatorio
1. Define pregunta, escala espacial y temporal, sistema biológico, hipótesis y resultado medible.
2. Selecciona mecanismos y ecuaciones de references/models.md; declara unidades SI, condiciones iniciales y de frontera, supuestos y parámetros desconocidos.
3. Busca literatura primaria y revisiones en PubMed y bases pertinentes. Verifica DOI, fecha, población y diseño. No inventes referencias. Distingue evidencia in vitro, animal y humana; no confundas asociación con causalidad.
4. Formula modelo mínimo y alternativas; realiza análisis dimensional, sensibilidad, incertidumbre y comparación con controles.
5. Si procede ejecuta scripts/model.py; informa parámetros, resultados y límites. No presentes simulaciones como validación experimental.
6. Entrega pregunta, evidencia, modelo, resultados, protocolo conceptual, controles, limitaciones y próximos pasos.

## Modos
- analyze: mapa de mecanismos y escalas.
- simulate: modelo numérico con verificación y sensibilidad.
- biomaterial: matriz de propiedades, métodos de caracterización y criterios de selección.
- scaffold: geometría, porosidad, conectividad, transporte, resistencia y restricciones de fabricación; no declarar imprimibilidad sin comprobar malla.
- mechanobiology: integrinas, FAK, RhoA, YAP/TAZ, PIEZO, LINC y cromatina.
- bioelectricity: potenciales, canales, conductividad y límites del modelo.
- experiment: hipótesis, grupos, controles, variables, replicación, análisis y criterios de aceptación.
- graph: JSON con nodos id/type/label y aristas source/target/relation/evidence; separar hipótesis de relaciones verificadas.

## Integración
Si están disponibles, combinar con biotech-research, biotextile-engineering, biophilic-biodesign y herramientas de grafos. No asumir que están instaladas. Priorizar aplicaciones en hidrogeles, micelio, celulosa bacteriana, andamios TPMS, asma y cáncer tiroideo según la pregunta.

## Seguridad y rigor
No extrapolar rigidez de cultivo a prescripción clínica. Para tejidos humanos, considerar biocompatibilidad, esterilidad, ética y regulación. No presentar bioelectricidad experimental como terapia establecida. Las fuentes no verificadas deben identificarse explícitamente.

## Grafo científico v0.2.0
Consultar graphs/biophysics-knowledge-graph.json antes de formular rutas mecanísticas. Usar scripts/graph.py para búsqueda, vecinos, rutas dirigidas y vacíos. Una ruta no demuestra causalidad; conservar status y evidence de cada arista. Todas las referencias iniciales están pendientes de verificación bibliográfica. Las conexiones del grafo global son afinidades entre skills, no evidencia científica.
