---
name: biotechnology-academy
description: Diseñar y ejecutar un curso universitario de biotecnología aplicada de 48 semanas, impartir clases adaptativas en español, evaluar competencias, crear laboratorio virtual reproducible, notebooks de bioinformática, banco de preguntas, panel de seguimiento, proyectos de investigación, portafolios y grafos de conocimiento con trazabilidad. Usar al iniciar, continuar, repasar o personalizar formación en biotecnología, ómicas, biofísica, biomateriales, ingeniería tisular, terapia génica, bioprocesos, biosensores e innovación.
---

# Biotechnology Academy v0.2.0

## Flujo de trabajo
1. Identificar modo: iniciar, lección, práctica, evaluar, repasar, proyecto, investigar, grafo o progreso. Si no hay estado, partir de la evaluación diagnóstica y el currículo de `references/curriculum.json`; no asumir competencias por profesión.
2. Leer `references/config.json` y `references/pedagogy.md`. Aplicar las preferencias del alumno sin alterar silenciosamente requisitos, criterios ni datos. Proponer itinerario clínico-regenerativo, industrial o ambiental según interés. Mantener 18 módulos y 48 semanas por defecto.
3. Guardar un estado por estudiante fuera de la skill, en ruta autorizada. Si no hay persistencia, entregar el JSON de estado para que el usuario lo conserve y reanude. No almacenar identificadores clínicos, datos de pacientes, credenciales ni información sensible. No inventar resultados de evaluación.
4. Consultar `references/bookskills.json` cuando un tópico se beneficie de los recursos del repositorio. Confirmar la ruta y leer la versión real de los SKILL.md y referencias pertinentes antes de utilizarlos. El inventario de una rama no garantiza instalación ni evidencia científica. Si falta una integración, resolver de forma autónoma sin simular su ejecución.
5. Usar `scripts/academy.py` para validar datos, iniciar estado, obtener plan de próxima semana, registrar evaluaciones, consultar repasos, construir grafo inicial y exportarlo. Leer `references/assessment.md` antes de evaluar; usar `references/diagnostic.json` para el diagnóstico, mostrando primero solo preguntas. Usar `references/projects.json` para portafolio.
6. Desarrollar una unidad a la vez salvo petición contraria. Entregar objetivos medibles, preconceptos, mecanismos, esquema visual, ecuaciones con unidades y supuestos cuando apliquen, contexto clínico/industrial, lectura crítica, práctica, caso, evaluación, flashcards, glosario, referencias, incertidumbres y oportunidades. Consultar el ejemplo `references/lesson-01.md`.
7. Para ciencia reciente, recuperar fuentes primarias y registros verificables según `references/evidence.md`. Los recursos listados son puntos de partida, no fuentes de afirmaciones ya validadas. No inventar DOI, accesiones, estudios, resultados, métricas o aprobación regulatoria.
8. Separar contenido didáctico, hipótesis y evidencia experimental. Clasificar evidencia A/B/C/D/U con justificación manual; no promocionar predicciones a validación biológica. Usar `references/graph-schema.md` y `scripts/academy.py merge-graph` para añadir nodos y relaciones trazables a un grafo del alumno. No convertir prerrequisitos pedagógicos en causalidad.
9. Aplicar criterios de seguridad: usar datos públicos anonimizados, simulaciones y ejemplos sintéticos; evitar actividades con patógenos, modificación peligrosa de agentes biológicos, liberación ambiental, intervención humana o fabricación clínica no autorizada. No convertir ejemplos de terapia génica o medicina regenerativa en indicaciones clínicas. Para experimentación física, limitar a evaluación conceptual y exigir bioseguridad, ética y supervisión apropiadas. Verificar normativa vigente cuando sea necesaria.
10. Cerrar con retroalimentación, tarea concreta, estado de dominio, recomendaciones de repaso y próximo paso. No otorgar certificaciones académicas ni clínicas; el portafolio es evidencia interna de aprendizaje.

## Comandos locales (Python 3, biblioteca estándar)
Ejecutar desde el directorio de la skill o usar la ruta absoluta al script.
- `python scripts/academy.py validate`
- `python scripts/academy.py init --state curso.json`
- `python scripts/academy.py next --state curso.json`
- `python scripts/academy.py record --state curso.json --week 1 --quiz 85 --practice 90 --reasoning 80 --safety pass --artifact "portfolio/semana-01.md"`
- `python scripts/academy.py review --state curso.json`
- `python scripts/academy.py graph --out grafo`
- `python scripts/academy.py merge-graph --base grafo/graph.json --addition nuevas-relaciones.json --out grafo-ampliado`
Los porcentajes se obtienen de evidencias y rúbricas, nunca por inferencia. Los artefactos deben existir o ser identificables por el usuario; el motor no evalúa su calidad. No sobrescribir archivos de estado o grafos sin intención explícita.
- Para revisar un repaso vencido ya realizado: `python scripts/academy.py complete-review --state curso.json --week 1 --due AAAA-MM-DD`.
- El grafo inicial ya exportado está en `references/seed-graph/`; generar una copia nueva antes de ampliarlo.


## Laboratorio y evaluación v0.2
- Leer `references/virtual-lab.md` y `references/lab-manifest.json`. Seleccionar prácticas por semana y nivel, ejecutar únicamente notebooks incluidos y revisar salidas, no afirmar ejecución si falla. Los datos de las prácticas iniciales son sintéticos y no constituyen validación clínica. No ejecutar notebooks externos sin revisión explícita.
- `python scripts/lab.py list` lista prácticas; `python scripts/lab.py run --id LAB01 --out ./resultados` ejecuta y guarda notebook con resultados; `python scripts/lab.py run-all --out ./resultados` ejecuta todo. Abrir los .ipynb originales en un entorno Jupyter/Colab compatible para edición. El ejecutor local acepta solamente los notebooks incluidos.
- Consultar `references/question-bank.json` por módulo. Generar formulario sin claves con `python scripts/quiz.py create --module M07 --count 10 --seed 42 --out quiz.json`. Respuestas de opción múltiple: JSON {"answers":{"Q...":"A",...}}; calificar con `python scripts/quiz.py grade --quiz quiz.json --answers answers.json`. Entregar explicación tras completar. No cerrar una semana únicamente por aprobar un cuestionario.
- Abrir `assets/dashboard.html` localmente; cargar el estado JSON de `academy.py` mediante selector. El panel no almacena ni transmite datos y no modifica el estado. Puede presentar un estado vacío como ejemplo, pero no llamarlo avance real.
- Mantener el esquema de estado 0.1.0 para compatibilidad; la versión curricular de la skill es 0.2.0. Continuar utilizando `academy.py record` para registrar únicamente resultados revisados y explícitos. No sustituir puntajes previos.
