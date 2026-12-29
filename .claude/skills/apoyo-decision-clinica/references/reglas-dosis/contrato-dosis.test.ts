// Contrato compartido: esta regla en TypeScript y su puerto en Python
// (apps/agente-interna/agente_interna/dosis.py) deben coincidir.
//
// Los dos runtimes ejecutan los mismos casos de
// apps/agente-interna/fixtures/casos-dosis.json.
// Si alguien cambia un umbral en un solo lado, una de las dos suites falla.
//
// Python: python3 -m pytest tests/test_contrato_dosis.py
// Node:   vitest run contrato-dosis.test.ts
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  PREGABALIN_PHN,
  hemodialysisSupplement,
  validatePregabalinPhn,
  type Frequency,
  type HdRegimen,
} from './pregabalina-nph';

interface Caso {
  id: string;
  dosis_diaria: number;
  crcl: number | null;
  frecuencia: Frequency | null;
  dias_en_300: number | null;
  valida: boolean;
  factor?: string;
  max_esperado?: number;
}

const aqui = dirname(fileURLToPath(import.meta.url));
const RUTA = resolve(aqui, '../../../../../apps/agente-interna/fixtures/casos-dosis.json');
const DATOS = JSON.parse(readFileSync(RUTA, 'utf-8')) as {
  farmaco: string;
  indicacion: string;
  casos: Caso[];
  suplemento_hemodialisis: { esquema: HdRegimen; suplemento: [number, number] }[];
};

// El puerto en Python usa nombres en español para los factores. Esta tabla
// traduce al nombre que usa la regla en TypeScript.
const FACTOR: Record<string, string> = {
  renal_faltante: 'renal_missing',
  max_absoluto: 'absolute_max',
  dosis_invalida: 'dose_invalid',
  titulacion: 'titration',
  frecuencia: 'frequency',
};

describe('contrato de dosis: pregabalina en NPH', () => {
  it('el archivo de casos describe el fármaco esperado', () => {
    expect(DATOS.farmaco).toBe('pregabalina');
    expect(DATOS.indicacion).toBe('neuralgia_postherpetica');
    expect(DATOS.casos.length).toBeGreaterThanOrEqual(13);
  });

  DATOS.casos.forEach((caso) => {
    it(`${caso.id}`, () => {
      const r = validatePregabalinPhn(
        caso.dosis_diaria,
        caso.crcl ?? undefined,
        caso.frecuencia ?? undefined,
        caso.dias_en_300 ?? undefined,
      );
      expect(r.valid, `${caso.id}: ${r.message}`).toBe(caso.valida);
      if (caso.factor) {
        expect(r.factors).toContain(FACTOR[caso.factor] ?? caso.factor);
      }
      if (caso.max_esperado !== undefined) {
        expect(r.suggestedRange?.max).toBe(caso.max_esperado);
      }
    });
  });

  DATOS.suplemento_hemodialisis.forEach((fila) => {
    it(`suplemento posdiálisis ${fila.esquema}`, () => {
      expect(hemodialysisSupplement(fila.esquema, PREGABALIN_PHN)).toEqual(
        fila.suplemento,
      );
    });
  });
});
