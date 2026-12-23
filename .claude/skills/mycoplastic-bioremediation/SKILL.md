---
name: mycoplastic-bioremediation
description: Investiga micorremediación de polímeros, evidencia de mineralización, enzimas y alternativas de embalaje de micelio.
---
# MycoPlastic Bioremediation v0.3.0
## Flujo
1. Identificar polímero, aditivos, origen y pretratamiento; confirmar mediante ATR-FTIR cuando sea posible.
2. Consultar references/evidence.md y buscar literatura primaria actualizada. Registrar DOI, cepa, polímero, controles, condiciones, duración y limitaciones.
3. Distinguir colonización, fragmentación, pérdida de masa, reducción de peso molecular y mineralización. No equipararlas.
4. Consultar datasets/fungi-polymer.csv y graphs/fungi-enzyme-polymer.json; las relaciones candidatas no prueban causalidad.
5. Diseñar evaluación conceptual con controles abióticos, positivos y blancos de respiración. Priorizar balance de carbono, SEC, FTIR y ecotoxicidad.
6. Entregar tabla de evidencia, hipótesis, vacíos, riesgos y referencias verificadas.
## Seguridad
No recomendar cultivo doméstico de hongos oportunistas o fitopatógenos, enriquecimiento de cepas ambientales desconocidas ni liberación ambiental. Priorizar análisis bibliográfico y sistemas enzimáticos caracterizados en instalaciones autorizadas. No declarar compostable un plástico colonizado. No usar residuos tratados en alimentos o suelos sin validación.
## Integración
Complementar biotech-research, genome-to-proteome y biophysics-research si están disponibles; no asumir que están instaladas.
## Salida
Informe con nivel de evidencia, trazabilidad, controles, incertidumbres y alternativas de sustitución del EPE.

## Módulos v0.2
- Genómica: genomics/gene-families.csv y genome-annotations.json. Recuperar accesiones reales por especie y cepa; no inventarlas.
- Proteómica: proteomics/enzyme-candidates.csv y secretome-evidence.json. Distinguir predicción, expresión, secreción y actividad demostrada.
- Polímeros: polymers/polymer-properties.json. No extrapolar resultados entre PE, PET, PU, PP, PS y PVC.
- Grafo: graphs/fungi-gene-protein-polymer.json y interactive-graph.html (explorador de relaciones local).
- Modelos: models/carbon_balance.py y molecular_weight.py, además del modelo anterior.
- Evidencia: evidence/scientific-evidence.csv; verificar fuentes primarias antes de promover una hipótesis a evidencia.
- Investigación: research/research-gaps.md e industrial-feasibility.md.
## Estado de validación
Versión inicial ampliada: familias candidatas, no accesiones verificadas; registros genómicos y secretómicos pendientes de recuperación; código y explorador pendientes de pruebas de ejecución. No constituye validación experimental.

## Módulos v0.3
- Ejecutar scripts/research.py para recuperar metadatos públicos de Europe PMC y UniProt, con errores explícitos y salida JSON. No confundir anotación con actividad.
- Usar evidence/record-template.json y scripts/evidence.py para clasificación A/B/C/D/U tras revisión manual.
- Consultar research/reproducible-workflow.md para trazabilidad, dominios, ortología y estructuras existentes.
- Ejecutar python -m unittest discover -s tests para verificar el clasificador.
- Estado: recuperación en vivo y pruebas pendientes; ortología, PRIDE y estructuras son pasos documentados, no integraciones automáticas. No se han recuperado nuevas accesiones en esta publicación.
