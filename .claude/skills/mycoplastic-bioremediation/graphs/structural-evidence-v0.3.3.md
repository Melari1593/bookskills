# MycoPlastic — graph v0.3.3

Date: 2026-12-25. Graph-only update; the engine release remains unchanged.

- 61 → 69 nodes and 62 → 76 edges.
- 4 verified structural records: one X-ray structure and three predicted structures.

| Protein | Record | Structural evidence | Metric |
|---|---|---|---|
| Q12718 | [1GYC](https://www.rcsb.org/structure/1GYC) | X-ray crystallography | 1.90 Å; R-free 0.212 |
| Q12718 | [AlphaFold](https://www.rcsb.org/structure/AF_AFQ12718F1) | Prediction | Global pLDDT 96.03 |
| Q12719 | [AlphaFold](https://www.rcsb.org/structure/AF_AFQ12719F1) | Prediction | Global pLDDT 95.31 |
| Q12739 | [AlphaFold](https://www.rcsb.org/structure/AF_AFQ12739F1) | Prediction | Global pLDDT 93.34 |

1GYC is mapped to Q12718 but its 499-residue mature chain has sequence discrepancies relative to the UniProt reference; the [wwPDB validation report](https://files.rcsb.org/validation/view/1gyc_full_validation.pdf) lists seven. The crystal structure resolves four copper centers. The AlphaFold models are predicted conformations, not evidence of binding, catalysis, or PE degradation. Enzyme annotation EC 1.10.3.2 and CAZy AA1_1 are represented separately, with source-specific evidence. O60199 metadata is now verified as unreviewed, transcript-level, 533 residues; UniProt links to AlphaFold but its independent model confidence was not confirmed. A verified model for G9M4T7 was not established in this update.

## Evidence boundary

All new edges remain U on the PE/EPE biodegradation axis. Original level-A UV-treated PE evidence is unchanged. Structural and general biochemical annotation cannot establish activity against intact PE/EPE or an individual enzyme's mineralization capability. No docking, structural alignment, or laboratory experiments were performed; the graph stores links to public structure records, not coordinate files.

## Validation

Unique nodes and source IDs; all edge endpoints and source references resolved; original A edges preserved; new edges U; embedded HTML graph matches JSON. The browser UI is not a molecular viewer; structure links open the source's viewer.

The explorer's JavaScript was also exercised in a minimal DOM harness: initial edge list, node buttons, structural-record search, source link, and empty-result behavior passed. A full browser visual test was not performed.
