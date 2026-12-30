# CocoIndex + ChromaDB (SQLite) Local RAG

An incremental document indexing and retrieval pipeline using **CocoIndex** and a local SQLite-backed **ChromaDB** (`PersistentClient`).

> **Version note:** CocoIndex's built-in ChromaDB target lives in the **0.3.x / v0** line. Pin `cocoindex` to `0.3.x` if using the native connector out of the box.

## Project Structure

```text
cocoindex-chromadb-rag/
├── data/
│   └── docs/
│       └── architecture.md
├── index_docs.py
├── run_sync.py
├── retrieve.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Quick Start

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run initial setup and continuous delta sync:

   ```bash
   python run_sync.py
   ```

3. Query the local ChromaDB index:

   ```bash
   python retrieve.py
   ```
