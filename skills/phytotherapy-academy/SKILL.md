---
name: phytotherapy-academy
description: "Curso autónomo de fitoterapia clínica, molecular e integrativa en español (24 semanas, 96 horas). Usa este contenido para estudiar, repasar, evaluar o preparar monografías, con atlas botánico, seguridad, extracción, farmacología de redes, MTC, etnobotánica y descubrimiento. No es un sistema clínico validado."
---
# Phytotherapy Academy v1.0.1

## Uso
- Para iniciar o continuar el curso, abre `academy.html`, elige ruta de énfasis y sigue la próxima actividad. El estado inicial es 0/24 semanas, a menos que se aporte un respaldo explícito.
- Lee `ACADEMY.md`, `curriculum-v0.1.md` y el módulo correspondiente. Evalúa los cuestionarios solo tras las seis respuestas; no anticipes sus soluciones si la persona quiere examen.
- Para revisar progreso, usa `python academy.py status --progress <respaldo explícito> --today AAAA-MM-DD`. No atribuyas notas o completitud sin evidencia. No inventes estado ni transfieras información de pacientes. Las prácticas y monografías son autoevaluadas, no certificadas.
- Para investigación y práctica abre el motor de cada etapa: atlas.html, molecular.html, safety.html, lab.html, network.html, discovery.html. Distingue datos públicos, bioensayos documentados, predicciones y simulaciones.
- Revisa siempre los criterios críticos. Una falta de seguridad no se compensa por puntaje; si un taxón o medicamento no se evalúa, no significa seguro. No propongas dosis, sustituciones ni diagnóstico con base en este material.
- Verifica fuentes clínicas y regulatorias vigentes ante preguntas reales; no extrapoles entre preparaciones, poblaciones, vías o especies. Usa solo casos ficticios para aprendizaje.
- La salida en grafo curricular no es evidencia clínica. Conserva relaciones de procedencia y diferenciar preparación, órgano, población, ensayo y alcance.

- Consulta las tres monografías modelo en el apartado Monografías modelo de `academy.html` o en `MONOGRAFIAS.md`. Son referencias educativas; no constituyen entregables del estudiante ni alteran el progreso.


## Laboratorio filogenómico de Artemisia
Para la monografía de *Artemisia annua*, usar [`artemisia-phylogenomics`](../artemisia-phylogenomics/SKILL.md). Abrir el notebook, revisar el árbol plastidial y sus limitaciones, y comparar las proteínas con sus accesiones NCBI. No inferir capacidad biosintética ni eficacia clínica de una similitud de secuencia. El grafo trazable está en `../artemisia-phylogenomics/assets/results/knowledge_graph.json`.
