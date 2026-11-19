# =============================================================================
#  Filename: docker/Dockerfile
#
#  Short Description: Production container build using python:3.12-slim and uv.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

FROM python:3.12-slim AS builder

WORKDIR /build

# Install uv for fast, reliable package compilation
COPY --from=ghcr.io/astral-sh/uv:0.1.39 /uv /bin/uv

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# Final runtime image
FROM python:3.12-slim AS runner

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Create non-root user 'app' with UID 10001
RUN groupadd -g 10001 app && \
    useradd -u 10001 -g app -m -s /bin/bash app

# Copy installed site-packages and binaries from builder
COPY --from=builder /usr/local /usr/local

# Copy application source code and configs
COPY --chown=app:app . /app

# Ensure storage directories exist with proper ownership
RUN mkdir -p /app/data /app/.travel_cache && \
    chown -R app:app /app/data /app/.travel_cache

USER app

EXPOSE 8000

ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--loop", "uvloop", "--http", "h11", "--proxy-headers"]
