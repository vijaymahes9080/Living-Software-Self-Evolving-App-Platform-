# Living Software Platform 🌐✨

An autonomous, enterprise-grade, fully open-source platform that continuously observes application usage, analyzes user behavior, indexes source code repositories, refactors components, validates against a compile sandbox, and manages deployments with transactional rollback control.

---

## 🏗️ Architecture & Component Blueprint

The system uses a modular design following Clean Architecture principles, running entirely on open-source packages (FastAPI, Next.js, LangGraph, Qdrant, DuckDB, SQLAlchemy, Oxlint) and supporting both offline feature-generation templates and local/online open-source LLM inferences (Hugging Face, OpenRouter, Qwen, Llama).

```
├── backend/                     # FastAPI Application
│   ├── app/
│   │   ├── api/                 # API Route Endpoints (Telemetry, Explorer, Agent, Suggestions)
│   │   ├── core/                # Configuration, Databases, Database Engine Connectors
│   │   ├── models/              # SQLAlchemy Database Schemas
│   │   └── services/            # Core Services (LLM clients, Caching, Analytics, Vector Store)
│   └── requirements.txt
├── frontend/                    # Next.js Dashboard Console (App Router, Tailwind CSS, Monaco Editor)
├── agents/                      # LangGraph Multi-Agent Specialists Graph
│   ├── coordinator.py           # General Coordinator specialist
│   ├── telemetry_agent.py       # Telemetry & Analytical Specialist
│   ├── repository_agent.py      # Code Search & Semantics Specialist
│   └── graph.py                 # LangGraph StateGraph orchestration
├── telemetry/                   # Client Telemetry Collector SDK mock paths
├── repository_engine/           # Python AST & TS/JS parser indexer
├── evolution_engine/            # Granular code mutator & compilation verification sandbox
├── rollback/                    # Snapshot backupper & manual rollback registries
├── vector_db/                   # Centralized Qdrant connection manager scripts
└── scripts/                     # Startup orchestration & telemetry simulator daemons
```

---

## 🚀 Key Modules & Functions

### 1. Telemetry Ingress & Behavior Intelligence
* **Ingress API**: FastAPI endpoints validate and ingest high-frequency events (clicks, loads, views, delays, errors).
* **OLAP DuckDB Engine**: attachment driver connecting sqlite database directly to DuckDB to perform super-fast OLAP queries, flagging screen bottlenecks (> 300ms delays), rage clicks (consecutive clicks close in coords), and unused routes (< 5% traffic).

### 2. Semantic Code Indexing
* **AST Scanners**: Upgraded python parser traversing AST structures (`ast.Import`, `ast.ClassDef`, `ast.FunctionDef`) extracting decorators, imports, and definitions. Same for frontend components using regex scans.
* **Qdrant Vector Store**: Generates embeddings using nomic features and indexes them to enable local semantic codebase lookups.

### 3. Cooperative Agent Graph (LangGraph)
* Runs a cooperative graph where:
  1. **Telemetry Specialist** flags metrics bottlenecks from DuckDB.
  2. **Repository Specialist** searches the codebase semantically to locate files representing the bottleneck.
  3. **Coordinator Specialist** prompts the LLM to get code refactoring diff patches and stores them as pending recommendations.

### 4. Evolution Sandbox & Snapshots Rollback
* **Disk Mutator**: Automatically writes changes to files on disk by matching search blocks exactly and swapping them with replacement blocks.
* **Sandbox Verification**: Runs subprocess compilers (`py_compile` for Python, `oxlint` CLI parser for TSX/JSX) to verify syntax correctness.
* **Backup Snapshot Registry**: Copies target files under `rollback/snapshots/` before modifications, automatically restoring original state if compiler checks fail or user requests manual rollback.

---

## ⚡ Quick Start

### Prerequisites
* Python 3.10+
* Node.js 18+

### Setup & Run
To run all three components in parallel (FastAPI Backend, Next.js Frontend, Telemetry Simulation Daemon), open PowerShell or bash and run the startup script:

**Windows PowerShell:**
```powershell
.\scripts\run_platform.ps1
```

**Linux/macOS Bash:**
```bash
chmod +x scripts/run_platform.sh
./scripts/run_platform.sh
```

---

## 🔌 API Documentation

* **Dashboard Web Interface**: [http://localhost:3000](http://localhost:3000)
* **Backend Swagger Docs**: [http://localhost:3001/docs](http://localhost:3001/docs)

### Primary Endpoints
* `POST /api/v1/telemetry/` - Ingests client event payload.
* `GET /api/v1/telemetry/stats` - Returns CTR ratios, avg latency, and error counts.
* `GET /api/v1/telemetry/insights` - Runs DuckDB diagnostics.
* `POST /api/v1/explorer/index` - Indexes codebase to vector space.
* `POST /api/v1/agent/run` - Runs cooperative multi-agent graph logic.
* `POST /api/v1/suggestions/{id}/apply` - Deploys suggestions and verifies in sandbox.
* `POST /api/v1/suggestions/{id}/rollback` - Manually restores target files from backups.
