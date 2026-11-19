# =============================================================================
#  Filename: app/agent/llm_client.py
#
#  Short Description: Pluggable LLM client supporting hosted open source inference endpoints.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Pluggable LLM client adapter connecting to hosted open-source inference endpoints."""

import os
from typing import Any, Dict, List, Optional
import httpx
from app.core.config import get_settings
from app.core.logger import logger


class LLMClient:
    """Connects to hosted open-source inference endpoints (e.g. gpt-oss-20b / gpt-oss-120b)."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        strong_model_name: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        """Initializes client with hosted endpoint credentials and model tiers.

        Args:
            base_url: Base URL (reads SV_API_BASE or config).
            model_name: Default task model (reads SV_MODEL or config).
            strong_model_name: Strong model for complex tasks (reads SV_STRONG_MODEL).
            api_key: Bearer token (reads SV_API_KEY or config).
        """
        settings = get_settings()
        self.base_url = (
            base_url
            or os.getenv("SV_API_BASE")
            or settings.sv_api_base
        ).rstrip("/")
        self.model_name = (
            model_name
            or os.getenv("SV_MODEL")
            or settings.sv_model
        )
        self.strong_model_name = (
            strong_model_name
            or os.getenv("SV_STRONG_MODEL")
            or settings.sv_strong_model
        )
        self.api_key = (
            api_key
            or os.getenv("SV_API_KEY")
            or settings.sv_api_key
        )
        logger.info(
            f"Configured LLMClient -> Base: {self.base_url} | "
            f"Task: {self.model_name} | Strong: {self.strong_model_name}"
        )

    async def generate_response(
        self,
        system_prompt: str,
        messages: List[Dict[str, str]],
        use_strong_model: bool = True,
        temperature: float = 0.7,
        max_tokens: int = 1500,
    ) -> Optional[str]:
        """Queries the hosted inference endpoint for a completion.

        Args:
            system_prompt: Cached system instructions.
            messages: Conversation history turns.
            use_strong_model: True to use 120b strong model, False for 20b task model.
            temperature: Sampling temperature.
            max_tokens: Maximum completion token budget.

        Returns:
            Generated text response from the model, or None if endpoint is unreachable.
        """
        selected_model = self.strong_model_name if use_strong_model else self.model_name
        payload: Dict[str, Any] = {
            "model": selected_model,
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        url = f"{self.base_url}/chat/completions"
        logger.debug(f"Calling hosted LLM ({selected_model}) at {url}")

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                res = await client.post(url, json=payload, headers=headers)
                if res.status_code == 200:
                    data = res.json()
                    choices = data.get("choices", [])
                    if choices:
                        content = str(choices[0].get("message", {}).get("content", ""))
                        logger.info(f"Received {len(content)} chars from {selected_model}")
                        return content
                logger.warning(
                    f"Hosted LLM returned status {res.status_code}: {res.text[:120]}"
                )
                return None
        except Exception as exc:
            logger.warning(
                f"Hosted LLM unreachable ({url}): {exc}. "
                "Engaging fallback consultative engine."
            )
            return None
