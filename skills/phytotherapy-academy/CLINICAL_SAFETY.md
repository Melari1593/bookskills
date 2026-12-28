# Phytotherapy Academy v0.4 — Clinical Safety & Interaction Engine
**27 de diciembre de 2026 · material docente para profesionales y estudiantes · M04 (semanas 7–8)**

Se conserva el currículo de 24 semanas, el atlas botánico v0.2 y el motor molecular v0.3. La seguridad es una capa distinta: no se deriva automáticamente de ensayos de ChEMBL ni se convierte en una clasificación de eficacia clínica.

## Entregables

- `safety.html`: explorador sin instalación, casos ficticios, catálogo, grafo, laboratorio de farmacovigilancia y bibliografía.
- `safety.py`: motor Python reproducible de correspondencia exacta entre taxón, preparación y desencadenante; no necesita paquetes externos.
- `data/safety.json`, `safety_rules.csv`: catálogo curado de 27 reglas, 26 términos de medicamento/categoría y 17 fuentes institucionales.
- `data/safety_graph.json` y `safety_graph.graphml`: grafo integrado de 381 nodos y 411 relaciones, sin sobrescribir la evidencia molecular anterior.
- `data/safety_pv_snapshot.json`: consulta agregada real a openFDA, con fecha, URL, metadatos y estado; no contiene informes individuales.
- `tests/`: 41 pruebas unitarias totales (24 anteriores y 17 nuevas), tres pruebas JavaScript de interfaz con DOM simulado; incluye prueba opcional en navegador.

## Cobertura de la edición

| Planta | Cobertura de ejemplo |
|---|---|
| Hipérico | Interacciones farmacocinéticas y farmacodinámicas, preparación oral, embarazo, lactancia, edad, cirugía, UV. |
| Menta piperita | Hoja y aceite diferenciados: reflujo, trastornos biliares, poblaciones con datos limitados. |
| Jengibre | Preparados medicinales; precauciones durante embarazo/lactancia, molestias GI y señal incierta con determinados anticoagulantes. |
| Caléndula | Preparados cutáneos y oromucosos; alergia a Asteraceae, embarazo/lactancia, diferencia por edades. |
| Guayaba, cacao, achiote, prontoalivio, curuba, Jamaica | Brechas explícitas: no se curaron reglas específicas de seguridad en esta entrega. |

El catálogo no es exhaustivo. No afirmar que una planta es compatible con un medicamento porque el motor no devuelve coincidencias. No utilizar como software de soporte a decisiones clínicas. No introducir información de pacientes reales.

## Lógica de evidencia y alcance

- **Contraindicación documentada en alcance:** la autoridad la describe para preparaciones, indicaciones y poblaciones definidas. No extrapolar a cualquier extracto, concentración o vía.
- **Advertencia documentada:** advertencia o interacción recogida por una fuente institucional, no riesgo individual cuantificado.
- **Precaución por datos insuficientes:** incertidumbre sobre seguridad; no se presenta como daño establecido.
- **Señal clínica incierta:** casos o datos limitados aún insuficientes para establecer causalidad o contraindicación general.
- La prioridad “prioritaria” distingue asuntos que requieren revisión especialmente cuidadosa en la simulación; “revisión” no significa riesgo bajo o nulo. Ninguna categoría determina tratamiento.
- En hipérico, la monografía final de la EMA distingue uso establecido y uso tradicional y establece diferencias por contenido de hiperforina y duración. La interfaz no calcula umbrales de dosis ni permite deducir una combinación segura cuando la formulación no se conoce.
- El informe EMA de 2025 sobre jengibre considera insuficiente la evidencia para afirmar que incrementa el riesgo hemorrágico por interacción con anticoagulantes. Se conserva la señal, no se transforma en contraindicación demostrada. NCCIH describe posibles beneficios frente a náusea gestacional; la EMA mantiene precaución sobre preparados medicinales durante el embarazo. No extrapolar al uso alimentario.

## Laboratorio M04: 2 horas

**Objetivos:** identificar una interacción documentada, diferenciar señal de causalidad, evaluar preparación y construir un registro reproducible.

1. 20 min: seleccionar CASO-01 y comprobar la fuente original y su sección. Identificar el mecanismo descrito, la vía y el alcance del producto.
2. 20 min: comparar CASO-03 y CASO-04. Documentar por qué hoja y aceite no comparten exactamente las mismas advertencias.
3. 25 min: analizar CASO-02 (señal con jengibre) y CASO-07 (embarazo). Escribir dos frases distintas: evidencia disponible y límite. No sugerir tratamiento.
4. 25 min: consultar el agregado de openFDA. Identificar la fecha, variantes de nombre y limitaciones. Los recuentos corresponden a términos reportados en registros coincidentes; una notificación puede incluir varios productos y eventos. El denominador de exposiciones, causalidad, frecuencia real y duplicados no se han determinado. El agregado no modifica la prioridad de las reglas.
5. 25 min: diseñar una ficha ficticia de sospecha de evento adverso. Incluir taxón, parte, preparación, fabricante/lote ficticio, cronología de exposición y evento, concomitantes, desenlace, explicaciones alternativas, posibles problemas de calidad y fuentes. No incluir datos identificables, no enviar notificaciones desde el programa, no provocar reexposición.
6. 5 min: contrastar la ruta colombiana con las páginas oficiales de INVIMA. Distinguir categoría del producto (no asumir registro) y canal de farmacovigilancia.

**Evaluación (10 puntos):** alcance taxonómico y formulación 2; fuente y sección 2; distinguir evidencia de señal 2; razonamiento sobre límites y alternativas 2; registro ficticio reproducible 2.
Los siete casos del programa incluyen respuestas esperadas y explicación; no acredita competencia clínica.

## Uso reproducible

```sh
python safety.py validate
python safety.py build
python safety.py screen PL10 --prep hypericum_oral --drug tacrolimus
python safety.py screen PL07 --prep ginger_medicinal --drug warfarina
python safety.py screen PL06 --prep mint_oil_gi --context litiasis_biliar
python safety.py fetch-pv   # consulta pública agregada; no envía datos de pacientes
python safety.py build
python -m unittest discover -s tests -p 'test_*.py'
node tests/safety_ui.cjs
```

Para reproducir la instantánea existente no ejecutar fetch-pv; build usa la copia incluida. Para actualizarla, trabajar sobre copia del paquete y preservar la versión anterior. El algoritmo solo reconoce nombres y alias incluidos; la falta de coincidencia o de información produce “no evaluado”, nunca un permiso clínico. La capa de seguridad no ejecuta interacciones CYP a partir de una predicción estructural. No se integra con una historia clínica ni envía datos.

## Referencias oficiales esenciales

- [EMA, hipérico, monografía revisión 1](https://www.ema.europa.eu/en/documents/herbal-monograph/final-european-union-herbal-monograph-hypericum-perforatum-l-herba-revision-1_en.pdf), secciones 4.3–4.6.
- [EMA, jengibre, informe de evaluación](https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-zingiber-officinale-roscoe-rhizoma-revision-1_en.pdf), pp. 66, 70–71; [monografía final](https://www.ema.europa.eu/en/documents/herbal-monograph/final-european-union-herbal-monograph-zingiber-officinale-roscoe-rhizoma-revision-1_en.pdf), 4.6.
- [OMS, vigilancia de medicamentos herbales](https://iris.who.int/bitstream/handle/10665/43034/9241592214_eng.pdf).
- [INVIMA, vigilancia y reportes](https://www.invima.gov.co/productos-vigilados/medicamentos-y-productos-biologicos/vigilancia-sqb) y [consulta de registros](https://www.invima.gov.co/consulta-registros-sanitarios). No se comprobó el registro individual de ningún producto.
- [openFDA, límites de FAERS](https://open.fda.gov/apis/drug/event/), [interpretación de la API](https://open.fda.gov/apis/drug/event/understanding-the-api-results/).
- [NIH LiverTox, suplementos herbales](https://www.ncbi.nlm.nih.gov/books/NBK548441/).

Todas las 17 fuentes se encuentran con URL y secciones en el visor y el JSON. Es una selección inicial de documentación, no una revisión sistemática de seguridad ni una base clínicamente validada.
