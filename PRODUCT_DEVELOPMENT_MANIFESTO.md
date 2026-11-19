# =============================================================================
#  Filename: PRODUCT_DEVELOPMENT_MANIFESTO.md
#
#  Short Description: Product Development Manifesto — Rules, Invariants & Decision Framework.
#
#  Creation date: 2026-11-19
#  Author: Shubhagam.Gupta
# =============================================================================

# Product Development Manifesto & Architecture Template
**A Living Framework for Agentic, Spec-Driven, and Zero-Waste Product Engineering**  
**Version:** 1.0.0  
**Custodian:** Shubhagam Gupta (@platform-team)  

---

## 1. Core Engineering Philosophy

This manifesto defines our permanent engineering culture, preferences, and non-negotiable architectural invariants across all AI and software initiatives.

```
       1. SPECIFICATION                   2. REGRESSION HARNESS                3. IMPLEMENTATION
┌──────────────────────────────┐       ┌──────────────────────────────┐       ┌──────────────────────────────┐
│  specs/*.yaml / OpenAPI      ├──────►│  tests/harness/ (RED)        ├──────►│  app/ (GREEN)                │
│  Declarative scenario matrix │       │  Assert domain invariants    │       │  Minimal code to satisfy     │
└──────────────────────────────┘       └──────────────────────────────┘       └──────────────┬───────────────┘
                                                                                             │
                                                                                             ▼
                                                                              ┌──────────────────────────────┐
                                                                              │  4. VERIFICATION GATE        │
                                                                              │  Ruff + Mypy + JUnit XML     │
                                                                              │  reports/junit.xml (CI Pass) │
                                                                              └──────────────────────────────┘
```

1. **Spec-Driven Before Code-Driven (SDD):**
   * Code is an ephemeral implementation detail. The **specification** (in `specs/*.yaml` or OpenAPI contracts) is the durable source of truth.
   * No business logic, tool, or user scenario is created without first defining its declarative contract, expected constraints, and invariant bounds.
2. **AI-Assisted Test-Driven Development (AI-TDD):**
   * AI agents must **never** write application code without first generating or executing a failing regression test harness (**Red Phase**).
   * Tests are asserted on domain and mathematical invariants (e.g. *budget can never exceed ceiling; calendar dates must equal total day count; lodging tier must match budget allocation*).
3. **Zero-Waste / Zero-Cost Prototyping:**
   * Never incur recurring cloud bills during prototyping. Validate product-market fit using embedded, in-process tools (SQLite, FastEmbed, local caching) before adopting managed SaaS (Pinecone, Redis Cloud, OpenAI Embedding APIs).
4. **Deterministic Caching Before Inference:**
   * Never burn LLM reasoning tokens or external API quota on redundant computation. Cache deterministic tool outputs with TTLs and leverage LLM Provider Prompt Caching.

---

## 2. Hard Coding Limits & Structural Rules (Enforced)

The following constraints are hard limits. Any violation must be rejected or refactored:

| Metric | Limit | Rationale & Enforcement |
| :--- | :---: | :--- |
| **Cyclomatic Complexity** | $\le \mathbf{10}$ | Functions exceeding 10 must be split into named private helper functions documented in one sentence. |
| **Max Nesting Depth** | $\le \mathbf{2}$ | Maximum 2 levels of indentation (e.g., `if` inside `for`). Use early-return guard clauses. |
| **Production Logging** | **Loguru Only** | **Zero `print()` statements** in production code. Structured JSON formatting with contextual metadata. |
| **Type Safety** | **Strict (100%)** | `mypy --strict app/` must pass with zero untyped definitions. |
| **Model Validation** | **Pydantic v2 Strict** | All API models must use `model_config = ConfigDict(strict=True, extra="forbid")`. |
| **Standardized Header** | **Mandatory** | Every file must start with the standardized header block containing filename, description, date, and author. |

### Standardized Header Format
```python
# =============================================================================
#  Filename: <<actual filename>>
#
#  Short Description: <<one or two line description of the content>>
#
#  Creation date: YYYY-MM-DD
#  Author: Shubhagam.Gupta
# =============================================================================
```

---

## 3. Architecture & Tech Stack Preferences

### A. Frontend Layer
* **Choice:** **NiceGUI** (Python-based reactive web UI) or **Next.js 14+ (TypeScript)**.
* **Pattern:** Dual-Pane Layout (Conversational chat on the left, reactive visual canvas and cost summary on the right).
* **Communication:** Real-time bi-directional WebSockets and Server-Sent Events (SSE).

### B. Backend & Agent Core
* **Framework:** **FastAPI** with domain-segmented `APIRouter` instances prefixed with `/v1/`.
* **Runtime:** Single-worker Uvicorn with `uvloop` and `h11` behind Nginx/Caddy reverse proxy.
* **Agent Engine:** Pluggable multi-tier inference:
  * **Task Model (`SV_MODEL`):** Fast, lightweight model for routing, intent parsing, and tool parameter extraction.
  * **Strong Model (`SV_STRONG_MODEL`):** High-capacity model for consultative narrative synthesis and multi-constraint reasoning.
  * **Graceful Degradation:** Automatic fallback to template synthesis if inference endpoints are offline.

### C. Memory & Storage Tier
* **Working Memory:** Fast, bounded session context (`collections.deque(maxlen=N)`).
* **Long-Term Memory:** **Asynchronous SQLite (`aiosqlite`) + FastEmbed ONNX local CPU embeddings**. Zero per-token cloud embedding fees, single-file `.db` portability, and sub-15ms vector cosine retrieval.

### D. Caching Tier
* **Tool & Query Cache:** **DiskCache** with deterministic SHA-256 parameter hashing and TTL decorators.
* **Invariant:** Only cache idempotent/read-only tools (`weather`, `lodging`, `seasonality`). Never cache mutating actions (`book`, `charge`, `send_email`).

### E. Observability & Telemetry
* **Tracing Engine:** **Arize Phoenix** running in-process on port `6006` with OpenTelemetry.
* **Semantic Tagging:** All agent spans must carry OpenInference semantic conventions (`openinference.span.kind` as `AGENT`, `LLM`, `TOOL`, or `RETRIEVER`, along with `input.value` and `output.value`).

---

## 4. Containerization & DevOps Standards

* **Base Image:** `python:3.12-slim` + `uv` binary copied from official Astral image.
* **User Isolation:** Runs under unprivileged non-root user `app` with UID `10001`.
* **Dependency Management:** `uv` is the single source of truth. Application dependencies in `pyproject.toml` with `[tool.uv] package = false`.
* **Docker Compose:** Split strictly between development (`docker/compose.dev.yaml`) and production (`docker/compose.prod.yaml`).

---

## 5. Architectural Decision Records (ADRs) Log

| ADR ID | Decision Made | Alternatives Evaluated | Primary Reason for Choice |
| :---: | :--- | :--- | :--- |
| **ADR-001** | **NiceGUI for Frontend** | React / Streamlit / Gradio | Real-time reactive WebSockets in pure Python without frontend/backend state sync friction. |
| **ADR-002** | **FastEmbed + SQLite Vector Memory** | Pinecone / Weaviate / Chroma | \$0 cloud cost, runs locally on CPU via ONNX, single-file DB backup and zero network latency. |
| **ADR-003** | **DiskCache for Tool Memoization** | Hosted Redis / In-memory dict | SQLite-backed persistence across server reloads with zero Redis cloud hosting bills. |
| **ADR-004** | **Dual-Tier Hosted Open-Source LLM** | Direct OpenAI / Anthropic APIs | Data sovereignty and zero per-token cost using hosted `gpt-oss-20b` and `gpt-oss-120b`. |
| **ADR-005** | **Arize Phoenix for AI Observability** | LangSmith / Weights & Biases | 100% open-source, runs in-process on port 6006, native OpenTelemetry & OpenInference spans. |
| **ADR-006** | **Spec-Driven AI-TDD with JUnit XML** | Ad-hoc manual testing | Machine-readable YAML specs execute through Pytest emitting `reports/junit.xml` to gate CI. |
