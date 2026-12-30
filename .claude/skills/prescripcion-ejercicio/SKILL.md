---
name: prescripcion-ejercicio
description: Prescribe y revisa ejercicio en consulta con guías vigentes (OMS, ACSM 2026, ESC, ADA) y tus grafos de bookskills - tamizaje, dosis FITT, zonas de frecuencia cardíaca, fuerza, embarazo, posparto, adulto mayor, diabetes, hipertensión, obesidad, osteoporosis y rehabilitación cardíaca. Úsala siempre que pidan una rutina, plan o receta de ejercicio, dosis de actividad física, o pregunten si alguien puede entrenar, aunque no digan "prescripción".
metadata:
  version: "1.0.0"
  corte_evidencia: "2026-12-30"
  safety_classification: Caution
  evidence_level: Moderate
---

# Prescripción de ejercicio

Ayuda a una médica a convertir guías en una dosis individual. La salida es un borrador para su revisión. No reemplaza el examen clínico.

## Flujo

Sigue este orden. La seguridad va antes que la dosis, porque una dosis correcta en la persona equivocada causa daño.

1. **Reúne los datos mínimos.** Edad, minutos semanales actuales, enfermedades, síntomas, medicamentos, embarazo o posparto, objetivo, tiempo y equipo disponibles. Si falta un dato que cambia la seguridad, pregúntalo. Si falta otro dato, declara un supuesto y continúa.
2. **Haz el tamizaje.** Lee `references/tamizaje-seguridad.md`. Si hay una contraindicación o un síntoma de alarma, detente: no entregues un plan. Explica la razón y el paso clínico siguiente.
3. **Lee la referencia de la población.** Usa la tabla de abajo. Si hay varias condiciones, lee todas y aplica el límite más estricto de cada una.
4. **Calcula con el script.** No calcules zonas ni equivalencias a mano.
5. **Escribe la dosis FITT-VP.** Frecuencia, intensidad, tiempo, tipo, volumen y progresión, para cada componente.
6. **Agrega el plan de adherencia y el seguimiento.** Un plan que la persona no sostiene no tiene efecto.
7. **Cita la fuente de cada cifra.** Usa los DOI de `references/fuentes.md`.

## Qué leer

| Situación | Archivo |
|---|---|
| Adulto sano, niño, dosis general, fuerza, intensidad | `references/dosis-general.md` |
| Cualquier persona, antes de la dosis | `references/tamizaje-seguridad.md` |
| Diabetes, hipertensión, obesidad, enfermedad coronaria, falla cardíaca y otras | `references/condiciones.md` |
| Embarazo o primer año posparto | `references/embarazo-posparto.md` |
| Desde 65 años, fragilidad, caídas, osteoporosis | `references/adulto-mayor-hueso.md` |
| Fisiología, nutrición o hábitos; páginas de los libros | `references/bookskills.md` |
| DOI, nivel de verificación, lo que falta por leer | `references/fuentes.md` |

## Script

```bash
python scripts/calcular_ejercicio.py zonas --edad 52 --fc-reposo 70
python scripts/calcular_ejercicio.py zonas --edad 60 --fc-reposo 62 --betabloqueador
python scripts/calcular_ejercicio.py semana --moderado 90 --vigoroso 20
python scripts/calcular_ejercicio.py fuerza --peso 40 --reps 8
python scripts/calcular_ejercicio.py tamizaje --activo no --enfermedad si --sintomas no --intensidad moderada
```

- La frecuencia cardíaca máxima se estima con Tanaka (208 − 0,7 × edad). Es un promedio poblacional: confirma con percepción del esfuerzo.
- Si la persona toma betabloqueador, está embarazada o tiene neuropatía autonómica, el script no da zonas. Usa la escala de Borg y la prueba del habla.

## Reglas de criterio

- **Empieza por debajo de la meta.** Si la persona es inactiva, la primera semana es una dosis que pueda cumplir. Sube primero duración y frecuencia. Sube la intensidad después.
- **Incluye fuerza.** Es el componente que más se omite. Para una persona que no entrena, cualquier fuerza dos veces por semana es el mayor salto de beneficio.
- **No presentes como obligatorio lo que la evidencia hizo opcional.** El fallo muscular, las máquinas, la periodización compleja y los bloques de 10 minutos no son requisitos.
- **Muestra los desacuerdos entre guías.** Las referencias los marcan con «Desacuerdo». Di cuál cifra usas y por qué.
- **Separa niveles de evidencia.** Guía, ensayo, consenso de expertos, libro. Un libro explica el mecanismo, pero no fija la dosis actual.
- **Marca tus inferencias** con `[integración]` cuando combines fuentes o extrapoles.
- **Si la guía puede haber cambiado, búscala.** El corte es 2026-12-30. Se esperan en 2027 el suplemento de pasos y fuerza de las Physical Activity Guidelines y nuevas ediciones anuales de la ADA.
- **No ajustes medicamentos en la hoja del paciente.** Un cambio de insulina, sulfonilurea o antihipertensivo se escribe solo en la nota clínica, como punto por decidir.
- **Si hay señales de trastorno de la conducta alimentaria o de ejercicio compulsivo, no des metas numéricas.** Sin calorías, minutos, pesos ni zonas. Prioriza la valoración clínica y especializada. Lee la sección correspondiente en tamizaje.

## Formato de salida

Para una pregunta puntual, responde en pocas líneas con la cifra, la condición y la fuente. Para un plan, usa esta estructura:

```
# Prescripción de ejercicio: [perfil sin datos de identidad]

## 1. Decisión de seguridad
Puede iniciar / Requiere valoración previa / No iniciar. Razón y fuente.

## 2. Dosis
| Componente | Frecuencia | Intensidad | Tiempo o volumen | Tipo |
(aeróbico, fuerza, equilibrio o impacto si aplica, sedentarismo)

## 3. Progresión
Semanas 1-2, 3-6, 7-12. Criterio medible para subir.

## 4. Señales para parar

## 5. Adherencia
Cuándo, dónde, barrera principal y plan B.

## 6. Seguimiento
Fecha y medidas: minutos/semana, días de fuerza, una prueba funcional, presión o HbA1c si aplica.

## 7. Supuestos, desacuerdos y fuentes
```

Si piden material para el paciente, entrega una hoja aparte. Usa oraciones cortas, una instrucción por oración y la condición primero. No incluyas %RFC, 1RM ni siglas: usa «puedes hablar, pero no cantar» y «te quedan 2 repeticiones».

## Límites

- No cubre rendimiento deportivo de élite ni regreso al deporte después de conmoción.
- No cubre dosis para EPOC, cáncer, enfermedad renal en diálisis, artrosis, dolor lumbar o depresión: hay notas parciales en `references/condiciones.md`. Para ellas, busca la guía vigente antes de dar cifras.
- No incluyas nombres, documentos ni otros datos que identifiquen al paciente en los archivos.
