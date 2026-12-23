# Flujo reproducible v0.3
Ejecutar desde la carpeta de la skill: python scripts/research.py --out run
El script consulta Europe PMC y UniProt; guarda resultados y errores sin inventar registros. No descarga secuencias ni ejecuta análisis estructural. Las consultas son limitadas a 50 resultados por especie y fuente.
Validar manualmente identidad taxonómica, cepa, accesión, publicación, polímero y controles. Consultar NCBI Assembly para ensamblajes, InterPro para dominios, PRIDE para evidencia de secretoma y PDB/AlphaFold DB para estructuras existentes. Registrar accesiones, versión, método y limitaciones. La presencia de un dominio o estructura predicha no demuestra actividad sobre PE.
Comparación de ortólogos: documentar método, cobertura y limitaciones de anotación; no inferir actividad por homología sola. Esta versión no automatiza ese análisis.
Clasificar evidencia con scripts/evidence.py. Mantener separadas evidencia de actividad sobre polímero, evidencia de expresión y anotación. No convertir una puntuación en probabilidad de éxito.
Pruebas: python -m unittest discover -s tests
