# Phytotherapy Academy v0.7 — Plant Biotechnology & Drug Discovery Engine
28 de diciembre de 2026 · M12 (semanas 23–24) · módulos anteriores preservados.

## Experiencia docente
Abrir `discovery.html` (offline). El laboratorio distingue metadatos públicos, resultados experimentales reportados en publicaciones y números ficticios. No procesa muestras reales, no ejecuta cultivo, no diseña modificación genética, no prescribe ni valida medicamentos. Los enlaces a bases y demás visores requieren conexión o ZIP descomprimido.

### 1. Desreplicación y anotación de metabolitos
Consulta real PUG REST de nueve moléculas; seis InChIKey coinciden exactamente con las identidades anteriores y tres son comparadores nominales de isomería (isovitexina, luteolina, isoorientina) recuperados por nombre. Masa monoisotópica neutra y fórmula son datos de registros, no presencia experimental. Los aductos son de carga unitaria, sin isótopos ni multímeros: [M−H]− (−1,007276466621 Da), [M+H]+ (+1,007276466621 Da) y [M+Na]+ (+22,989218 Da). Error ppm: 10^6 × (m/z observado − teórico) / teórico. Se aplica tolerancia inclusiva, solo sobre este pequeño panel; los ajustes de tolerancia son de entrenamiento.
- FEAT-01: dos candidatos de masa (kaempferol y luteolina); no hay identificación.
- FEAT-02: vitexina/isovitexina; no se distingue isomería por masa.
- FEAT-03: un candidato de panel (6-gingerol); sigue siendo hipótesis.
- FEAT-04: sin candidato en panel; no prueba inexistencia.
- FEAT-05: QC insuficiente; aunque hay coincidencias de masa posibles, se bloquea la anotación.
QC docente, no validado: blanco/área ≤ 0,20, CV de 3 réplicas de QC ≤20 % (desviación estándar muestral/media). Los vectores MS/MS son totalmente sintéticos en seis bins arbitrarios. Coseno = producto escalar/normas; se excluyen comparaciones de diferente polaridad o norma nula. Una arista ficticia entre FEAT-01/02 pasa QC y umbral 0,8; los espectros y sus aristas no se atribuyen a moléculas. En GNPS real se necesitarían espectros, alineación de picos, parámetros y controles, metadatos, búsqueda de bibliotecas, evaluación de falsos positivos y confirmación independiente. No se realizó una consulta GNPS o MassBank. La identificación de una molécula conocida requeriría propiedades ortogonales comparadas con estándar auténtico en condiciones apropiadas (MSI); no se asigna nivel 1 a señales sintéticas.

### 2. Biosíntesis vegetal
Caso Zingiber officinale. Se recuperaron metadatos exactos de BioProject:
- PRJNA751270, genoma; PRJNA751274, lecturas crudas. Chen et al. (2024) declara el segundo como transcriptómica y el primero como depósito del genoma; la etiqueta genérica de NCBI no certifica el tipo de cada corrida.
- PRJNA647255, genoma del cultivar Zhangliang, proyecto distinto. No fusionar cultivares o haplotipos como si fueran réplicas.
- Los autores reportan unión de ZoMYB106 y ZobHLH148 a promotores ZoCCOMT1/2 y aumento de actividad de reportero en sistemas de ensayo descritos (Y1H, EMSA, dual-luciferasa en hojas de tabaco). Las cuatro relaciones se registran en la red con el artículo, sin asignar acceso individual, secuencia, efecto de edición o flujo metabólico in planta. Se diferencia de la ruta de 12 familias propuesta en Li et al. (2021) mediante análisis ómicos. No se descargaron FASTQ, genomas ni secuencias; no se realizó análisis de expresión, actividad enzimática, alineamiento ni modelado causal.
- Biotecnología vegetal: cultivo de callo, suspensiones, tejidos diferenciados, raíces cultivadas y elicitación son estrategias de investigación para metabolitos especializados. Su comparación necesita definiciones de línea celular/tejido, lote, controles, biomasa, metabolito y tiempo; no copiar parámetros de Piper cumanense a jengibre. Tres condiciones ficticias de productividad ilustran que mg/g, mg/L y mg/L/día no son equivalentes. Título = biomasa seca × contenido (computado por réplica antes de promediar); SD muestral. Productividad media aparente = título/días, sin concentración inicial ni secreción medida. No es un modelo de cinética ni un protocolo operativo.

### 3. Cribado y decisión de investigación
Controles de placa sintéticos, Z′ = 1 − 3(σalto + σbajo)/|μalto−μbajo| (σ muestral). Para señales descendentes, respuesta primaria (%) = 100 × (media del alto − media de muestra)/(media alto − media bajo). No se recortan valores fuera de 0–100 porque pueden señalar problemas. Z′ no demuestra mecanismo. Umbrales pedagógicos, no clínicos: Z′ ≥0,5; caída primaria ≥50 %; señal ortogonal ≥50 %, viabilidad ≥80 %, interferencia explícitamente no observada, sin datos faltantes. A es solo candidato ficticio a revisión; B presenta interferencia y falta confirmación; C baja viabilidad; D faltan controles. Ninguna señala una molécula real ni un candidato terapéutico.
Propuesta de investigación: caracterización química y lote, estándar, replicación, controles en blanco, selectividad/ensayo ortogonal, exposición y estabilidad, toxicología y estudio humano apropiado si procede. Documentar criterio falsador y detener hipótesis ante artefactos; no extrapolar bioensayos aislados a preparados.

## Proyecto final M12
Nueve prácticas con soluciones. Entrega: tabla LC-MS (señales, ppm, QC, candidatos, limitaciones), grafo gen–ruta–metabolito basado en fuente, comparación de productividad, auditoría del cribado, ficha de hipótesis con criterio de falsación y brechas. Formato `data/plantilla_discovery.csv`; evaluación orientativa 20 puntos: 5 identificación y QC, 5 procedencia y diferencias entre evidencia, 5 cálculo reproducible, 5 controles y falsación. No se guardan notas ni datos personales.

## Reproducibilidad
```sh
python discovery.py validate
python discovery.py match --mz 285.04050 --adduct '[M-H]-' --ppm 5
python discovery.py build
python -m unittest discover -s tests -p 'test_*.py'
node tests/discovery_ui.cjs
```
`data/fetch_discovery.py` permite actualizar una copia de la instantánea si hay red; conserva URL, hora, cuerpo y SHA-256. `data/build_discovery.py` regenera ejemplos sintéticos. `discovery_results.json` y CSV permiten auditar cálculos; grafo JSON/GraphML conserva v0.6. Notebook `Discovery_Lab_v0.7.ipynb` se ejecuta desde la raíz del ZIP con Python y motor local: no necesita datos externos. Las celdas se probaron directamente con Python (no Jupyter instalado).

## Fuentes
Las diez referencias, URLs directas y límites constan en `data/discovery.json`: PubChem/NCBI, publicaciones primarias MSI, GNPS, Chen y Li, estudio de Piper cumanense, parámetro Z′, NIH Assay Guidance Manual y FDA. Las consultas y cuerpos proceden de repositorios públicos; no se redistribuyen artículos, figuras ni espectros de terceros. Las licencias de las capas anteriores se conservan. No hay validación regulatoria colombiana ni recomendación clínica.
