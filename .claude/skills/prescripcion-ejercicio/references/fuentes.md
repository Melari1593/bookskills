# Fuentes y nivel de verificación

Corte: 30 de diciembre de 2026.
**A** = texto o tabla original leídos. **B** = extracto, resumen o fuente secundaria. Antes de publicar una cifra B, verifica el original.

| Clave | Documento | Nivel | Enlace |
|---|---|---|---|
| OMS | Guías OMS de actividad física y sedentarismo, 2020 | A | https://doi.org/10.1136/bjsports-2020-102955 |
| PAG | Physical Activity Guidelines for Americans, 2.ª ed., 2018 (resumen ejecutivo) | A | https://odphp.health.gov/sites/default/files/2019-10/PAG_ExecutiveSummary.pdf |
| ACSM26 | ACSM, fuerza en adultos sanos, 2026 | A | https://doi.org/10.1249/MSS.0000000000003897 |
| ACSM11 | ACSM, cantidad y calidad del ejercicio, 2011 | B (resumen) | https://doi.org/10.1249/MSS.0b013e318213fefb |
| ACSM15 | ACSM, tamizaje previo, 2015 (tiene corrección de 2016) | B (resumen y reproducciones del algoritmo) | https://doi.org/10.1249/MSS.0000000000000664 |
| ACSM-DM2 | ACSM, diabetes tipo 2, 2022 | A | https://doi.org/10.1249/MSS.0000000000002800 |
| ACSM-OB24 | ACSM, exceso de peso y adiposidad, 2024 | B (resumen) | https://doi.org/10.1249/MSS.0000000000003520 |
| ACSM-INT | Clasificación de intensidad del ACSM | B (tablas que la citan) | https://pmc.ncbi.nlm.nih.gov/articles/PMC9830234/ |
| TANAKA | FC máxima por edad, 2001 | B (resumen) | https://doi.org/10.1016/s0735-1097(00)01054-8 |
| AHA23 | AHA, fuerza con y sin enfermedad cardiovascular, 2023 | A (texto; no la figura de contraindicaciones) | https://doi.org/10.1161/CIR.0000000000001189 |
| HTA25 | AHA/ACC, hipertensión, 2025 | B (extracto de la tabla) | https://doi.org/10.1161/HYP.0000000000000249 |
| ESC-REH | ESC, rehabilitación cardíaca, 2026 | B (extracto de tablas 4, 8 y 9). Tiene corrección del 23 oct 2026 sin revisar | https://doi.org/10.1093/eurheartj/ehag099 |
| CARDIO-CI | Tabla de contraindicaciones, revisión de 2024 | B (solo la tabla) | https://doi.org/10.2147/IBPC.S449086 |
| ADA27 | ADA, Standards of Care 2027, sección 5 | B (extracto de búsqueda) | https://diabetesjournals.org/care/article/50/Supplement_1/S95/173034 |
| CAN19 | Guía canadiense de embarazo, 2019 | A (recomendaciones y contraindicaciones); B (señales y altitud) | https://doi.org/10.1136/bjsports-2018-100056 |
| MEAH20 | Revisión de contraindicaciones en embarazo, 2020 | B (extracto) | https://bjsm.bmj.com/content/54/23/1395 |
| CAN25 | Guía canadiense de posparto, 2025 | A | https://doi.org/10.1136/bjsports-2025-109785 |
| ICFSR25 | Consenso global de ejercicio en mayores, 2025 | A | https://doi.org/10.1016/j.jnha.2024.100401 |
| UK22 | Consenso británico de osteoporosis, 2022 | A | https://doi.org/10.1136/bjsports-2021-104634 |
| MINSALUD | Directrices de consejería de actividad física, Colombia, oct 2021 | A (parte del documento) | https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/PP/ENT/directrices-promocion-consejeria-af-ths.pdf |

## No leído

- Libro del ACSM (GETP), 12.ª ed., 2025: es de pago. Las tablas FITT por enfermedad están ahí.
- ACOG, opinión 804 sobre ejercicio en embarazo.
- ACC/AHA prevención primaria, dic 2026.
- OMS para menores de 5 años.

## Cómo actualizar

1. Busca si hay una edición nueva de la clave.
2. Lee la recomendación original. Si solo ves un extracto, deja nivel B.
3. Cambia la cifra en su archivo y la fecha de corte en `SKILL.md`.
4. Ejecuta `python scripts/calcular_ejercicio.py prueba`.
