// Regla de dosis: pregabalina oral en neuralgia postherpética (NPH), adultos.
//
// Fuente: FDA, LYRICA (pregabalin) Prescribing Information, revisión 11/2026,
//   Reference ID 5911665, §2.2 (NPH) y §2.8 (insuficiencia renal, tabla 2).
//   https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021446s047lbl.pdf
// Fecha de verificación: 2026-12-09.
// Ficha de EE. UU.: compare presentaciones e indicación con el registro INVIMA.
//
// Este archivo es datos más funciones puras. No tiene efectos secundarios.

export type Frequency = 'QD' | 'BID' | 'TID';

export interface RenalBand {
  /** Límite inferior de CrCl (mL/min, Cockcroft-Gault). Inclusivo salvo minExclusive. */
  minCrCl: number;
  /** Si es true, el límite inferior no pertenece a este tramo (CrCl > minCrCl). */
  minExclusive?: boolean;
  /** Dosis diaria mínima de inicio en este tramo (mg/día). */
  startDaily: number;
  /** Dosis diaria máxima en este tramo (mg/día). */
  maxDaily: number;
  freq: Frequency[];
}

/** Esquemas de la tabla 2 para CrCl < 15, con su suplemento posdiálisis. */
export type HdRegimen = '25_QD' | '25-50_QD' | '50-75_QD' | '75_QD';

export interface PregabalinPhnRule {
  drug: 'pregabalin';
  indication: 'postherpetic_neuralgia';
  route: 'oral';
  unit: 'mg/día';
  typicalMin: number;
  typicalMax: number;
  absoluteMax: number;
  renalRequired: true;
  renalMetric: 'CrCl_CockcroftGault';
  renalBands: RenalBand[];
  /** Suplemento único justo después de cada sesión de hemodiálisis de 4 h. */
  hemodialysisSupplement: Record<HdRegimen, [number, number]>;
  titration: {
    startDaily: number;
    targetDailyByDay7: number;
    /** Días mínimos con 300 mg/día antes de pasar de 300 mg/día. */
    minDaysAt300BeforeEscalation: number;
  };
  taper: { abruptStopAllowed: false };
  source: { ref: string; revision: string; verified: string; url: string };
}

export const PREGABALIN_PHN: PregabalinPhnRule = {
  drug: 'pregabalin',
  indication: 'postherpetic_neuralgia',
  route: 'oral',
  unit: 'mg/día',
  typicalMin: 150,
  typicalMax: 300,
  absoluteMax: 600,
  renalRequired: true,
  renalMetric: 'CrCl_CockcroftGault',
  // Orden descendente. CrCl 30 cae en el tramo 15–30, el estricto (decisión
  // clínica de la Dra. Karla, 2026-12-31; la ficha repite el 30 en dos tramos).
  // CrCl 60 cae en ≥ 60, porque la ficha dice "greater than or equal to 60".
  renalBands: [
    { minCrCl: 60, startDaily: 150, maxDaily: 600, freq: ['BID', 'TID'] },
    { minCrCl: 30, minExclusive: true, startDaily: 75, maxDaily: 300, freq: ['BID', 'TID'] },
    { minCrCl: 15, startDaily: 25, maxDaily: 150, freq: ['QD', 'BID'] },
    { minCrCl: 0, startDaily: 25, maxDaily: 75, freq: ['QD'] },
  ],
  hemodialysisSupplement: {
    '25_QD': [25, 50],
    '25-50_QD': [50, 75],
    '50-75_QD': [75, 100],
    '75_QD': [100, 150],
  },
  titration: { startDaily: 150, targetDailyByDay7: 300, minDaysAt300BeforeEscalation: 14 },
  taper: { abruptStopAllowed: false },
  source: {
    ref: 'FDA LYRICA 021446s047, Reference ID 5911665',
    revision: '2026-11',
    verified: '2026-12-09',
    url: 'https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021446s047lbl.pdf',
  },
};

export interface DoseCheck {
  valid: boolean;
  message: string;
  suggestedRange: { min: number; max: number; unit: 'mg/día' } | null;
  factors: string[];
}

export function getRenalBand(rule: PregabalinPhnRule, crcl: number): RenalBand {
  if (!Number.isFinite(crcl) || crcl < 0) {
    throw new RangeError(`CrCl inválida: ${crcl}`); // un fallo del CDSS debe verse
  }
  const band = rule.renalBands.find((b) => (b.minExclusive ? crcl > b.minCrCl : crcl >= b.minCrCl));
  if (!band) throw new RangeError(`Sin tramo renal para CrCl ${crcl}`);
  return band;
}

/**
 * Valida una dosis diaria total de pregabalina en NPH.
 * @param dailyDose mg/día totales
 * @param crcl CrCl por Cockcroft-Gault (mL/min). Obligatoria.
 * @param freq frecuencia indicada
 * @param daysAt300 días que el paciente lleva con 300 mg/día (para dosis > 300)
 */
export function validatePregabalinPhn(
  dailyDose: number,
  crcl: number | undefined,
  freq?: Frequency,
  daysAt300?: number,
  rule: PregabalinPhnRule = PREGABALIN_PHN,
): DoseCheck {
  const factors: string[] = [];
  if (!Number.isFinite(dailyDose) || dailyDose <= 0) {
    return { valid: false, message: 'Dosis inválida', suggestedRange: null, factors: ['dose_invalid'] };
  }
  // SEGURIDAD: sin CrCl no hay validación posible → bloquear.
  if (crcl === undefined || !Number.isFinite(crcl) || crcl < 0) {
    return {
      valid: false,
      message: 'Pregabalina exige CrCl (Cockcroft-Gault)',
      suggestedRange: null,
      factors: ['renal_missing'],
    };
  }
  factors.push('renal');
  const band = getRenalBand(rule, crcl);
  const range = { min: band.startDaily, max: band.maxDaily, unit: rule.unit };

  if (dailyDose > rule.absoluteMax) {
    return {
      valid: false,
      message: `Supera el máximo absoluto de ${rule.absoluteMax} mg/día`,
      suggestedRange: range,
      factors: [...factors, 'absolute_max'],
    };
  }
  if (dailyDose > band.maxDaily) {
    return {
      valid: false,
      message: `Supera el máximo de ${band.maxDaily} mg/día para CrCl ${crcl} mL/min`,
      suggestedRange: range,
      factors,
    };
  }
  if (freq && !band.freq.includes(freq)) {
    return {
      valid: false,
      message: `Frecuencia ${freq} no indicada para CrCl ${crcl}; use ${band.freq.join(' o ')}`,
      suggestedRange: range,
      factors: [...factors, 'frequency'],
    };
  }
  // Pasar de 300 mg/día exige ≥ 2 semanas con 300 mg/día (solo aplica si el tramo lo permite).
  if (dailyDose > 300) {
    factors.push('titration');
    if (daysAt300 === undefined || daysAt300 < rule.titration.minDaysAt300BeforeEscalation) {
      return {
        valid: false,
        message: 'Más de 300 mg/día exige 2–4 semanas previas con 300 mg/día bien toleradas',
        suggestedRange: { min: band.startDaily, max: 300, unit: rule.unit },
        factors,
      };
    }
  }
  return { valid: true, message: 'Dentro del rango', suggestedRange: range, factors };
}

/** Suplemento posdiálisis según el esquema de la tabla 2, no solo según los mg. */
export function hemodialysisSupplement(
  regimen: HdRegimen,
  rule: PregabalinPhnRule = PREGABALIN_PHN,
): [number, number] {
  return rule.hemodialysisSupplement[regimen];
}

// Pares de interacción para checkInteractions (bidireccionales al cargarlos).
// Fuente: misma ficha, §5.5 y §6.2 (depresión respiratoria con depresores del SNC).
export const PREGABALIN_INTERACTIONS = [
  { drugA: 'pregabalin', drugB: 'opioid', severity: 'major',
    mechanism: 'Depresión aditiva del SNC',
    clinicalEffect: 'Depresión respiratoria grave, incluso mortal',
    recommendation: 'Iniciar con dosis baja y vigilar sedación y frecuencia respiratoria' },
  { drugA: 'pregabalin', drugB: 'benzodiazepine', severity: 'major',
    mechanism: 'Depresión aditiva del SNC',
    clinicalEffect: 'Depresión respiratoria y sedación',
    recommendation: 'Iniciar con dosis baja y vigilar sedación' },
] as const;
