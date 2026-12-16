# Scientific Evidence Engine 0.5.1

Run from repository root:
```bash
python -m research_lab.evidence_cli research_lab/evidence_example.json
python -m unittest discover -s tests -v
```
Add --verify-pmid for opt-in PubMed metadata lookup. Example records are synthetic. Study designs and domain judgments must be entered by a human reviewer; missing judgments stay incomplete. Clinical GRADE worksheet is downgrade-only, outcome-specific and provisional; not suitable for automatically grading preclinical studies. RoB 2-inspired worksheet does not implement official signaling questions. Screening records support exclusion reasons and counts, not complete PRISMA reporting. Citation ID audit checks identifiers only. This is a standalone module, not yet integrated into the multiagent report.

Methodology references:
- https://www.riskofbias.info/welcome/rob-2-0-tool
- https://www.gradeworkinggroup.org/
- https://www.prisma-statement.org/
