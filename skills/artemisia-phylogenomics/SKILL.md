---
name: artemisia-phylogenomics
description: Reconstruir y auditar filogenias de Artemisia annua y especies relacionadas, recuperar accesiones NCBI, comparar proteínas ADS, CYP71AV1, DBR2 y ALDH1, evaluar hipótesis de biosíntesis y producir Newick con bootstrap, grafos trazables y notebooks para Bookskills, Phytotherapy Academy y genome-to-proteome.
---

# Artemisia phylogenomics v0.1

## Procedimiento reproducible

1. Leer `references/evidence.md` antes de inferir parentesco o capacidad metabólica. Separar taxonomía publicada, anotación de base de datos, cálculo reproducible, hipótesis y ausencia de datos.
2. Trabajar en una copia de los recursos si se necesita modificar resultados; mantener accesiones con versión y conservar la trazabilidad. Instalar dependencias desde `assets/requirements.txt`.
3. Para repetir el piloto offline: ejecutar `python scripts/analyze.py --out <directorio> --replicates 500 --seed 42`. Usar las seis secuencias CDS por taxón de `assets/data` (extraídas de siete plastomas). Para descargar los registros originales de NCBI y regenerar FASTA: `python scripts/retrieve.py --raw <directorio_raw> --out <directorio_datos> --fetch`. No sustituir una accesión sin verificar especie, locus y cobertura.
4. Revisar `summary.json`, `distance_matrix.csv`, alineamientos y `plastid_nj_bootstrap.nwk`. El piloto es un árbol plastidial de distancia p con NJ; no es un árbol de especies nuclear ni una inferencia de máxima verosimilitud. Informar número de taxones, sitios, muestra, semilla y soporte. No interpretar cifras bootstrap como probabilidad de que un clado sea verdadero.
5. Comparar proteínas dentro de cada familia por alineamiento, identidad y cobertura. Nunca alinear ADS contra CYP71AV1 u otras familias no homólogas. No inferir actividad por similitud, ni ortología por nombre o por identidad sola. ALDH1 tiene una sola secuencia en el piloto.
6. Para ampliar: recuperar ITS, ortólogos nucleares de copia baja y plastomas adicionales; verificar nombres aceptados, vouchers, paralogía y coberturas. Aplicar MAFFT y máxima verosimilitud con selección de modelo (IQ-TREE), particiones por locus, soportes documentados y análisis de discordancia plastidio/núcleo. Usar reconstrucción de especies coalescente cuando haya suficiente muestreo. No fusionar muestras incongruentes ni convertir múltiples genes de un plastoma en loci independientes.
7. Generar grafo con `python scripts/graph.py`; consultar `assets/results/knowledge_graph.json` y GraphML. Etiquetar cada relación por fuente y estado. Revisar el contrato en `references/integration.md` al exportar a Phytotherapy Academy y genome-to-proteome.
8. Ejecutar `python scripts/test_pipeline.py` y comprobar el árbol parseado, soportes y reproducibilidad local. Abrir `assets/Artemisia_phylogenomics.ipynb` desde la carpeta de la skill (o copiar toda la carpeta).
9. Reportar datos ausentes y resultados negativos; no recomendar preparados vegetales como equivalentes a medicamentos ni extrapolar actividad clínica entre especies.

## Recursos
- `references/evidence.md`: síntesis, accesiones, limitaciones y fuentes.
- `assets/data/`: FASTA congelados y procedencia por secuencia; no incluye plastomas completos, que se descargan por separado.
- `assets/results/`: árbol, matrices, alineamientos, grafo y resumen del cálculo.
- `references/integration.md`: interfaz para Bookskills y módulos complementarios.
