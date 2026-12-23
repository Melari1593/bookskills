# Proteína en bebidas: grumos, calor, ácido, sal y sedimentación

**Generado:** 2026-12-23 · **Fuentes:** PubMed y la tabla de hidrocoloides de esta misma skill.

Este archivo resuelve cinco fallas de los batidos de proteína. La dosis clínica y la evidencia de masa y fuerza están en `nutraceuticos`, sección 34. Aquí solo está la técnica.

---

## 1. Los cinco problemas

| # | Falla | Causa |
|---|---|---|
| 1 | Grumos ("ojos de pez") | La superficie del grumo se hidrata y encapsula polvo seco adentro |
| 2 | Se cuaja al calentar | La proteína se desnaturaliza y agrega |
| 3 | Se corta con fruta ácida | El pH baja a la zona de agregación |
| 4 | Arenosidad y sedimento | Partículas que no se disuelven y caen |
| 5 | Espuma excesiva | La proteína de suero es tensoactiva |

## 2. Qué polvo tienes en la mano

El porcentaje de proteína decide el peso que debes pesar. **Léelo en la etiqueta del lote, no en una tabla.**

| Tipo | Proteína aproximada | Comportamiento en bebida |
|---|---|---|
| Concentrado de suero | 70–80 % | Más lactosa y más grasa; espuma más |
| Aislado de suero | 90 % o más | Menos lactosa; más astringente; más sensible al pH |
| Hidrolizado de suero | Variable | Sabor más amargo |
| Caseína o caseinato | Variable | Espesa al reposar; **precipita con ácido** |
| Soya, arveja, arroz | 70–85 % | Sedimenta; arenosidad; necesita más suspensión |

Cálculo: `g de polvo = g de proteína que buscas × 100 / % de la etiqueta`.

Los porcentajes de esta tabla son rangos comerciales, no datos verificados en esta búsqueda. **Dato no confirmado.**

## 3. Regla de dispersión en seco (falla 1)

La regla de la skill para evitar grumos es mezclar el hidrocoloide con un sólido seco: **10 veces su peso para la xantana** (`hidrocoloides.md`, tabla de fallas).

En un batido, el propio polvo de proteína cumple ese papel: hay 28 g de polvo por 0,45 g de xantana, muy por encima de 10:1.

1. Mezcla en seco la xantana con el polvo de proteína. Revuelve 20 s.
2. Pon la mitad del líquido **frío** en el vaso.
3. Añade la mezcla seca de a poco, batiendo.
4. Añade el resto del líquido.

*La regla de 10 veces está validada con azúcar, glicerol, alcohol o aceite, no con polvo de proteína. La adaptación es una interpretación de esta skill.*

## 4. Calor (falla 2)

**No hay una sola temperatura segura.** Las condiciones en que el suero se desnaturaliza y agrega dependen del pH, del tipo y la concentración de iones, de los cosolutos, de la concentración de proteína, y de la temperatura **y su duración** ([Ryan 2013](https://doi.org/10.1111/1750-3841.12207)).

Datos concretos de los estudios:

- Un aislado de suero al 5 % calentado a **80 °C por 15 min** se agregó y dio dispersión turbia cuando había 100 mM de NaCl ([Wang 2013](https://doi.org/10.1021/jf304506n)).
- En leche descremada, el comportamiento cambia por encima de **60 °C**: la leche calentada a 60 °C o menos agregó rápido con cuajo, y la calentada por encima de 60 °C tuvo fase de retardo larga ([Anema 2011](https://doi.org/10.1021/jf201198s)).

**Regla operativa:** prepara y sirve la bebida de proteína **fría**. No la hiervas, no la cocines y no la uses como base de una salsa caliente. Si necesitas una preparación tibia, añade la proteína al final, fuera del fuego, por debajo de 50 °C *(interpretación; no hay una cifra validada para esta aplicación)*.

## 5. pH (falla 3)

La zona de riesgo del suero está entre **pH 4 y 6**.

En un estudio de estabilidad térmica a pH 4,0 a 6,0, a **pH 4,0** bastó poco quitosano para evitar la desnaturalización y la agregación por calor; a **pH 5,5 y 6,0** las proteínas formaron complejos electrostáticos con el quitosano, y solo esos complejos dieron dispersiones estables hasta 20 días ([Zhao 2017](https://doi.org/10.1002/jsfa.7904)). Sin el estabilizante, la dispersión en ese rango no se mantuvo.

Consecuencias prácticas:

| Base | Qué pasa | Qué hacer |
|---|---|---|
| Leche (pH cercano a neutro) | Estable | Es la base más fácil |
| Banano, papaya, mango | Poco ácidos | Van bien con leche |
| Maracuyá, piña, naranja, limón | Bajan el pH a la zona de riesgo | **Sin leche.** Usa aislado de suero en agua |
| Yogur o kéfir | Ya está ácido y ya tiene proteína | No añadas caseinato |

**La caseína precipita con ácido antes que el suero.** Si la bebida lleva fruta ácida, no uses caseína ni caseinato. *El punto isoeléctrico exacto de la caseína no se verificó en esta búsqueda: dato no confirmado.*

## 6. Sal y concentración (falla 2 y 3)

La sal favorece la agregación: 100 mM de NaCl bastaron para volver turbia una dispersión de aislado al 5 % calentada a 80 °C ([Wang 2013](https://doi.org/10.1021/jf304506n)).

No añadas sal a una bebida de proteína que vayas a calentar o que esté en la zona de pH 4 a 6. Tampoco la hagas muy concentrada: a más proteína, más probabilidad de agregar.

## 7. Suspensión y arenosidad (falla 4)

Valores de `hidrocoloides.md` (Lersch, *Texture* v2.2):

| Objetivo | Xantana (% p/p) |
|---|---|
| Bebida que se mantiene fluida y sostiene el polvo | 0,15–0,2 |
| Suspender cacao o proteína vegetal que sedimenta | 0,25 |
| Salsa espesa (demasiado para beber) | 0,7–1,5 |

La xantana tolera pH 1 a 13, ácidos, sales, calor y hasta 60 % de etanol, así que sirve también en la versión ácida. No gelifica sola. EFSA 2017: no necesita IDA numérica.

Cálculo: `g de xantana = % × g de líquido / 100`.

**Si queda baboso, baja la xantana.** Añadir más líquido no corrige una textura viscosa.

## 8. Espuma (falla 5)

La proteína de suero es tensoactiva: estabiliza espumas. Eso sirve para un aire, pero no para un vaso que se quiere beber.

- Licúa **30 s**, no más.
- Deja reposar **2 min** antes de servir.
- Si quieres espuma a propósito, la xantana al 0,5–0,8 % la estabiliza (`hidrocoloides.md`).

## 9. Tres recetas base

### 9.1 Batido lácteo (la base fácil)

| Ingrediente | g | % |
|---|---|---|
| Leche entera fría | 200,0 | 69,2 |
| Aislado de proteína de suero | 28,0 | 9,69 |
| Banano maduro | 60,0 | 20,8 |
| Goma xantana | 0,45 | 0,156 |
| Canela de Ceilán | 0,5 | 0,17 |

Proceso y fallas: sección 34 de `nutraceuticos`.

### 9.2 Bebida ácida sin leche (para fruta ácida)

| Ingrediente | g | % |
|---|---|---|
| Agua fría | 220,0 | 77,9 |
| Aislado de proteína de suero | 28,0 | 9,91 |
| Pulpa de maracuyá | 30,0 | 10,6 |
| Goma xantana | 0,45 | 0,159 |
| Sal | 0 | 0 |

1. Mezcla en seco la xantana con el polvo.
2. Añade el agua fría de a poco, batiendo.
3. Añade la pulpa **al final**, con la bebida ya homogénea.
4. Sirve de inmediato. **Sin sal y sin calor.**

Por qué: el aislado de suero resiste mejor el pH bajo que la caseína, y añadir el ácido al final acorta el tiempo que la proteína pasa en la zona de riesgo *(interpretación)*.

### 9.3 Batido de proteína vegetal (contra la arenosidad)

| Ingrediente | g | % |
|---|---|---|
| Bebida vegetal fría | 200,0 | 68,2 |
| Proteína de arveja o soya | 30,0 | 10,2 |
| Banano maduro | 60,0 | 20,5 |
| Goma xantana | 0,73 | 0,25 |
| Canela de Ceilán | 0,5 | 0,17 |

Sube la xantana a 0,25 % porque la proteína vegetal sedimenta más. Bate otra vez antes de servir.

A seis semanas o más, la soya da los mismos resultados que el suero en fuerza y masa magra ([Messina 2018](https://doi.org/10.1123/ijsnem.2018-0071)).

## 10. Tabla de fallas

| Síntoma | Causa | Corrección |
|---|---|---|
| Grumos | Polvo de golpe, o sobre líquido caliente | Mezcla en seco; añade de a poco sobre líquido frío |
| Copos o cuajo | Calor, o fruta ácida con leche o caseína | Sirve frío; con fruta ácida usa aislado en agua |
| Turbio y con partículas tras calentar | Sal más calor | Quita la sal; no calientes |
| Sedimento arenoso | Proteína vegetal o cacao | Xantana 0,25 % y batir antes de servir |
| Espuma que no baja | Licuado largo | 30 s y 2 min de reposo |
| Baboso | Exceso de xantana | Baja a 0,1 %; no añadas líquido |
| Separación en la nevera | Reposo | Bate otra vez; prepárala al momento |

## 11. Seguridad

- **No es una técnica de conservación.** Una bebida de proteína es un medio rico para bacterias. Prepárala al momento, mantenla en frío y deséchala si lleva horas a temperatura ambiente *(interpretación; sin dato de vida útil en esta búsqueda)*.
- **No la pasteurices en casa.** Calentarla la cuaja antes de pasteurizarla.
- **Alergia a proteína de leche de vaca**, distinta de la intolerancia a la lactosa. Declara el ingrediente si la preparas para otra persona.
- **Soya** es alergeno declarable.
- **Metales pesados y dosis:** ver la sección 34 de `nutraceuticos`.
- **Xantana:** no la uses en menores de 12 semanas (EFSA 2017 excluye esa edad).

## 12. Datos no confirmados

- Temperatura exacta de desnaturalización de la β-lactoglobulina y de la α-lactoalbúmina en bebida.
- Punto isoeléctrico de la caseína y del suero.
- Porcentajes de proteína por tipo de polvo (los de la sección 2 son rangos comerciales).
- Umbral de xantana a partir del cual la bebida se percibe babosa.
- Vida útil en nevera de un batido casero.
- Validez de la regla de dispersión en seco de 10:1 con polvo de proteína en lugar de azúcar.
- Temperatura máxima para añadir proteína a una preparación tibia.

## 13. Log de búsqueda

| Fuente | Fecha | Query | Resultados |
|---|---|---|---|
| PubMed | 2026-12-23 | `whey protein beverage denaturation aggregation heat pH stability` | 18 (4 leídos) |
| PubMed | 2026-12-23 | `plant versus animal protein supplementation lean mass strength meta-analysis` | 1 |
| Interno | 2026-12-23 | `hidrocoloides.md`: xantana, tabla de fallas, EFSA | — |

## 14. Referencias

1. Ryan KN, Zhong Q, Foegeding EA. Use of whey protein soluble aggregates for thermal stability — a hypothesis paper. *J Food Sci*. 2013;78(8):R1105-15. [doi:10.1111/1750-3841.12207](https://doi.org/10.1111/1750-3841.12207)
2. Zhao Z, Xiao Q. Effect of chitosan on the heat stability of whey protein solution as a function of pH. *J Sci Food Agric*. 2017;97(5):1576-1581. [doi:10.1002/jsfa.7904](https://doi.org/10.1002/jsfa.7904)
3. Wang W, Zhong Q, Hu Z. Nanoscale understanding of thermal aggregation of whey protein pretreated by transglutaminase. *J Agric Food Chem*. 2013;61(2):435-46. [doi:10.1021/jf304506n](https://doi.org/10.1021/jf304506n)
4. Anema SG, Lee SK, Klostermeyer H. Rennet-induced aggregation of heated pH-adjusted skim milk. *J Agric Food Chem*. 2011;59(15):8413-22. [doi:10.1021/jf201198s](https://doi.org/10.1021/jf201198s)
5. Messina M, Lynch H, Dickinson JM, Reed KE. No difference between the effects of supplementing with soy protein versus animal protein on gains in muscle mass and strength. *Int J Sport Nutr Exerc Metab*. 2018;28(6):674-685. [doi:10.1123/ijsnem.2018-0071](https://doi.org/10.1123/ijsnem.2018-0071)
6. Lersch M. *Texture: A hydrocolloid recipe collection*, v2.2 — vía `hidrocoloides.md` de esta skill.
7. EFSA ANS Panel. Re-evaluation of xanthan gum (E 415). *EFSA J*. 2017. [doi:10.2903/j.efsa.2017.4909](https://doi.org/10.2903/j.efsa.2017.4909)
