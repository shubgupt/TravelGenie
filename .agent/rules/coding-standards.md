# =============================================================================
#  Filename: .agent/rules/coding-standards.md
#
#  Short Description: Code quality standards, hard limits, and behavioral guidance.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

---
description: Code quality standards, hard limits, and behavioral guidance.
globs: "**/*"
alwaysApply: true
---

### Required Standardized Header Block
Every source file MUST begin with:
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

### Prompt Management
- Store templates under `prompts/` – plain Jinja2; version every change.
- Keep prompt revisions in Git for auditability.

### Experimentation & Tracking
- Config: YAML files under `configs/`.
- Track runs with **MLflow**; log params, metrics, artifacts, commit SHA.
- Hyper-parameter search: **Optuna** preferred; log in the same MLflow run.

### Context & Memory Handling
- Manage chat context with `collections.deque` or specialized memory object.
- Stream tokens via FastAPI `EventSourceResponse` when beneficial.

### Safety & Ethics
- Run generated content through `openai_moderation()` (or equivalent) before external display.
- Log moderation outcomes with Loguru.

### Hard Limits (Strictly Enforced)
1. **Cyclomatic complexity** of any function / method <= **10**.
2. **Maximum nesting depth** inside a routine = **2** levels (e.g., `if` inside `for` = OK; deeper requires refactor).
3. Prefer **early returns / guard clauses** to reduce indentation.
4. Extract logic that exceeds these limits into **small, named helper functions** next to caller, documented in one sentence.
5. Multi-axis tensor or matrix kernels may exceed depth only with docstring line starting with `NOTE: deep_loop_exception`.
6. No "clever" boolean algebra that sacrifices clarity; spell out conditions.
7. Every public helper gets an idiomatic one-paragraph Google-style docstring plus test coverage.

### Language & Tooling
- **Python 3.12+**
- Dependency management: **`uv`** (`pyproject.toml` is source of truth).
- Formatting & linting: **`ruff`** (`ruff check .` and `ruff format`).
- Strict **type annotations** everywhere.
- Logging: **`loguru`** only – never `print` in production code.
- Testing: **`pytest`** + `pytest-asyncio` target >= **90%** coverage.

### Spec-Driven & AI-Assisted TDD Protocol (MANDATORY)
1. **Spec First:** Every feature, tool, or constraint MUST originate from an executable specification in `specs/*.yaml` or OpenAPI schema before code is written.
2. **Regression Harness First (Red Phase):**
   - The agent MUST first author or update the test harness under `tests/harness/` or `tests/`.
   - The test must assert input constraints, domain invariants, and mathematical bounds.
   - Run the harness and confirm failure on unimplemented behavior.
3. **Static Analysis & JUnit Gate (Green Phase):**
   - Write the minimal code to satisfy the spec.
   - Gated by:
     - `ruff check app/`
     - `mypy --strict app/`
     - `pytest --junitxml=reports/junit.xml`
   - No feature is considered complete until JUnit XML reports 0 failures and all static gates pass.
