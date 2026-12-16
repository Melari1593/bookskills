---
name: parametric-fashion-engine
description: Diseña y valida patrones de costura paramétricos, consulta grafos Donnanno y Bunka y exporta prototipos SVG, DXF y PDF a escala.
---
# Motor de patronaje paramétrico
1. Solicitar prenda, medidas en cm, tejido, elasticidad, holgura, margen de costura y destino de impresión. No inferir medidas faltantes.
2. Consultar references/sources.json y los nodos/aristas originales. Distinguir evidencia textual, inferencia y regla experimental. No atribuir ecuaciones no verificadas a autores.
3. Para patrones base usar reglas documentadas; el generador incluido solo implementa falda rectangular fruncida de dos paneles para tejido plano, con cintura elástica en jareta. Para otras prendas entregar especificación pendiente de implementación, no moldes ficticios.
4. Ejecutar scripts/pattern.py con medidas explícitas. Las dimensiones de corte incluyen márgenes; las líneas de costura se distinguen. Revisar escala, simetría, longitud de costuras, paso de cadera, dobladillo y jareta.
5. Entregar SVG, DXF y PDF vectorial de página grande, ficha de medidas, limitaciones y recomendar toile antes de cortar material definitivo. Imprimir al 100%, sin ajustar a página.
6. Integración opcional: bunka-parametric-pattern-design para construcción; biofuturismo-colombiano y precolombian-design-colombia para ornamentación; biotextile-engineering para propiedades de materiales. No asumir que dichas skills están instaladas.
7. Para crochet y materiales auxéticos solicitar muestra, densidad y deformación biaxial; no aplicar automáticamente reglas de tejido plano.
