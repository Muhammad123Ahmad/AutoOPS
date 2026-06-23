# 🚀 Auto-Ops — Full Roadmap & Architecture Plan

## Decisions (Finalized ✅)

| Decision | Choice | Notes |
|---|---|---|
| LLM Provider | **Groq API** (LLaMA / Mixtral) | Fast inference, free tier available |
| Vector DB | **ChromaDB** | Python-native, built-in persistence, metadata filtering |
| Dashboard | **Streamlit** | Simple, fast to build, Python-only |
| Deployment | **Local only** | No cloud for POC |
| Packaging | **Simple local module** | Not pip-installable yet, just importable |
| Error types | **Pipeline-dependent** | Based on simulated pipeline failures |

---

## What Are We Building?

**Auto-Ops** is an AI-powered observability system for data pipelines. When a pipeline fails, Auto-Ops automatically:
1. Captures the error with full context
2. Searches a knowledge base of past errors for similar issues
3. Uses an LLM to perform root cause analysis
4. Suggests an actionable fix (code snippet, SQL correction, config change)

---

## How Will Users Use It?

We will build **3 layers** that work together:

```mermaid
graph TB
    subgraph "User's Environment"
        A["User's Python Pipeline<br/>(ETL / dbt / Airflow / custom)"]
        B["auto_ops module<br/>(import auto_ops)"]
    end

    subgraph "Auto-Ops Core"
        C["Agent Orchestrator"]
        D["LLM via Groq API<br/>(LLaMA 3 / Mixtral)"]
        E["ChromaDB<br/>(Vector Store)"]
        F["Error Knowledge Base<br/>(historical errors + fixes)"]
    end

    subgraph "Streamlit Dashboard"
        G["Error History & Analytics"]
    end

    A -->|"error occurs"| B
    B -->|"structured error"| C
    C --> D
    C --> E
    E --> F
    D -->|"root cause + fix"| C
    C -->|"returns analysis"| B
    C -->|"serves data"| G
    B -->|"logs to console / file"| A
```

---

### Layer 1: Python Module (The Library)

This is the core module users import into their pipeline code. For now it's a local module (not pip-published).

**Setup:**
```bash
# Just clone the repo and install dependencies
pip install -r requirements.txt
```

**Usage Option A — Decorator (simplest):**
```python
from auto_ops import monitor

@monitor(pipeline="sales_etl", step="transform")
def transform_sales_data(df):
    # user's pipeline code
    df["revenue"] = df["quantity"] * df["price"]
    return df
```
> If `transform_sales_data()` throws an error, Auto-Ops automatically captures it, analyzes it, and prints the root cause + suggested fix.

**Usage Option B — Context Manager:**
```python
from auto_ops import AutoOps

ops = AutoOps(api_key="...", pipeline="sales_etl")

with ops.track(step="load"):
    load_data_to_warehouse(df)
```

**Usage Option C — Manual / Explicit:**
```python
from auto_ops import AutoOps

ops = AutoOps(api_key="...")

try:
    run_pipeline()
except Exception as e:
    result = ops.analyze(error=e, pipeline="sales_etl", step="transform")
    print(result.root_cause)
    print(result.suggested_fix)
    print(result.similar_past_errors)
```

> [!NOTE]
> For the POC we'll build **all three patterns** since they share the same core. Option C is built first, then A and B are thin wrappers on top.

---

### Layer 2: Agent Core (The Brain)

This is the core orchestrator that does all the heavy lifting. Since we're running locally, there's **no separate server** — the agent runs in-process. The module calls Groq API directly.

**Key API Endpoints:**

| Endpoint | Method | Purpose |
|---|---|---|
| `POST /api/analyze` | POST | Submit an error for analysis |
| `GET /api/history` | GET | Get past error analyses |
| `GET /api/history/{id}` | GET | Get a specific analysis result |
| `POST /api/knowledge/seed` | POST | Add error-fix pairs to knowledge base |
| `GET /api/knowledge/search` | GET | Search similar errors |
| `GET /api/stats` | GET | Dashboard statistics |

**What happens when `ops.analyze()` is called:**
```
1. Capture structured error (message, traceback, pipeline, step)
2. Generate embedding of the error text (via Groq/HuggingFace embeddings)
3. Query ChromaDB for top-K similar historical errors
4. Build a prompt: current error + similar past errors + their fixes
5. Send to Groq API (LLaMA 3 / Mixtral)
6. Parse LLM response into structured output
7. Store this new error+fix in ChromaDB (learning loop)
8. Return AnalysisResult to caller
```

---

### Layer 3: Streamlit Dashboard (The Eyes)

A simple Streamlit app where users can:
- 📊 View error history & trends
- 🔍 Browse past error analyses with root cause + fix
- 📚 Search the knowledge base
- 🧪 Test the agent: paste an error and get live analysis

> [!NOTE]
> Streamlit keeps this dead simple — pure Python, no frontend build step, looks clean out of the box.

---

## Phased Build Plan (5 Weeks)

### 📅 Week 1 — Foundation & Core Engine

**Goal:** Get the LLM talking and responding to errors.

| Task | Details |
|---|---|
| Project scaffolding | Set up monorepo structure, virtual env, configs |
| LLM integration module | Build wrapper for OpenAI/Gemini API calls |
| Prompt engineering v1 | Design the error analysis prompt template |
| Error schema definition | Define the structured error format (JSON schema) |
| Basic CLI test | Pass a hardcoded error → get LLM analysis back |

**Deliverable:** A Python script where you paste an error and get back a root cause + fix from the LLM.

---

### 📅 Week 2 — Pipeline Simulation & Error Capture

**Goal:** Simulate real pipeline failures and capture them automatically.

| Task | Details |
|---|---|
| Build sample ETL pipelines | 3-4 pipelines that simulate common failures |
| Error types to simulate | SQL errors, missing columns, null constraints, type mismatches, connection timeouts |
| Structured error logger | Captures error + metadata into JSON format |
| Error catalog | Create 15-20 sample error-fix pairs for seeding |

**Simulated Pipeline Examples:**
```
Pipeline 1: CSV → Clean → Load to DB     (fails on: missing column, bad data types)
Pipeline 2: API → Transform → Save        (fails on: timeout, null values)
Pipeline 3: DB → Aggregate → Report       (fails on: SQL syntax, division by zero)
```

**Deliverable:** Pipelines that fail on demand + structured error logs.

---

### 📅 Week 3 — Knowledge Base & Vector Search

**Goal:** Build the memory — store past errors and retrieve similar ones.

| Task | Details |
|---|---|
| Embedding generation | Convert error text → vectors using OpenAI/Gemini embeddings |
| Vector DB setup | Initialize FAISS or ChromaDB |
| Seed knowledge base | Load the 15-20 error-fix pairs from Week 2 |
| Similarity search | Query: "given this new error, find top-3 similar past errors" |
| Retrieval accuracy testing | Verify the right errors are being retrieved |

**Deliverable:** A searchable knowledge base that returns relevant past errors for any new error.

---

### 📅 Week 4 — The Agent (Putting It All Together)

**Goal:** Build the full agent pipeline + the SDK + the API.

| Task | Details |
|---|---|
| Agent orchestrator | Wire up: error → embed → search → prompt → LLM → output |
| FastAPI backend | Expose the agent as REST API endpoints |
| Python SDK (v1) | Build the `auto_ops` package with manual analyze method |
| Response formatter | Parse LLM output into structured result (root cause, fix, confidence) |
| Learning loop | Store new error+fix back into knowledge base |

**Deliverable:** Working SDK + API — submit an error, get back an intelligent analysis.

---

### 📅 Week 5 — Integration, Dashboard & Demo

**Goal:** Polish, document, and demo.

| Task | Details |
|---|---|
| End-to-end testing | Run all simulated pipelines through the full system |
| Web dashboard (basic) | Simple UI showing error history + analyses |
| Mock PR/patch generation | Output fixes as `.py` or `.sql` files |
| Documentation | README, API docs, usage examples |
| Demo preparation | Record or prepare live demo |

**Deliverable:** Working POC + dashboard + documentation + demo.

---

## Project Structure

```
Auto-OPS/
├── 📂 auto_ops/                  # Core Python module
│   ├── __init__.py               # Public API exports
│   ├── client.py                 # AutoOps main client class
│   ├── monitor.py                # @monitor decorator & context manager
│   ├── models.py                 # Pydantic models (ErrorEvent, AnalysisResult)
│   └── utils.py                  # Helpers & formatters
│
├── 📂 agent/                     # AI Agent logic
│   ├── __init__.py
│   ├── orchestrator.py           # Main agent pipeline (the brain)
│   ├── llm_provider.py           # Groq API wrapper
│   ├── prompt_templates.py       # Prompt engineering templates
│   └── embeddings.py             # Embedding generation
│
├── 📂 knowledge/                 # Knowledge Base
│   ├── __init__.py
│   ├── vector_store.py           # ChromaDB integration
│   ├── seed_data.py              # Initial error-fix pairs (15-20 examples)
│   └── knowledge_manager.py      # Add/search/manage knowledge base
│
├── 📂 pipelines/                 # Simulated pipelines (for testing)
│   ├── __init__.py
│   ├── csv_pipeline.py           # CSV ETL: read → clean → load
│   ├── api_pipeline.py           # API fetch → transform → save
│   └── sql_pipeline.py           # DB query → aggregate → report
│
├── 📂 dashboard/                 # Streamlit Dashboard
│   └── app.py                    # Streamlit app entry point
│
├── 📂 data/                      # Data files
│   ├── sample_data/              # Sample CSVs, JSONs for pipelines
│   ├── error_fix_pairs.json      # Seed knowledge base data
│   └── chroma_db/                # ChromaDB persisted storage
│
├── 📂 docs/                      # Documentation
│   └── README.md
│
├── .env.example                  # Environment variables (GROQ_API_KEY)
├── config.py                     # Central configuration
├── main.py                       # Entry point: run demo / test agent
└── requirements.txt
```

---

## Tech Stack (Finalized)

| Component | Choice | Rationale |
|---|---|---|
| Language | Python 3.11+ | Matches team skills, ecosystem support |
| LLM Provider | **Groq API** (LLaMA 3 / Mixtral) | Blazing fast inference, free tier, no GPU needed |
| Embeddings | `sentence-transformers` (local) or Groq | Local = free & private, no API cost for embeddings |
| Vector DB | **ChromaDB** | Python-native, built-in persistence, metadata filtering |
| Dashboard | **Streamlit** | Pure Python, fast to build, looks good by default |
| Data format | JSON + Pydantic models | Structured, validated, serializable |
| Config | python-dotenv + config.py | Simple `.env` file for API keys |

---

## Key Dependencies

```txt
# requirements.txt
groq                    # Groq API client
chromadb                # Vector database
sentence-transformers   # Local embeddings (free, no API cost)
pydantic                # Data models & validation
python-dotenv           # Environment variable management
streamlit               # Dashboard UI
pandas                  # Data manipulation (for pipelines)
rich                    # Beautiful console output
```

---

## Verification Plan

### Automated Tests
- Unit tests for each module (LLM wrapper, embeddings, vector search, agent orchestrator)
- Integration test: end-to-end error → analysis flow
- Accuracy test: verify similar error retrieval returns relevant results

### Manual Verification
- Run each simulated pipeline → verify error capture
- Submit 10+ different errors → review quality of LLM analysis
- Demo the full flow: pipeline fails → module captures → agent analyzes → fix suggested
- Launch Streamlit dashboard → verify error history & live analysis
