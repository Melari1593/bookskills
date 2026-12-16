# Bookskills AI Research Lab 0.5.0

Six laboratory profiles and twelve specialist roles. Sequential orchestration in Python, SQLite run history, optional OpenAI or Ollama provider. No model credentials are committed.

Install requirements.txt, then:
```bash
python -m research_lab "Biomaterial de micelio para ingeniería de tejidos" --lab mycology --output report.json
```
Default mode retrieves library evidence and creates specialist assignments, without LLM calls. The embedding model may download on first use. For Ollama, install and start Ollama, pull a compatible model, set BOOKSKILLS_MODEL to its name, then add --provider ollama. For OpenAI set OPENAI_API_KEY and BOOKSKILLS_MODEL to an available chat model, then add --provider openai. Cloud mode sends question and retrieved passages to the provider; --literature sends the question to public bibliographic services. Do not include confidential patient data. Model calls may cost money.

Run history is stored locally in SQLite (not encrypted). Use --db to select a file. Reports contain unverified generated analyses and require human review. No automatic execution of experiments, citation verification, formal evidence grading, persistent embeddings, dashboard, or LangGraph integration. Unit tests use fake providers; live model and retrieval integration tests remain necessary.
