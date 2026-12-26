# Laboratorio virtual v0.2

Los ocho laboratorios son ejercicios computacionales autónomos basados en datos sintéticos explícitos. No representan secuencias biológicas reales, cohortes clínicas, ensayos ni resultados publicados.

## Flujo
1. Identificar semana y objetivo en lab-manifest.json, revisar la pregunta y la procedencia de los datos.
2. Ejecutar el notebook incluido con scripts/lab.py (Python 3 y biblioteca estándar). El ejecutor usa un proceso separado con tiempo límite, no es un entorno aislado de seguridad. No acepta rutas aportadas por el usuario ni ejecuta notebooks descargados o no revisados.
3. Alternativamente abrir el archivo .ipynb de assets/notebooks en Jupyter o en Colab con kernel Python 3. No se necesitan datos externos ni librerías de terceros. En Colab no cargar datos identificables.
4. Comparar salidas con los controles y aserciones; documentar limitaciones. Cambiar un supuesto o dato y explicar el efecto. Conservar el notebook ejecutado en el portafolio.
5. Aplicar la rúbrica de práctica 0–100 del curso y revisar razonamiento, controles, incertidumbre y ética independientemente. Una aserción aprobada prueba consistencia del ejemplo, no competencia ni validación biológica.
6. Cuando se soliciten datos reales, utilizar fuentes públicas con acceso y licencia comprobados; no inferir accesiones, expresión o utilidad clínica. Registrar versión de datos, procedencia, criterios de inclusión, unidades y metadatos.

No se incluyen experimentos húmedos, diseño operativo de edición genética, patógenos o procedimientos clínicos. No presentar simulaciones como resultados experimentales. La estadística introductoria no sustituye diseño inferencial, control de confusión ni validación independiente.

## Ampliación v0.3
LAB09–LAB13 usan capturas de campos públicos reales verificadas el 25 de diciembre de 2026 (no son simulaciones). Se ejecutan offline con los registros incorporados; leer research-workflow.md para recuperación nueva, trazabilidad y límites científicos. LAB01–LAB08 permanecen sintéticos.
