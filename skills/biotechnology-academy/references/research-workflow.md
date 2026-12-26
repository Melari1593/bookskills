# Motor de investigación multiómica v0.3

## Conectores de lectura
| Fuente | Accesión | Datos |
|---|---|---|
| [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25500/) | Gene ID (numérico) | anotación y taxón |
| [UniProt REST](https://www.uniprot.org/api-documentation/) | UniProtKB | anotación, versión, longitud, GeneID cruzado |
| [GEO SOFT](https://www.ncbi.nlm.nih.gov/geo/info/download.html) | GSE / GSM | serie (brief), muestra (quick: hasta 20 filas de sondas) |
| [PRIDE API](https://www.ebi.ac.uk/pride/ws/archive/v2/docs/api-guide.html) | PXD | descripción de proyecto, especie, licencia y DOI si los devuelve; no abundancias |
| [AlphaFold DB](https://alphafold.ebi.ac.uk/) | UniProt | modelos e isoformas, cobertura, versión, métrica de confianza |

Se limitan tamaño, tiempo, reintentos y hosts; HTTPS con validación de certificados. No se realizan descargas masivas, no se almacenan identificadores personales, ni se solicitan credenciales. Una respuesta HTTP 200 que no corresponde al identificador o formato esperado es un error. Para adquisición a gran escala consultar requisitos del proveedor y licencia; no reutilizar datos restringidos.

## Caso incluido: tiroides humana
- NCBI Gene 7173 / [TPO](https://www.ncbi.nlm.nih.gov/gene/7173), [UniProt P07202](https://www.uniprot.org/uniprotkb/P07202/entry).
- [GSE33630](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE33630) y dos muestras públicas [GSM831769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM831769), [GSM831818](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM831818), vista quick.
- [PXD044900](https://proteomecentral.proteomexchange.org/cgi/GetDataset?ID=PXD044900) (PRIDE), metadatos de estudio proteómico.
- [AlphaFold P07202](https://alphafold.ebi.ac.uk/entry/P07202), distinguir modelo canónico e isoformas.

Los estudios comparten interés temático, no pacientes demostrados. Las sondas de ejemplo no se han mapeado a TPO; comparar intensidades RMA descriptivamente, no aplicar inferencia estadística a las dos muestras ni concluir expresión de TPO. PRIDE aporta catálogo, no datos cuantitativos de proteínas. Las estructuras son predicciones. Identidad GeneID/UniProt se verifica con referencia cruzada y taxón.

## Trazabilidad
El registro guarda URL consultada, URL del catálogo, acceso UTC, cabeceras disponibles, tamaño y SHA-256 de la respuesta original, campos seleccionados, hash canónico del registro y versión del motor. El bruto no se conserva; su hash documenta adquisición, no permite auditarlo posteriormente sin recuperarlo. Indicadores D/U de evidencia no equivalen a calidad clínica. El grafo de investigación es distinto del grafo pedagógico; no trasladar relaciones sin revisar semántica, fuente y nivel de evidencia. Registrar correlaciones como descriptivas, no mecanismos causales.

## Ejecución
Desde la skill: `python scripts/research.py verify --records references/public-data`, `python scripts/research.py integrate --records references/public-data --out salida-nueva`. Para datos actualizados `python scripts/research.py case --out captura-nueva`. Los notebooks incorporan los campos públicos seleccionados necesarios y hashes de las capturas; pueden ejecutarse sin red. Consultar fecha y versión.

## Análisis cuantitativo de dos capas
Los CSV RNA/proteína deben tener encabezado exacto `sample_id,feature_id,value`, una combinación única por fila, valores finitos y unidades documentadas. Un manifiesto JSON debe declarar:

```json
{
 "cohort_id":"identificador de cohorte",
 "same_cohort_confirmed":true,
 "data_provenance":"public_deidentified",
 "source_reference":"URL o accesión de la cohorte y fuente del mapeo",
 "rna_units":"unidades originales normalizadas",
 "protein_units":"unidades originales normalizadas",
 "sample_pairs":[{"rna":"RNA1","protein":"PROT1"},{"rna":"RNA2","protein":"PROT2"},{"rna":"RNA3","protein":"PROT3"}],
 "feature_pairs":[{"gene":"ID_GENE","protein":"ID_PROTEIN"}]
}
```

No aceptar el ejemplo como datos reales. El mapeo de muestras y características debe comprobarlo el investigador contra metadatos, isoformas y estudios; el motor no certifica esa correspondencia. Para cada par se calculan n completo, faltantes y Pearson si n>=3 y las dos variables tienen varianza. No imputa, no estima causalidad, no realiza ajuste inferencial; los resultados completos llevan hashes de archivos y manifiesto. No usar pacientes identificables ni datos privados.
