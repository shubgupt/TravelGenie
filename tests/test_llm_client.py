# =============================================================================
#  Filename: tests/test_llm_client.py
#
#  Short Description: Unit tests for pluggable LLM client adapter and fallback logic.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Test suite for hosted open-source LLM client integration."""

import pytest

from app.agent.llm_client import LLMClient


@pytest.mark.asyncio
async def test_llm_client_initialization() -> None:
    """Verifies that LLMClient reads hosted endpoint configurations properly."""
    client = LLMClient(
        base_url="http://mock-llm-server:8000/v1",
        model_name="openai/gpt-oss-20b",
        strong_model_name="openai/gpt-oss-120b",
        api_key="mock-api-key",
    )

    assert client.base_url == "http://mock-llm-server:8000/v1"
    assert client.model_name == "openai/gpt-oss-20b"
    assert client.strong_model_name == "openai/gpt-oss-120b"
    assert client.api_key == "mock-api-key"


@pytest.mark.asyncio
async def test_llm_client_unreachable_endpoint_fallback() -> None:
    """Verifies that if the endpoint is offline or unreachable, it cleanly returns None without crashing."""
    # Point to a deliberately unreachable port/host to test timeout and fallback
    client = LLMClient(
        base_url="http://127.0.0.1:59999/v1",
        model_name="openai/openai/gpt-oss-20b",
    )

    result = await client.generate_response(
        system_prompt="You are a travel assistant.",
        messages=[{"role": "user", "content": "Hello"}],
    )

    assert result is None
