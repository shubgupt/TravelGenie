# =============================================================================
#  Filename: tests/conftest.py
#
#  Short Description: Pytest configuration, fixtures, and async event loop setup.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Pytest shared fixtures and temporary test database setup."""

import os
import tempfile
from collections.abc import AsyncGenerator

import pytest_asyncio

from app.memory.sqlite_memory import AsyncVectorMemory


@pytest_asyncio.fixture
async def temp_memory_store() -> AsyncGenerator[AsyncVectorMemory, None]:
    """Yields an isolated, initialized AsyncVectorMemory using a temporary SQLite file."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        temp_path = f.name

    store = AsyncVectorMemory(db_path=temp_path)
    await store.initialize()

    try:
        yield store
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
