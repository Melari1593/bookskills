// Pruebas de seguridad de la regla de pregabalina en NPH.
// Criterio de aprobación: 100 %. Ejecutar con Vitest o Jest.
import { describe, expect, it } from 'vitest';
import {
  PREGABALIN_PHN,
  getRenalBand,
  hemodialysisSupplement,
  validatePregabalinPhn,
} from './pregabalina-nph';

describe('pregabalina NPH — validación de dosis', () => {
  it('acepta 150 mg/día BID con CrCl 80', () => {
    expect(validatePregabalinPhn(150, 80, 'BID').valid).toBe(true);
  });

  it('acepta 300 mg/día con CrCl 80', () => {
    expect(validatePregabalinPhn(300, 80, 'TID').valid).toBe(true);
  });

  it('bloquea 600 mg/día con CrCl 45 (máx. 300)', () => {
    const r = validatePregabalinPhn(600, 45, 'BID', 30);
    expect(r.valid).toBe(false);
    expect(r.suggestedRange?.max).toBe(300);
  });

  it('bloquea 100 mg/día con CrCl 10 (máx. 75)', () => {
    expect(validatePregabalinPhn(100, 10, 'QD').valid).toBe(false);
  });

  it('bloquea si falta la CrCl', () => {
    const r = validatePregabalinPhn(150, undefined);
    expect(r.valid).toBe(false);
    expect(r.factors).toContain('renal_missing');
  });

  it('bloquea más de 600 mg/día con función renal normal', () => {
    const r = validatePregabalinPhn(900, 100, 'TID', 30);
    expect(r.valid).toBe(false);
    expect(r.factors).toContain('absolute_max');
  });

  it('bloquea 450 mg/día sin 2 semanas previas con 300 mg/día', () => {
    const r = validatePregabalinPhn(450, 90, 'TID', 5);
    expect(r.valid).toBe(false);
    expect(r.factors).toContain('titration');
  });

  it('acepta 600 mg/día tras 14 días con 300 mg/día y CrCl ≥ 60', () => {
    expect(validatePregabalinPhn(600, 75, 'BID', 14).valid).toBe(true);
  });

  it('bloquea TID con CrCl 20 (solo QD o BID)', () => {
    const r = validatePregabalinPhn(75, 20, 'TID');
    expect(r.valid).toBe(false);
    expect(r.factors).toContain('frequency');
  });

  it('asigna CrCl 30 al tramo estricto 15–30 (decisión clínica)', () => {
    expect(getRenalBand(PREGABALIN_PHN, 30).maxDaily).toBe(150);
    expect(getRenalBand(PREGABALIN_PHN, 30.1).maxDaily).toBe(300);
  });

  it('asigna CrCl 60 al tramo ≥ 60', () => {
    expect(getRenalBand(PREGABALIN_PHN, 60).maxDaily).toBe(600);
  });

  it('lanza error con CrCl negativa en getRenalBand (fallo visible)', () => {
    expect(() => getRenalBand(PREGABALIN_PHN, -1)).toThrow(RangeError);
  });

  it('no lanza con dosis mal formada', () => {
    expect(() => validatePregabalinPhn(Number.NaN, 80)).not.toThrow();
    expect(validatePregabalinPhn(Number.NaN, 80).valid).toBe(false);
  });
});

describe('pregabalina — suplemento posdiálisis', () => {
  it('distingue 50–75 mg QD de 75 mg QD', () => {
    expect(hemodialysisSupplement('50-75_QD')).toEqual([75, 100]);
    expect(hemodialysisSupplement('75_QD')).toEqual([100, 150]);
  });
});
