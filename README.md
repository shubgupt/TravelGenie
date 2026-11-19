# TravelGenie

**Commercial AI Travel Advisory & Autonomous Concierge Platform**  
*Maintainer:* Shubhagam Gupta  
*License:* Proprietary / Commercial Prototype  

---

## Architecture Overview

TravelGenie is an agentic travel advisory platform featuring:
* **Frontend:** Interactive dual-pane web UI powered by **NiceGUI** (conversational chat on the left, reactive Day-by-Day itinerary canvas and live cost breakdown on the right).
* **Backend:** **FastAPI** with `APIRouter` per domain (`/v1/health`, `/v1/chat`, `/v1/trips`) with strict Pydantic v2 schemas.
* **Memory Layer:** Asynchronous SQLite (`aiosqlite`) coupled with local CPU ONNX vector embeddings (**FastEmbed**) for zero-cost semantic recall of user preferences, dietary constraints, and past travel feedback.
* **Deterministic Cache Layer:** **DiskCache** with TTL decorators to cache weather lookups, seasonal recommendations, and lodging options without consuming LLM reasoning tokens or hitting API rate limits.
* **Security & Auth:** **Argon2id** password hashing (`argon2-cffi`) and signed JWT access tokens.
* **Logging & Observability:** Structured logging via **Loguru** and host metric telemetry via **psutil**.

---

## Directory Structure

```
MemMgmt/
├── .agent/
│   └── rules/
│       ├── api-layer.md            # API layer rules & standards
│       ├── devops.md               # Container & process rules
│       └── coding-standards.md     # Hard/soft coding limits
├── .github/
│   └── workflows/
│       └── ci.yml                  # GitHub Actions CI/CD Pipeline
├── configs/
│   └── app_config.yaml             # Application configuration
├── docker/
│   ├── Dockerfile                  # python:3.12-slim + uv non-root build
│   ├── compose.dev.yaml            # Local development compose
│   └── compose.prod.yaml           # Production compose with limits
├── prompts/
│   └── travel_itinerary_v1.jinja2  # Versioned Jinja2 itinerary prompt
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI entrypoint mounting NiceGUI
│   ├── core/                       # Config, loguru logger, argon2 security
│   ├── memory/                     # Async SQLite + FastEmbed vector memory
│   ├── cache/                      # Deterministic TTL tool cache
│   ├── agent/                      # Tools (weather, lodging, dining, costs) & planner
│   ├── api/v1/                     # Version 1 REST API routers
│   └── ui/                         # NiceGUI dual-pane frontend
├── tests/                          # Pytest suite (security, cache, memory, api)
└── pyproject.toml                  # Python 3.12+ project configuration with uv
```

---

## Quickstart

### 1. Run with Docker Compose
```bash
docker compose -f docker/compose.dev.yaml up --build
```
Navigate to `http://localhost:8000` to open the TravelGenie NiceGUI interface and API docs at `http://localhost:8000/docs`.

### 2. Run Locally with `uv`
```bash
# Install uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies and sync virtualenv
uv sync

# Run the FastAPI + NiceGUI server
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Run Automated Tests
```bash
uv run pytest --cov=app --cov-report=term-missing tests/
```

---

## Coding Standards & Invariants
* **Header Block:** Every file starts with the standardized header block containing filename, description, creation date, and author.
* **Hard Limits:**
  * Cyclomatic complexity ≤ 10.
  * Maximum nesting depth ≤ 2 levels.
  * Loguru only (no `print` in production code).
  * Strict type annotations and Google-style docstrings.
