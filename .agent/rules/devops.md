# =============================================================================
#  Filename: .agent/rules/devops.md
#
#  Short Description: DevOps, containerization, and process management standards.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

---
# Maintainer: @devops
description: Containerisation & process management. Pulled in when discussing Docker or deployment.
alwaysApply: true
---

- Base image: `python:3.12-slim` + `uv` install.
- Copy in `pyproject.toml` -> run `uv pip install -r <(uv pip compile --quiet)`.
- Non-root user `app` (UID **10001 - adjust if conflict with org standard**).
- Entrypoint: `uvicorn app.main:app --workers $(nproc) --host 0.0.0.0 --port 8000`.
- Multi-stage builds for GPU images (nvidia-runtime).
- Compose: place dev + prod overrides under `docker/compose.*.yaml`.
- Production process manager: `systemd` or `supervisor` inside host; containers remain single-process.
