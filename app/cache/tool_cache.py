# =============================================================================
#  Filename: app/cache/tool_cache.py
#
#  Short Description: Deterministic tool result caching with TTL and disk persistence.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Deterministic tool caching module backed by DiskCache and in-memory LRU."""

import hashlib
import json
from collections.abc import Callable
from functools import wraps
from typing import Any

from diskcache import Cache

from app.core.config import get_settings
from app.core.logger import logger

_settings = get_settings()
_cache_instance = Cache(_settings.cache_dir)


def compute_cache_key(func_name: str, args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    """Computes a deterministic SHA-256 hash for a function invocation.

    Args:
        func_name: Name of the invoked function.
        args: Positional argument tuple.
        kwargs: Keyword argument dictionary.

    Returns:
        Hexadecimal digest string.
    """
    payload = {
        "func": func_name,
        "args": [str(a) for a in args],
        "kwargs": {k: str(v) for k, v in sorted(kwargs.items())},
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def cached_tool(ttl_seconds: int = 3600) -> Callable[..., Any]:
    """Decorator to cache idempotent tool responses to disk with expiration.

    Args:
        ttl_seconds: Cache time-to-live duration in seconds.

    Returns:
        Decorated callable checking cache before executing.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            key = compute_cache_key(func.__name__, args, kwargs)
            hit = _cache_instance.get(key)
            if hit is not None:
                logger.debug(f"Cache HIT for tool '{func.__name__}' [key: {key[:8]}]")
                return hit

            logger.debug(f"Cache MISS for tool '{func.__name__}' [key: {key[:8]}]")
            result = func(*args, **kwargs)
            _cache_instance.set(key, result, expire=ttl_seconds)
            return result

        return wrapper

    return decorator


def clear_tool_cache() -> None:
    """Clears all records in the persistent tool cache."""
    _cache_instance.clear()
    logger.info("Persistent tool cache cleared successfully.")
