# Phytotherapy Academy v1.0.1 — academia adaptativa de formación autónoma
28 diciembre 2026 · Español · 12 módulos, 24 semanas, 96 horas de trabajo planificado.

## Empezar
Descomprime el ZIP, abre **academy.html** en un navegador moderno. El curso y los cuestionarios funcionan offline. La edición independiente contiene currículo, cuestionarios, estado y grafo, pero los enlaces a los laboratorios anteriores requieren la carpeta descomprimida. Los enlaces a publicaciones y bases de datos requieren conexión. El programa conserva las 24 semanas de v0.1 y las capas v0.2–v0.7; no convierte todos los núcleos docentes en nuevas revisiones sistemáticas ni sustituye el programa original.

**Ruta principal:** farmacognosia → fitoquímica → tecnología farmacéutica → evidencia y seguridad → digestivo → respiratorio → cardiometabolismo → neurofitoterapia → salud femenina → dermatología → MTC/etnobotánica → biotecnología y proyecto. Cada semana incluye objetivos, núcleo, lectura, práctica y producto tal como se definieron en v0.1, además de enlace al laboratorio apropiado. Distribución prevista por semana: 75 min teoría, 60 lectura, 75 práctica y 30 reflexión.

**Énfasis opcionales:** clínica y seguridad; biotecnología e investigación; ingredientes y dermocosmética; curso general. Se pueden visitar todos los contenidos, pero ninguna ruta omite prerrequisitos ni criterios de dominio. Se preservan recursos Bookskills ya documentados en el currículo original y fuentes técnicas de las versiones posteriores. No se hizo nueva auditoría de todas las monografías.

## Motor adaptativo
- El programa comienza vacío, sin práctica ni evaluación previa atribuida al estudiante.
- Cada semana: realizar producto y revisar la rúbrica orientativa (identidad/contexto 20, método/razonamiento 30, fuentes/límites 30, comunicación 20). Registrar el puntaje **autoasignado tras revisar el trabajo**. Al menos 80/100 y, si corresponde, confirmar revisión de seguridad.
- Cada módulo: seis preguntas originales con cuatro alternativas. 72 preguntas en total, tres por semana, 22 críticas. Se muestran respuestas y explicación tras enviar las seis; meta ≥80 (5/6 o más), y **ningún error crítico**. La evaluación es formativa de libro abierto, no un examen supervisado; las respuestas se incluyen localmente. Los ítems están vinculados a semana y lecturas. La persona puede repetir y se guarda último intento, número de intentos y fecha. Una respuesta incorrecta en criterio crítico impide aprobar aunque el promedio lo permita.
- Dominio de módulo: prerrequisito previo dominado, las dos prácticas ≥80 y seguridad cuando aplica, mini-evaluación aprobada. El motor propone primero la práctica pendiente, después quiz o repaso según errores. Un nuevo intento reemplaza la nota anterior; si deja de cumplir criterios, se recalcula la ruta.
- Repaso espaciado: si un módulo está dominado, se muestra revisión sugerida a partir de 7 días desde su último quiz; no hay notificaciones, conexión ni algoritmo de tutoría generativo. El énfasis indica módulos opcionales de especial interés, no un diagnóstico.
- Proyecto final: 3 monografías con identidad, calidad, evidencia, seguridad, trazabilidad; y un proyecto con grafo ≥20 relaciones, matriz de seguridad, hipótesis falsable y defensa. Formularios de autoevaluación con pesos del currículo (15/20/25/25/15 para monografía; 20 cada criterio para proyecto). Seguridad del criterio ≥80 y revisión explícita obligatoria, además de puntaje ≥80.
- Calificación global del currículo: 20% mini-evaluaciones, 30% prácticas, 20% monografías, 30% proyecto. Se calcula solamente cuando existen los 12+24+3+1 registros; no convierte faltantes en cero. Dominio autoevaluado requiere todas las etapas y criterios; no es acreditación, título ni validación de competencia clínica.

## Privacidad y progreso
Estado local con esquema `1.0.0`: ruta, puntajes, opciones de cuestionarios, fechas, intentos y revisión de seguridad. No envía datos a servidores. No almacena nombre, respuestas abiertas, documentos ni información de paciente. No se modifica el archivo ZIP: cambios viven en localStorage cuando el navegador lo permite. En una vista de archivo que lo bloquee, se conserva solo durante la sesión; usa respaldo JSON. Al cambiar de dispositivo, genera/descarga respaldo y, en la otra copia del curso, pégalo en el formulario e importa con confirmación. La importación valida estructura, valores y fechas (2000–2099), vuelve a calcular las notas a partir de las respuestas, no acepta puntajes de quiz incluidos por terceros. Los respaldos son autoevaluados y editables, no certificados con firma. El borrado exige confirmación; un registro local ilegible no se sobrescribe automáticamente.

## Proyecto y recursos
Abre **Monografías modelo** en academy.html o lee [MONOGRAFIAS.md](MONOGRAFIAS.md) para consultar ejemplos completos de jengibre, caléndula e hipérico, tabla de evidencia, caso ficticio y plantilla según los cinco criterios de la rúbrica. Los ejemplos no rellenan el portafolio ni modifican la nota. Se mantiene el esquema de progreso 1.0.0 y la compatibilidad con respaldos originales.

`data/plantilla_portafolio.csv` es un índice editable de entregables de 24 semanas, 3 monografías y proyecto con columnas para evidencia, reflexión y fuente. Úsalo en privado; no incluye datos personales ni campos clínicos. Las semanas no exigen preparar, administrar productos, realizar experimentos con personas o recolectar especies.
`data/academy.json` registra módulos, semanas, preguntas, lecturas, pesos y rutas; `data/quiz_bank.txt` es fuente reproducible del banco. `academy_graph.json/.graphml` añade nodos de semanas, módulos, preguntas y prerrequisitos al grafo existente sin modificar relaciones de investigación. Todas las aristas nuevas tienen alcance curricular, no científico. Nunca incorpora progreso personal.

## Comandos
```sh
python data/build_academy.py
python academy.py validate
python academy.py build
python academy.py status --progress data/progress_template.json --today 2026-12-28
python -m unittest discover -s tests -p 'test_*.py'
node tests/academy_ui.cjs
```
Para revisar un respaldo real, suministra su ruta a `--progress`. El motor CLI solo lee ese archivo; no lo altera. Las pruebas verifican normalización de estado, puntajes, bloqueo de seguridad, revisión, ponderaciones, integridad y paridad entre Python y JS. Se incluyen escenarios ficticios como fixtures de prueba, que jamás se cargan por defecto.

## Referencias y límites
El curso original y las versiones anteriores conservan enlaces y fechas de consulta de Kew, EMA/HMPC, NCCIH, OMS, INVIMA, PubChem, ChEMBL, UniProt, Reactome, NCBI y literatura primaria. Para criterios de uso tradicional, interacciones de hipérico, farmacovigilancia y registro colombiano se verificaron también las páginas oficiales el 28-12-2026 (ACA-S01–04 en el visor). Las reglas médicas son ejercicios de razonamiento prudente, no atención clínica. No se valida el contenido para prescripción ni se publica legalmente por entregar un archivo.
