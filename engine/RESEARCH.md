# Research Engine 0.4.0

Install dependencies from requirements.txt. Run:
```bash
python -m engine.research_cli "biomaterial de micelio para ingeniería de tejidos" --output report.json
python -m engine.research_cli "fungal mycelium tissue engineering scaffold" --literature --output report.json
python -m unittest discover -s tests
python -m uvicorn engine.api:app
```
API: GET /research?q=...&literature=false. External search is opt-in and sends the query to PubMed and OpenAlex. OpenAlex may require an API key or impose limits; errors are returned explicitly. No full-text appraisal, autonomous hypothesis generation, or novelty verification. Coverage is a lexical heuristic over retrieved chunks. The hypothesis and study design are templates. Existing v0.3 index remains in memory and ingests catalogued SKILL.md only. No dashboard or multiagent execution yet.
