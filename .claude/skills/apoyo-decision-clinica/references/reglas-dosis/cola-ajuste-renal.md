# Cola de reglas: 100 fármacos prescritos que necesitan ajuste renal

Lista de trabajo para el motor de validación de dosis. Ordena por volumen de prescripción, no por riesgo.

## Qué es y qué no es

- **Es** la lista de los fármacos que necesitan una regla de dosis renal, con el tipo de acción y la prioridad de construcción.
- **No es** una tabla de umbrales. Esta lista no trae cifras de TFG ni de CrCl.
- Cada umbral se escribe en su propio archivo de regla, tomado de la ficha técnica. Regla de la skill: no escribir dosis de memoria.
- La columna "Acción" indica el **tipo** de ajuste, no el valor. El valor se verifica fármaco por fármaco.

## Fuentes

| Dato | Fuente | Fecha |
|---|---|---|
| Ranking de prescripción | ClinCalc DrugStats (MEPS 2014-2024, AHRQ), versión 2026.08, Top 300 de 2024. CC BY-SA 4.0. | consultado 2026-12-29 |
| Umbral de cada fármaco | Ficha técnica (FDA DailyMed, EMA) o guía oficial fechada | pendiente por fármaco |

El ranking es de EE. UU. El patrón de prescripción de Colombia difiere. Revise con el listado del INVIMA y con su propia formulación antes de fijar el orden de construcción.

## Clasificación: cómo se eligió cada fármaco

Un fármaco entra en la lista si cumple al menos uno de estos criterios:

1. Se elimina por vía renal sin cambios en proporción relevante.
2. Su ficha técnica trae una tabla de dosis por función renal.
3. Su ficha técnica fija un umbral de contraindicación por función renal.
4. Acumula un metabolito activo con toxicidad conocida.
5. Daña el riñón o altera el potasio, y por eso se evita o se vigila en enfermedad renal.

**La clasificación de esta lista es propia.** Está construida con criterio farmacológico, no copiada de una lista publicada. Verifique cada fila contra la ficha antes de programar su regla.

## Prioridad

| Nivel | Criterio | Fármacos |
|---|---|---|
| **A** | Margen terapéutico estrecho, daño grave o umbral de contraindicación. Un error causa daño. | 38 |
| **B** | Ajuste claro en ficha. El error causa acumulación o pérdida de eficacia. | 41 |
| **C** | Precaución o vigilancia. El ajuste depende del contexto. | 21 |

Construya A primero. Dentro de cada nivel, siga el orden de prescripción.

## Los 100 fármacos

`#` es el puesto en el Top 300 de 2024. "Regla" dice si ya existe el archivo de regla.

### Prioridad A (38)

| # | Fármaco (DCI) | Clase | Riesgo si no se ajusta | Acción | Regla |
|---|---|---|---|---|---|
| 3 | Metformina | Biguanida | Acidosis láctica | Umbral de contraindicación | — |
| 11 | Gabapentina | Gabapentinoide | Sedación, mioclonías, caídas | Reducir dosis y espaciar | — |
| 25 | Apixabán | Anticoagulante oral directo | Sangrado mayor | Reducir por criterios combinados | — |
| 27 | Insulina glargina | Insulina basal | Hipoglucemia prolongada | Reducir dosis | — |
| 28 | Empagliflozina | iSGLT2 | Pérdida de eficacia; depleción | Umbral de inicio | — |
| 29 | Furosemida | Diurético de asa | Pérdida de eficacia | Aumentar dosis | — |
| 30 | Meloxicam | AINE | Lesión renal aguda | Evitar | — |
| 38 | Ibuprofeno | AINE | Lesión renal aguda | Evitar | — |
| 42 | Cloruro de potasio | Electrolito | Hiperpotasemia grave | Evitar o vigilar | — |
| 44 | Alopurinol | Inhibidor de xantina oxidasa | Hipersensibilidad grave | Reducir dosis | — |
| 50 | Espironolactona | Antagonista de aldosterona | Hiperpotasemia grave | Umbral y vigilancia de K⁺ | — |
| 59 | **Pregabalina** | Gabapentinoide | Sedación, caídas | Reducir y espaciar | ✅ [ficha](pregabalina-nph.md) |
| 66 | Diclofenaco | AINE | Lesión renal aguda | Evitar | — |
| 67 | Insulina lispro | Insulina prandial | Hipoglucemia | Reducir dosis | — |
| 79 | Insulina aspart | Insulina prandial | Hipoglucemia | Reducir dosis | — |
| 80 | Celecoxib | AINE COX-2 | Lesión renal aguda | Evitar | — |
| 96 | Rivaroxabán | Anticoagulante oral directo | Sangrado mayor | Reducir y umbral | — |
| 103 | Valaciclovir | Antiviral | Neurotoxicidad, cristaluria | Reducir y espaciar | — |
| 111 | Baclofeno | Relajante muscular | Encefalopatía | Reducir o evitar | — |
| 112 | Naproxeno | AINE | Lesión renal aguda | Evitar | — |
| 117 | Levetiracetam | Antiepiléptico | Sedación, alteración conductual | Reducir dosis | — |
| 122 | Insulina degludec | Insulina basal | Hipoglucemia prolongada | Reducir dosis | — |
| 135 | Sulfametoxazol/trimetoprima | Antibiótico | Hiperpotasemia, toxicidad | Reducir y umbral | — |
| 137 | Nitrofurantoína | Antibiótico urinario | Fallo terapéutico, neuropatía | Umbral de contraindicación | — |
| 140 | Hidroclorotiazida/triamtereno | Diurético combinado | Hiperpotasemia | Evitar | — |
| 145 | Metotrexato | Antimetabolito | Mielosupresión, mucositis | Reducir y umbral | — |
| 164 | Memantina | Antagonista NMDA | Confusión, mareo | Reducir dosis | — |
| 167 | Litio | Estabilizador del ánimo | Intoxicación | Reducir y vigilar litemia | — |
| 187 | Aciclovir | Antiviral | Neurotoxicidad, cristaluria | Reducir y espaciar | — |
| 188 | Morfina | Opioide | Depresión respiratoria por metabolito | Reducir o cambiar fármaco | — |
| 191 | Nirmatrelvir/ritonavir | Antiviral | Toxicidad | Reducir y umbral | — |
| 192 | Emtricitabina/tenofovir | Antirretroviral | Toxicidad, daño tubular | Espaciar y umbral | — |
| 202 | Ketorolaco | AINE parenteral | Lesión renal aguda | Contraindicado | — |
| 203 | Flecainida | Antiarrítmico | Proarritmia | Reducir dosis | — |
| 206 | Risperidona | Antipsicótico | Sedación, hipotensión, caídas | Reducir e iniciar bajo | — |
| 207 | Colchicina | Antigotoso | Toxicidad grave (digestiva, neuromuscular) | Reducir y umbral | — |
| 216 | Metoclopramida | Procinético | Síntomas extrapiramidales | Reducir dosis | — |
| 218 | Oseltamivir | Antiviral | Toxicidad | Reducir y espaciar | — |

### Prioridad B (41)

| # | Fármaco (DCI) | Clase | Riesgo si no se ajusta | Acción | Regla |
|---|---|---|---|---|---|
| 5 | Lisinopril | IECA | Hiperpotasemia, caída de TFG | Reducir dosis de inicio | — |
| 18 | Hidroclorotiazida | Tiazida | Pérdida de eficacia | Umbral de eficacia | — |
| 22 | Amoxicilina | Betalactámico | Acumulación, convulsiones | Reducir y espaciar | — |
| 26 | Simvastatina | Estatina | Miopatía | Reducir dosis de inicio | — |
| 31 | Acetaminofén/hidrocodona | Opioide combinado | Acumulación de metabolito | Reducir dosis | — |
| 34 | Duloxetina | IRSN | Toxicidad | Umbral de contraindicación | — |
| 37 | Famotidina | Anti-H2 | Confusión, delirio | Reducir o espaciar | — |
| 41 | Tramadol | Opioide atípico | Convulsiones, sedación | Reducir y espaciar | — |
| 47 | Cetirizina | Antihistamínico | Sedación | Reducir dosis | — |
| 51 | Oxicodona | Opioide | Depresión respiratoria | Reducir dosis de inicio | — |
| 53 | Ácido acetilsalicílico | AINE / antiagregante | Lesión renal (dosis analgésica) | Evitar en dosis alta | — |
| 56 | Lamotrigina | Antiepiléptico | Acumulación de metabolito | Reducir en mantenimiento | — |
| 63 | Pravastatina | Estatina | Miopatía | Reducir dosis de inicio | — |
| 71 | Atenolol | Betabloqueador | Bradicardia, hipotensión | Reducir y espaciar | — |
| 72 | Lisdexanfetamina | Psicoestimulante | Toxicidad | Tope de dosis diaria | — |
| 74 | Amoxicilina/clavulanato | Betalactámico + inhibidor | Acumulación | Reducir y umbral de presentación | — |
| 76 | Hidroclorotiazida/lisinopril | Combinación | Hiperpotasemia; pérdida de eficacia | Umbral de la combinación | — |
| 85 | Cefalexina | Cefalosporina | Acumulación | Reducir y espaciar | — |
| 86 | Alendronato | Bisfosfonato | Sin datos de seguridad | Umbral de contraindicación | — |
| 87 | Topiramato | Antiepiléptico | Acidosis, litiasis, sedación | Reducir a la mitad | — |
| 89 | Dapagliflozina | iSGLT2 | Pérdida de eficacia | Umbral de inicio | — |
| 90 | Acetaminofén/oxicodona | Opioide combinado | Depresión respiratoria | Reducir dosis | — |
| 91 | Hidroclorotiazida/losartán | Combinación | Hiperpotasemia; pérdida de eficacia | Umbral de la combinación | — |
| 97 | Fenofibrato | Fibrato | Miopatía, rabdomiólisis | Reducir y umbral | — |
| 107 | Metocarbamol | Relajante muscular | Acumulación del vehículo IV | Evitar o precaución | — |
| 124 | Hidralazina | Vasodilatador | Hipotensión | Espaciar intervalo | — |
| 127 | Sitagliptina | iDPP-4 | Acumulación | Reducir por tramos | — |
| 128 | Glimepirida | Sulfonilurea | Hipoglucemia prolongada | Iniciar bajo y titular | — |
| 129 | Clortalidona | Tiazídico | Pérdida de eficacia | Umbral de eficacia | — |
| 141 | Levocetirizina | Antihistamínico | Sedación | Reducir y espaciar | — |
| 147 | Desvenlafaxina | IRSN | Acumulación | Reducir y tope | — |
| 157 | Metronidazol | Antibiótico/antiparasitario | Acumulación de metabolitos | Reducir en enfermedad grave | — |
| 159 | Ciprofloxacino | Fluoroquinolona | Toxicidad, tendinopatía | Reducir y espaciar | — |
| 160 | Sildenafil | iPDE5 | Hipotensión | Reducir dosis de inicio | — |
| 170 | Cefdinir | Cefalosporina | Acumulación | Reducir y espaciar | — |
| 174 | Fluconazol | Antifúngico azólico | Acumulación | Reducir mantenimiento | — |
| 175 | Rimegepant | Antagonista CGRP | Acumulación | Evitar en enfermedad grave | — |
| 182 | Benazepril | IECA | Hiperpotasemia | Reducir dosis de inicio | — |
| 210 | Oxcarbazepina | Antiepiléptico | Hiponatremia, sedación | Iniciar a la mitad | — |
| 235 | Levofloxacino | Fluoroquinolona | Toxicidad, tendinopatía | Reducir y espaciar | — |
| 244 | Pramipexol | Agonista dopaminérgico | Somnolencia, alucinaciones | Reducir y espaciar | — |

### Prioridad C (21)

| # | Fármaco (DCI) | Clase | Riesgo si no se ajusta | Acción | Regla |
|---|---|---|---|---|---|
| 88 | Tizanidina | Relajante muscular | Hipotensión, sedación | Precaución, iniciar bajo | — |
| 134 | Hidroxicloroquina | Antipalúdico / inmunomodulador | Acumulación | Precaución y vigilancia | — |
| 171 | Sales de magnesio | Electrolito | Hipermagnesemia | Evitar | — |
| 184 | Sacubitrilo/valsartán | ARNI | Hiperpotasemia, hipotensión | Reducir dosis de inicio | — |
| 186 | Nebivolol | Betabloqueador | Hipotensión | Reducir dosis de inicio | — |
| 190 | Amlodipino/benazepril | Combinación | Hiperpotasemia | Umbral de la combinación | — |
| 196 | Enalapril | IECA | Hiperpotasemia | Reducir dosis de inicio | — |
| 209 | Insulina humana / isófana | Insulina | Hipoglucemia | Reducir dosis | — |
| 220 | Dorzolamida/timolol | Antiglaucomatoso tópico | Acidosis metabólica | Evitar en enfermedad grave | — |
| 224 | Acetaminofén/codeína | Opioide combinado | Acumulación de metabolito | Reducir o evitar | — |
| 228 | Bisoprolol | Betabloqueador | Bradicardia | Tope de dosis | — |
| 229 | Solifenacina | Antimuscarínico | Efectos anticolinérgicos | Tope de dosis | — |
| 237 | Ramipril | IECA | Hiperpotasemia | Reducir dosis | — |
| 239 | Mirabegrón | Agonista β3 | Hipertensión, acumulación | Tope y umbral | — |
| 243 | Ubrogepant | Antagonista CGRP | Acumulación | Reducir en enfermedad grave | — |
| 248 | Fexofenadina | Antihistamínico | Acumulación | Reducir dosis | — |
| 258 | Terbinafina | Antifúngico | Acumulación | Evitar según umbral | — |
| 272 | Nabumetona | AINE | Lesión renal aguda | Evitar | — |
| 290 | Micofenolato mofetilo | Inmunosupresor | Toxicidad digestiva, mielosupresión | Tope de dosis | — |
| 292 | Indometacina | AINE | Lesión renal aguda | Evitar | — |
| 296 | Fenazopiridina | Analgésico urinario | Metahemoglobinemia, acumulación | Umbral de contraindicación | — |

## Fármacos muy prescritos que quedaron fuera

Se excluyeron a propósito. Si su fuente dice lo contrario, corrija la lista.

| Fármaco | Motivo de exclusión |
|---|---|
| Atorvastatina, rosuvastatina | Sin ajuste renal en ficha (rosuvastatina sí tiene tope en enfermedad grave: revisar) |
| Levotiroxina | Sin eliminación renal relevante |
| Amlodipino | Sin ajuste renal |
| Losartán, valsartán, irbesartán, telmisartán | Sin ajuste de dosis en ficha; exigen vigilancia de K⁺ y TFG |
| Omeprazol, pantoprazol, esomeprazol | Sin ajuste renal |
| Sertralina, escitalopram, fluoxetina, bupropión | Sin ajuste renal establecido |
| Moxifloxacino | Es la fluoroquinolona que **no** requiere ajuste |
| Doxiciclina | Es la tetraciclina segura en enfermedad renal |
| Azitromicina, clindamicina | Sin ajuste renal |
| Warfarina | Sin ajuste por ficha; se controla por INR |
| Clopidogrel, ticagrelor | Sin ajuste renal |
| Semaglutida, tirzepatida, dulaglutida | Sin ajuste renal |
| Tamsulosina, doxazosina, terazosina | Sin ajuste; precaución en enfermedad grave |
| Benzodiacepinas (alprazolam, lorazepam, clonazepam) | Sin ajuste por ficha; precaución clínica |

Los fármacos sin ajuste también importan: evitan alertas falsas. Regístrelos en el motor con `renalAdjusted: false` para que el sistema no pida la CrCl sin necesidad.

## Cómo usar esta cola

1. Tome el primer fármaco pendiente de prioridad A.
2. Busque su ficha técnica vigente. Anote la revisión y la fecha de consulta.
3. Cree los tres archivos del patrón: `.ts`, `.test.ts` y `.md`.
4. Anote en el `.md` cada decisión que la ficha deje ambigua.
5. Marque la fila con ✅ y añada el enlace.
6. Añada la fila a la tabla de SKILL.md.

Vigile dos cosas en cada regla:

- **La medida.** Unas fichas usan CrCl por Cockcroft-Gault y otras TFGe por CKD-EPI. No son equivalentes. Registre cuál pide cada ficha.
- **El dato faltante.** Si la ficha exige función renal para dosificar, la validación bloquea cuando falta, igual que con el peso.

## Estado

| Prioridad | Total | Con regla | Pendientes |
|---|---|---|---|
| A | 38 | 1 | 37 |
| B | 41 | 0 | 41 |
| C | 21 | 0 | 21 |
| **Total** | **100** | **1** | **99** |

Última actualización: 2026-12-29.
