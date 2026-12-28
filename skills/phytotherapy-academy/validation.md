# Verificación local de v0.2
Fecha: 2026-12-27.

| Comprobación | Resultado |
|---|---|
| Recompilación de atlas y exportaciones | Correcta |
| Validaciones unitarias (12) | 12/12 aprobadas |
| JavaScript (node --check) | Correcto |
| Lógica de UI con DOM simulado (búsqueda, filtro, grafo, selección, cuestionario y fuentes) | Aprobada |
| Integridad de GraphML y CSV | Comprobada por pruebas unitarias |
| Prueba visual con Chromium real | Pendiente: lanzador instalado pero ejecutable real inexistente en el entorno |
| Evaluación completa de evidencia clínica y vigencia de registros locales | Fuera del alcance; se consultaron fuentes seleccionadas y se marcaron incertidumbres |

Las pruebas de software validan consistencia y comportamiento simulado, no la validez de una intervención clínica ni la precisión de una ilustración. No confundir la prueba DOM simulada con una prueba del navegador real. No hubo publicación ni pruebas de CI.

## Nueva validación v0.3 (2026-12-27)
- Consulta efectiva de PubChem, ChEMBL y PubMed E-utilities; seis identidades verificadas contra InChIKey. Se recuperaron 10 actividades dentro del filtro y 18 resultados de búsqueda (16 PMIDs únicos). El grafo combinado tiene 279 nodos y 254 aristas. Los 159 nodos/170 aristas previos se conservaron.
- 24 pruebas unitarias aprobadas (12 anteriores y 12 nuevas): referencias, identidad, error de conexión, preservación de evidencias, reproducibilidad, HTML y fuentes. Pruebas JavaScript de ambos visores aprobadas con DOM simulado.
- Pruebas visuales de Chromium incluidas pero no ejecutadas: la instalación disponible no contiene el binario y el intento de descargarlo no tuvo éxito. No se afirma validación visual.
- No se publicó en GitHub ni se ejecutó CI. No se hizo revisión de textos completos, análisis de causalidad, validación clínica ni predicción de indicaciones.

## Validación v0.4 (2026-12-27)
- 27 reglas curadas, 4 taxones con cobertura parcial y 6 brechas; 17 fuentes. Reglas de prioridad y evidencia independientes.
- 41 pruebas Python aprobadas (24 anteriores y 17 nuevas). Casos docentes, preparación desconocida, alias, límite de edad, ausencia de coincidencia, señal incierta, fuente inválida, integridad y conservación de grafo, instantánea FAERS y sincronización JSON/HTML.
- Las tres pruebas de interfaz JavaScript con DOM simulado pasaron, incluida la resolución de los 7 escenarios de seguridad. No se verificó renderizado en navegador real: Chromium local carece del binario ejecutable. Se incluye prueba opcional.
- Consulta openFDA ejecutada y respuesta agregada almacenada; no se recuperó información individual, incidencia ni causalidad. No se envían reportes, no hay integración clínica, no se publicó en GitHub, no se ejecutó CI.

## Validación v0.5 (2026-12-28)
- 58 pruebas Python aprobadas (41 anteriores, 17 nuevas) y cuatro suites JavaScript con DOM simulado; verificación de paridad Python/JS para los tres lotes, datos inválidos, rango de calibración, certificados y búsqueda.
- Grafo integrado 418 nodos y 467 aristas; capa v0.4 preservada. Fuentes institucionales: 7. 8 ejercicios, 3 lotes y 3 certificados sintéticos.
- Se verificó que el simulador de seguridad invalida el resultado al editar taxón, preparación, medicación, edad o contextos (regresión DOM para cambio de taxón y medicamento); no se modificaron sus reglas.
- Comprobación visual real, publicación en GitHub y CI pendientes. No se han realizado mediciones, validación clínica/analítica, fabricación o evaluación regulatoria.

## Validación v0.6 (2026-12-28)
- Consultas reales: 13 registros UniProtKB humanos exactos (release 2026_04) y 12 respuestas Reactome de mapeo exitosas concordantes; un HTTP 404 (CCNB3). 25 respuestas guardadas con SHA-256; 79 vías únicas y 128 pares proteína–vía. No se interpreta la brecha como ausencia biológica.
- 75 pruebas Python aprobadas (58 previas, 17 nuevas) y 5 suites DOM simuladas; 18 perfiles JS/Python idénticos, filtros, caso no humano y comentario de validez, ruta vacía, fórmula documental, solapamiento y fuentes.
- Grafo 548 nodos y 631 relaciones. Conserva íntegro el grafo v0.5 y no eleva eficacia/seguridad ni atribuye vínculos compuesto-vía a la fórmula.
- No validación visual real (ejecutable Chromium ausente), publicación ni CI; no ensayos nuevos, revisión sistemática, inferencia clínica o de sinergia.

## Validación v0.7 (2026-12-28)
- 9 registros PubChem (6 identidades previas exactas, 3 comparadores por nombre); 3 BioProjects con acceso y taxón exactos. 15 respuestas API con SHA-256 verificadas; cuatro símbolos génicos de literatura (sin acceso de secuencia individual).
- 5 señales LC-MS, 3 cultivos y 4 cribados, todos ficticios; 9 ejercicios. Grafo integrado 612 nodos y 696 relaciones.
- 94 pruebas Python aprobadas (75 anteriores +19 nuevas) y seis suites de lógica DOM simulada; paridad de 5 señales, 3 cultivos, 4 cribados y 10 similitudes; celdas de notebook ejecutadas con Python (no Jupyter).
- No prueba visual real de navegador (Chromium no disponible), no CI ni publicación. No se realizó identificación experimental, análisis genómico de secuencias, validación analítica o clínica.

## Validación v1.0 (2026-12-28)
- 12 módulos, 24 semanas, 96 horas planificadas, 72 ítems formativos, 22 críticos; 4 rutas de énfasis; estado inicial vacío. Grafo ampliado a 725 nodos y 847 aristas con alcance curricular separado.
- 113 pruebas Python (94 anteriores + 19 nuevas) y 7 suites de lógica DOM simulada. Seis fixtures sintéticos comprueban paridad Python/JS: estado inicial, avance, bloqueo crítico, portafolio, ponderación y criterio final. Se ensayó exportación, importación validada y confirmada, persistencia simulada y borrado confirmado. No prueba de almacenamiento en navegador real.
- No validación visual real (Chromium ejecutable ausente), no publicación ni CI. No evaluación docente ni clínica de una persona real. Las pruebas verifican software y consistencia curricular, no eficacia educativa ni clínica.
