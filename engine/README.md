# Bookskills Knowledge Engine 0.3.0

Python 3.11 recommended. From repository root:

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests
    python -m engine "biomaterial de micelio para ingeniería de tejidos"
    python -m uvicorn engine.api:app

API: /docs, /search?q=micelio, /recommend?q=micelio.
The first query downloads the multilingual model and builds an in-memory FAISS index from catalogued SKILL.md files. Restart after catalog changes. No commercial API required. Evidence includes source path and character offset. Graph retrieval expands thematic neighbors and matches Graphify concept labels lexically. It does not generate answers, ingest all books, persist vectors, or establish scientific validity. Graphify schema support is limited to nodes with id and edges/links with source/target. No browser integration yet.

## Changelog
0.3.0: multilingual semantic retrieval, graph context, Graphify adapter, recommendations, CLI, API, unit tests.
