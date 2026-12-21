---
name: computer-vision-engine
version: 0.1.0
description: Motor transversal de visión computacional, morfometría, cinemática y reconstrucción geométrica reproducible.
---
# Computer Vision Engine
Activar para imágenes, videos, microscopía, segmentación, medición, reconstrucción o conversión a CAD. Solicitar modalidad, objetivo, escala, calibración, permisos y datos de referencia. Si faltan, distinguir resultados relativos de absolutos.
## Flujo
1. Registrar procedencia, resolución, unidades, metadatos y restricciones.
2. Seleccionar módulo en modules/; preservar originales y registrar parámetros, versiones y semillas.
3. Preprocesar sin alterar evidencia; separar entrenamiento, validación y prueba por sujeto o muestra.
4. Comparar método clásico con modelo aprendido cuando proceda. Validar contra anotaciones independientes.
5. Extraer mediciones con incertidumbre, sensibilidad a umbrales y control de calidad.
6. Exportar resultados, máscaras, tablas, código reproducible y grafo de relaciones.
## Reglas
No inventar medidas, resultados ni calibraciones. Una imagen monocular no determina profundidad métrica sin supuestos. No inferir propiedades mecánicas directamente de morfología. No presentar modelos médicos como diagnóstico validado. Proteger datos personales. Verificar licencias y dominio de entrenamiento.
## Integración
Consultar los grafos de Robotics, Vision and Control y Digital Signal and Image Processing using MATLAB en ../../grafos/. Combinar con biophysics-research, biotissue-engineering y bioflowers-colombia si están disponibles.
## Salida
Informe con método, entradas, parámetros, métricas, incertidumbre, limitaciones, archivos y próximos experimentos. Usar schemas/result.schema.json y evals/checklist.md.
