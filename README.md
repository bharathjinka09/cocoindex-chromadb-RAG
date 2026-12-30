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

## Quick Start (Windows PowerShell)

### Prerequisites

- Python 3.10 or later and pip.
- Docker Desktop with the Linux container engine running. Run `docker version`
  and check that it reports a server version.
- Internet access to install dependencies, download the PostgreSQL image, and
  download the embedding model on first use.

CocoIndex uses PostgreSQL for its internal indexing state. ChromaDB stores the
document vectors separately in the local `chromadb_data` directory.

### 1. Install Python dependencies

Open PowerShell in the project directory and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The commands below use the virtual environment directly; activation is not
required. The NumPy constraint in `requirements.txt` is needed for compatibility
with this version of CocoIndex.

### 2. Start PostgreSQL

Run this **once** to create a password-protected PostgreSQL container and a
persistent Docker volume:

```powershell
$bytes = New-Object byte[] 24
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
$password = ([BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()

docker run -d --name cocoindex-rag-postgres --restart unless-stopped `
  -p 127.0.0.1:55432:5432 `
  -e POSTGRES_USER=cocoindex `
  -e "POSTGRES_PASSWORD=$password" `
  -e POSTGRES_DB=cocoindex `
  -v cocoindex-rag-postgres-data:/var/lib/postgresql/data `
  postgres:16
```

The database listens only on localhost, port `55432`. If that port is in use,
choose another host port in the `-p` argument and in the database URL below.
The password is stored in Docker's container configuration and can be read by
users with access to the Docker daemon. This setup is for local development.

Wait until PostgreSQL is ready:

```powershell
docker exec cocoindex-rag-postgres pg_isready -U cocoindex -d cocoindex
```

If it is not accepting connections yet, wait a few seconds and retry. On later
uses, start the existing container instead of creating it again:

```powershell
docker start cocoindex-rag-postgres
```

The named volume retains PostgreSQL data when the container stops. Do not remove
the volume if you want to keep CocoIndex's indexing state.

### 3. Configure and run indexing

In the same PowerShell window, from the project directory, configure the
connection using the password stored in the container:

```powershell
$variables = docker inspect --format '{{json .Config.Env}}' cocoindex-rag-postgres | ConvertFrom-Json
$entry = $variables | Where-Object { $_ -like 'POSTGRES_PASSWORD=*' }
$password = $entry.Substring('POSTGRES_PASSWORD='.Length)
$env:COCOINDEX_DATABASE_URL = "postgresql://cocoindex:${password}@127.0.0.1:55432/cocoindex"
$env:PYTHONUTF8 = "1"

.\.venv\Scripts\python.exe run_sync.py
```

These environment variables apply only to the current PowerShell window; repeat
the configuration when opening a new one. UTF-8 mode allows CocoIndex's
progress output to print in Windows terminals using a legacy encoding.

Wait for `Initial sync:` before querying. Keep this process running to sync
changes in `data\docs` approximately every 10 seconds. Press `Ctrl+C` to stop it.
The first run may take longer while the embedding model downloads.

### 4. Query the index

Open another PowerShell window in the project directory:

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe retrieve.py
```

Add or edit `.md` and `.txt` files in `data\docs` while the sync process is
running; subsequent syncs update the index.

## Troubleshooting

- **`Collection [rag_doc_chunks] does not exist`:** Complete the initial sync
  successfully before running retrieval. Run both commands from the project
  directory so they use the same `chromadb_data` directory.
- **Database is required or connection fails:** Start Docker Desktop and the
  PostgreSQL container, check `pg_isready`, and set `COCOINDEX_DATABASE_URL`
  in the PowerShell window running the sync.
- **`Unsupported type annotation: NDArray[numpy.float32]`:** Install the pinned
  dependencies again with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
- **Docker name or port already in use:** Start the existing project container
  rather than creating another one, or choose a different container name or host
  port and use it consistently in the commands above.
