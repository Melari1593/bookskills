---
name: "apoyo-decision-clinica"
description: "Patrones para construir apoyo a la decisión clínica (CDSS): interacciones, validación de dosis, escalas como NEWS2 y qSOFA, y alertas por gravedad. Úsala al programar DermaTriage, triaje o recetas."
---

# Apoyo a la decisión clínica (CDSS)

Adaptada de `healthcare-cdss-patterns` de ECC (licencia MIT; aporte original del Dr. Keyur Patel, Health1 Super Speciality Hospitals). Traducida y ajustada para Espacio Clínico · Dra. Karla.

Un CDSS es crítico para la seguridad del paciente. No se acepta ningún falso negativo.

## Cuándo usarla

- Al programar la revisión de interacciones entre medicamentos.
- Al programar la validación de dosis.
- Al programar escalas clínicas (NEWS2, qSOFA, APACHE, Glasgow).
- Al diseñar alertas por valores clínicos anormales.
- Al programar la formulación de medicamentos con controles de seguridad.
- Al interpretar laboratorios con contexto clínico.

## Cómo funciona

El motor CDSS es una biblioteca de **funciones puras, sin efectos secundarios**. Entran datos clínicos y salen alertas. Así se puede probar por completo.

Tiene tres módulos:

1. **`checkInteractions(newDrug, currentMeds, allergies)`**: compara un medicamento nuevo con los actuales y con las alergias conocidas. Devuelve `InteractionAlert[]` ordenado por gravedad.
2. **`validateDose(drug, dose, route, weight, age, renalFunction)`**: compara la dosis con las reglas por peso, edad y función renal. Devuelve `DoseValidationResult`.
3. **`calculateNEWS2(vitals)`**: calcula el National Early Warning Score 2. Devuelve el total, el nivel de riesgo y la conducta de escalamiento.

```
Interfaz de la historia clínica
  ↓ (el profesional ingresa datos)
Motor CDSS (funciones puras)
  ├── Revisión de interacciones
  ├── Validación de dosis
  ├── Escalas clínicas (NEWS2, qSOFA…)
  └── Clasificación de alertas
  ↓ (devuelve alertas)
Interfaz (muestra alertas en línea; bloquea si es crítica)
```

### Interacciones entre medicamentos

```typescript
interface DrugInteractionPair {
  drugA: string;           // nombre genérico (DCI)
  drugB: string;           // nombre genérico (DCI)
  severity: 'critical' | 'major' | 'minor';
  mechanism: string;
  clinicalEffect: string;
  recommendation: string;
}

function checkInteractions(
  newDrug: string,
  currentMedications: string[],
  allergyList: string[]
): InteractionAlert[] {
  if (!newDrug) return [];
  const alerts: InteractionAlert[] = [];
  for (const current of currentMedications) {
    const interaction = findInteraction(newDrug, current);
    if (interaction) {
      alerts.push({ severity: interaction.severity, pair: [newDrug, current],
        message: interaction.clinicalEffect, recommendation: interaction.recommendation });
    }
  }
  for (const allergy of allergyList) {
    if (isCrossReactive(newDrug, allergy)) {
      alerts.push({ severity: 'critical', pair: [newDrug, allergy],
        message: `Reactividad cruzada con alergia registrada: ${allergy}`,
        recommendation: 'No formular sin valoración de la alergia' });
    }
  }
  return alerts.sort((a, b) => severityOrder(a.severity) - severityOrder(b.severity));
}
```

Cada par de interacción debe ser **bidireccional**. Si A interactúa con B, B interactúa con A.

### Validación de dosis

```typescript
interface DoseValidationResult {
  valid: boolean;
  message: string;
  suggestedRange: { min: number; max: number; unit: string } | null;
  factors: string[];
}

function validateDose(
  drug: string,
  dose: number,
  route: 'oral' | 'iv' | 'im' | 'sc' | 'topical',
  patientWeight?: number,
  patientAge?: number,
  renalFunction?: number
): DoseValidationResult {
  const rules = getDoseRules(drug, route);
  if (!rules) return { valid: true, message: 'Sin reglas de validación', suggestedRange: null, factors: [] };
  const factors: string[] = [];

  // SEGURIDAD: si la regla exige peso y falta el peso, BLOQUEAR (no dejar pasar)
  if (rules.weightBased) {
    if (!patientWeight || patientWeight <= 0) {
      return { valid: false, message: `${drug} exige el peso (dosis en mg/kg)`,
        suggestedRange: null, factors: ['weight_missing'] };
    }
    factors.push('weight');
    const maxDose = rules.maxPerKg * patientWeight;
    if (dose > maxDose) {
      return { valid: false, message: `Supera la dosis máxima para ${patientWeight} kg`,
        suggestedRange: { min: rules.minPerKg * patientWeight, max: maxDose, unit: rules.unit }, factors };
    }
  }

  // Ajuste por edad (si la regla tiene tramos de edad y hay edad)
  if (rules.ageAdjusted && patientAge !== undefined) {
    factors.push('age');
    const ageMax = rules.getAgeAdjustedMax(patientAge);
    if (dose > ageMax) {
      return { valid: false, message: `Supera el máximo ajustado a ${patientAge} años`,
        suggestedRange: { min: rules.typicalMin, max: ageMax, unit: rules.unit }, factors };
    }
  }

  // Ajuste renal (si la regla tiene tramos de TFGe y hay TFGe)
  if (rules.renalAdjusted && renalFunction !== undefined) {
    factors.push('renal');
    const renalMax = rules.getRenalAdjustedMax(renalFunction);
    if (dose > renalMax) {
      return { valid: false, message: `Supera el máximo ajustado a TFGe ${renalFunction}`,
        suggestedRange: { min: rules.typicalMin, max: renalMax, unit: rules.unit }, factors };
    }
  }

  // Máximo absoluto
  if (dose > rules.absoluteMax) {
    return { valid: false, message: `Supera el máximo absoluto de ${rules.absoluteMax} ${rules.unit}`,
      suggestedRange: { min: rules.typicalMin, max: rules.absoluteMax, unit: rules.unit },
      factors: [...factors, 'absolute_max'] };
  }
  return { valid: true, message: 'Dentro del rango',
    suggestedRange: { min: rules.typicalMin, max: rules.typicalMax, unit: rules.unit }, factors };
}
```

Si un medicamento de eliminación renal exige función renal para dosificarse, márquelo con `renalRequired` y bloquee cuando falte, igual que con el peso. Ejemplo: [`pregabalina-nph.ts`](references/reglas-dosis/pregabalina-nph.ts).

### Escala clínica: NEWS2

```typescript
interface NEWS2Input {
  respiratoryRate: number; oxygenSaturation: number; supplementalOxygen: boolean;
  temperature: number; systolicBP: number; heartRate: number;
  consciousness: 'alert' | 'voice' | 'pain' | 'unresponsive';
}
interface NEWS2Result {
  total: number;           // 0-20
  risk: 'low' | 'low-medium' | 'medium' | 'high';
  components: Record<string, number>;
  escalation: string;
}
```

Las tablas de puntaje deben coincidir exactamente con la especificación del Royal College of Physicians.

### Gravedad de la alerta y conducta de la interfaz

| Gravedad | Interfaz | Qué debe hacer el profesional |
|---|---|---|
| Crítica | Bloquea la acción. Ventana roja que no se puede cerrar. | Registrar el motivo para continuar |
| Mayor | Aviso naranja en línea. | Confirmar que lo leyó antes de seguir |
| Menor | Nota amarilla en línea. | Solo informarse |

Una alerta crítica nunca se cierra sola y nunca es una notificación emergente (toast). El motivo de cada excepción se guarda en el registro de auditoría.

### Pruebas del CDSS (cero falsos negativos)

```typescript
describe('CDSS — seguridad del paciente', () => {
  INTERACTION_PAIRS.forEach(({ drugA, drugB, severity }) => {
    it(`detecta ${drugA} + ${drugB} (${severity})`, () => {
      const alerts = checkInteractions(drugA, [drugB], []);
      expect(alerts.length).toBeGreaterThan(0);
      expect(alerts[0].severity).toBe(severity);
    });
    it(`detecta ${drugB} + ${drugA} (inverso)`, () => {
      const alerts = checkInteractions(drugB, [drugA], []);
      expect(alerts.length).toBeGreaterThan(0);
    });
  });
  it('bloquea un medicamento en mg/kg si falta el peso', () => {
    const result = validateDose('gentamicin', 300, 'iv');
    expect(result.valid).toBe(false);
    expect(result.factors).toContain('weight_missing');
  });
  it('tolera datos de medicamento mal formados', () => {
    expect(() => checkInteractions('', [], [])).not.toThrow();
  });
});
```

Criterio de aprobación: 100 %. Una sola interacción no detectada es un evento de seguridad del paciente.

### Errores que se deben evitar

- Hacer opcional un control del CDSS sin un motivo documentado.
- Mostrar interacciones como notificaciones emergentes.
- Usar el tipo `any` para datos de medicamentos o datos clínicos.
- Escribir los pares de interacción a mano dentro del código en vez de una estructura de datos mantenible.
- Atrapar errores del motor en silencio. Un fallo del CDSS debe verse.
- Dejar pasar la validación por peso cuando falta el peso. Debe bloquear.
- Dejar pasar la validación renal cuando falta la función renal en un medicamento que la exige. Debe bloquear.

## Reglas de dosis verificadas

Cada regla vive en `references/reglas-dosis/` como tres archivos: la regla en TypeScript (datos y funciones puras), sus pruebas y una ficha en Markdown con la fuente, la fecha de verificación y las decisiones de implementación.

| Regla | Indicación | Fuente | Verificada |
|---|---|---|---|
| [Pregabalina](references/reglas-dosis/pregabalina-nph.md) | Neuralgia postherpética, adultos | FDA LYRICA, rev. 11/2026 | 2026-12-09 |

Una regla puede existir en dos runtimes. La de pregabalina está en TypeScript aquí y en Python en `apps/agente-interna`. Las dos ejecutan los mismos casos de `apps/agente-interna/fixtures/casos-dosis.json`, desde [`contrato-dosis.test.ts`](references/reglas-dosis/contrato-dosis.test.ts) y `tests/test_contrato_dosis.py`. Si cambia un umbral en un solo lado, una de las dos suites falla.

**Qué regla construir primero:** [`cola-ajuste-renal.md`](references/reglas-dosis/cola-ajuste-renal.md) lista los 100 fármacos más prescritos que necesitan ajuste renal, con el tipo de acción y la prioridad (A, B o C). La versión legible por máquina está en [`cola-ajuste-renal.json`](references/reglas-dosis/cola-ajuste-renal.json). La cola no trae umbrales: cada umbral se toma de la ficha técnica al construir su regla.

Para añadir una regla:

1. Tome la dosis de una ficha técnica o guía oficial y fechada. No la escriba de memoria.
2. Cree `references/reglas-dosis/<farmaco>-<indicacion>.ts`, `.test.ts` y `.md` con el mismo patrón.
3. Escriba en la ficha cada decisión que la fuente deje ambigua (límites de tramo, unidades, esquemas).
4. Añada una fila a esta tabla.
5. Revise la regla cuando cambie la ficha de origen.

## Contexto colombiano

- Para nombres de medicamentos, use la DCI (denominación común internacional). Para registros y presentaciones, consulte INVIMA.
- Las reglas de dosis y las interacciones deben venir de una fuente verificable y fechada. No las escriba de memoria.
- Este motor apoya la decisión clínica. No reemplaza el juicio del profesional.

## Ejemplos

### Ejemplo 1: interacción

```typescript
const alerts = checkInteractions('warfarin', ['aspirin', 'metformin'], ['penicillin']);
// [{ severity: 'critical', pair: ['warfarin', 'aspirin'],
//    message: 'Mayor riesgo de sangrado', recommendation: 'Evitar la combinación' }]
```

### Ejemplo 2: dosis

```typescript
const ok = validateDose('paracetamol', 1000, 'oral', 70, 45);
// { valid: true, suggestedRange: { min: 500, max: 4000, unit: 'mg' } }

const bad = validateDose('paracetamol', 5000, 'oral', 70, 45);
// { valid: false, message: 'Supera el máximo absoluto de 4000 mg' }

const noWeight = validateDose('gentamicin', 300, 'iv');
// { valid: false, factors: ['weight_missing'] }
```

### Ejemplo 3: NEWS2

```typescript
const result = calculateNEWS2({
  respiratoryRate: 24, oxygenSaturation: 93, supplementalOxygen: true,
  temperature: 38.5, systolicBP: 100, heartRate: 110, consciousness: 'voice'
});
// { total: 13, risk: 'high', escalation: 'Valoración clínica urgente. Considerar UCI.' }
```
