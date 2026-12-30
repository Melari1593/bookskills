# Evidencia y resultados, 2026-12-30

## Publicado
- Jiao et al., *Global phylogeny and taxonomy of Artemisia*, Nature Communications (2025), https://doi.org/10.1038/s41467-025-64039-0. 394 de 505 especies, 202 genes nucleares de copia baja y dos marcadores ribosomales. Es la referencia prioritaria para el parentesco de especies, no el piloto plastidial.
- *Taming the giant: towards a global sectional taxonomy for the big genus Artemisia*, BMC Plant Biology (2026), https://doi.org/10.1186/s12870-026-08951-7. A. annua, A. caruifolia y A. calcicola se clasifican en sección Annuae, subgénero Seriphidium; la sección se reporta hermana del resto de Seriphidium. No se afirma aquí cuál de las otras dos es hermana inmediata de A. annua.
- *Comparative chloroplast genome analysis of Artemisia* (2020), https://doi.org/10.1186/s12864-020-06812-7.
- *New insights into artemisinin regulation*, https://pmc.ncbi.nlm.nih.gov/articles/PMC5647956/. ADS, CYP71AV1, DBR2 y ALDH1 participan en la ruta de A. annua; la conversión final desde ácido dihidroartemisínico es oxidativa no enzimática. CYP71AV1 puede oxidar más allá del aldehído por una vía que compite con DBR2.
- *Single-nucleus transcriptomics reveal the morphogenesis and artemisinin biosynthesis in Artemisia annua glandular trichomes* (2025), https://doi.org/10.1038/s41467-025-63770-y: expresión coordinada en tricomas glandulares. La anotación de un gen en otro taxón no prueba expresión, flujo metabólico ni producción.

## Recuperado de NCBI y calculado
Siete plastomas: OP723193.1 (A. annua), OP723270.1 (A. vulgaris), OP723250.1 (A. scoparia), NC_066024.1 (A. absinthium), PQ850015.1 (A. dracunculus), NC_030785.1 (A. argyi), NC_020320.1 (Chrysanthemum indicum, grupo externo). Cada registro se descargó mediante EFetch; los CDS se extrajeron de sus features, con orientación y traducción validadas. URL: https://www.ncbi.nlm.nih.gov/nuccore/ + accesión. Se eligieron seis CDS plastidiales (matK, rbcL, ndhF, rpoB, psaA, psbA), se alinearon proteínas con FAMSA y se retrotradujeron a codones, se eliminaron columnas con gaps o ambiguas. NJ con distancia p, bootstrap de sitios 500 réplicas semilla 42, 11.670 posiciones retenidas, 74 variables. La topología no sustituye la filogenia nuclear. Los sitios plastidiales se heredan ligados; el soporte mide estabilidad del remuestreo, no resolución de discordancia genética ni error de muestreo de especies.

Anclas de A. annua (nucleótido / proteína):
- ADS AF138959.1 / AAF61439.1
- CYP71AV1 DQ453967.1 / ABE57266.1
- DBR2 EU704257.1 / ACH61780.1
- ALDH1 FJ809784.1 / ACR61719.1

Se descargaron diez CDS/10 proteínas anotadas y se compararon seis pares frente a anclas de familia. CYP71AV1 candidato de A. afra AB706289.1/BAM68809.1: 94.262% de identidad entre 488 pares de residuos, cobertura referencia 100%, 7 columnas con gap en MSA. No es demostración funcional ni ortología validada. ALDH1: no comparación, una secuencia.

## Vacíos y decisiones
Búsquedas NCBI por organismo exacto y título de plastoma completo no devolvieron registros para A. caruifolia ni A. calcicola. Para caruifolia, la búsqueda ITS devolvió PV926463.1 con organismo anotado como A. carvifolia; no se incorporó porque requiere resolución nomenclatural, voucher y homologación de región. No concluir que las secuencias no existen. Se excluyó EU848577.1, anotado como 12-oxophytodienoate reductase-like, no como DBR2 inequívoco. Las variantes de A. annua son registros diferentes, no necesariamente individuos independientes o alelos verificados. No se calculó árbol de genes metabólicos porque el muestreo es escaso y no se resolvió la ortología.
Hipótesis: las especies de Annuae y el candidato CYP71AV1 de A. afra merecen comparación de ortólogos y quimiotipos; evaluar con transcriptómica, proteómica y metabolómica, no con identidad sola. No hay estimaciones de fechas de divergencia ni equivalencia farmacológica.
