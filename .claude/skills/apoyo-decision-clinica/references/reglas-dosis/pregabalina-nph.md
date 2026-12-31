# Pregabalina en neuralgia postherpética (adultos)

- **Fuente:** FDA, LYRICA Prescribing Information, revisión 11/2026, Reference ID 5911665, §2.2 y §2.8. [PDF](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021446s047lbl.pdf)
- **Verificado:** 2026-12-09.
- **Alcance:** ficha de EE. UU. Compare presentaciones e indicación con el registro INVIMA antes de usarla en Colombia.
- **Código:** [`pregabalina-nph.ts`](pregabalina-nph.ts) · **Pruebas:** [`pregabalina-nph.test.ts`](pregabalina-nph.test.ts)

## Dosis con CrCl ≥ 60 mL/min

| Paso | Dosis | Cuándo |
|---|---|---|
| Inicio | 150 mg/día: 75 mg c/12 h o 50 mg c/8 h | Día 1 |
| Ajuste | 300 mg/día | Dentro de la primera semana, según eficacia y tolerancia |
| Máximo | 600 mg/día: 300 mg c/12 h o 200 mg c/8 h | Solo si el dolor sigue tras 2–4 semanas con 300 mg/día y esa dosis se tolera |

- Con o sin comida.
- No suspender de golpe. Reducir de forma gradual.

## Ajuste renal (CrCl por Cockcroft-Gault)

| CrCl (mL/min) | Nivel 1 | Nivel 2 | Nivel 3 | Nivel 4 (máx.) | Frecuencia |
|---|---|---|---|---|---|
| ≥ 60 | 150 | 300 | 450 | 600 | c/12 h o c/8 h |
| 30–60 | 75 | 150 | 225 | 300 | c/12 h o c/8 h |
| 15–30 | 25–50 | 75 | 100–150 | 150 | c/24 h o c/12 h |
| < 15 | 25 | 25–50 | 50–75 | 75 | c/24 h |

**Hemodiálisis:** suplemento único justo después de cada sesión de 4 h.

| Esquema diario | Suplemento |
|---|---|
| 25 mg c/24 h | 25 o 50 mg |
| 25–50 mg c/24 h | 50 o 75 mg |
| 50–75 mg c/24 h | 75 o 100 mg |
| 75 mg c/24 h | 100 o 150 mg |

## Alertas

| Situación | Gravedad | Motivo (ficha) |
|---|---|---|
| Opioides, benzodiacepinas u otro depresor del SNC | Mayor | Depresión respiratoria grave, incluso mortal (§5.5, §6.2) |
| EPOC o insuficiencia respiratoria | Mayor | Mismo riesgo respiratorio |
| Edad ≥ 65 años | Menor | Más mareo y confusión; eliminación renal |
| Suspensión brusca | Mayor | Síndrome de retiro |

## Decisiones de implementación

1. **CrCl obligatoria.** El patrón base de `validateDose` omite el ajuste renal si falta la función renal. Para pregabalina eso es inseguro: la regla bloquea con `renal_missing`.
2. **CrCl, no TFGe.** La ficha usa Cockcroft-Gault. El sistema debe calcular la CrCl o pedirla. No trata la TFGe CKD-EPI como equivalente.
3. **Límite de tramo en 30.** La ficha repite el 30 en "30–60" y "15–30". Decisión clínica (Dra. Karla, 2026-12-31): CrCl de 30 exacta usa el tramo estricto 15–30, con máximo de 150 mg/día. El tramo 30–60 empieza por encima de 30 (`minExclusive`). CrCl de 60 usa el tramo ≥ 60, porque la ficha lo dice así.
4. **Suplemento posdiálisis por esquema.** "50–75 mg c/24 h" y "75 mg c/24 h" comparten 75 mg pero tienen suplementos distintos. La función recibe el esquema (`HdRegimen`), no los mg.
5. **Escalada sobre 300 mg/día.** Exige ≥ 14 días previos con 300 mg/día (`daysAt300`).

Este motor apoya la decisión clínica. No reemplaza el juicio del profesional.
