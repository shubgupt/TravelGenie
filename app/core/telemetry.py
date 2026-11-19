# =============================================================================
#  Filename: app/core/telemetry.py
#
#  Short Description: Arize Phoenix AI observability and OpenTelemetry tracing engine.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Arize Phoenix observability engine integrating OpenTelemetry tracing for LLM and agent spans."""

from contextlib import contextmanager
import os
import socket
from typing import Any, Dict, Generator, Optional
from opentelemetry import trace
from opentelemetry.trace import Tracer
from app.core.logger import logger

_TRACER: Optional[Tracer] = None
_PHOENIX_SESSION: Any = None
_TRACER_PROVIDER: Any = None


def _is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Checks if a TCP port is currently open and accepting connections.

    Args:
        port: Port number to probe.
        host: Host address.

    Returns:
        True if the port is occupied, False otherwise.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.3)
            return sock.connect_ex((host, port)) == 0
    except Exception:
        return False


def setup_telemetry(port: int = 6006) -> Optional[str]:
    """Initializes or connects to an existing Arize Phoenix tracer and UI dashboard.

    Args:
        port: The local port for the Phoenix dashboard.

    Returns:
        The active Phoenix UI URL string, or None if initialization fails.
    """
    global _TRACER, _PHOENIX_SESSION, _TRACER_PROVIDER

    try:
        import phoenix as px
        from phoenix.otel import register

        os.environ["PHOENIX_ENABLE_AUTH"] = "false"
        ui_url = f"http://localhost:{port}"

        # 1. Check if Phoenix or gRPC collector (4317) is already running
        already_running = _is_port_in_use(port) or _is_port_in_use(4317)

        if already_running:
            logger.info(f"Connected to active Arize Phoenix dashboard at: {ui_url}")
        else:
            try:
                _PHOENIX_SESSION = px.launch_app(port=port, host="127.0.0.1")
                logger.info(f"Launched in-process Arize Phoenix dashboard at: {ui_url}")
            except Exception as launch_err:
                logger.warning(f"Phoenix launch skipped: {launch_err}")

        # 2. Register OpenTelemetry TracerProvider with Phoenix endpoint
        # Default project to "default" so it appears immediately on the Phoenix home screen
        project_name = os.getenv("PHOENIX_PROJECT_NAME", "default")
        _TRACER_PROVIDER = register(
            project_name=project_name,
            endpoint=f"http://127.0.0.1:{port}/v1/traces",
            batch=False,  # SimpleSpanProcessor exports immediately on span close
        )
        _TRACER = _TRACER_PROVIDER.get_tracer("travelgenie.agent")
        return ui_url

    except Exception as exc:
        logger.warning(
            f"Phoenix telemetry notice: {exc}. Fallback OpenTelemetry tracer engaged."
        )
        _TRACER = trace.get_tracer("travelgenie.fallback")
        return None


def get_tracer() -> Tracer:
    """Returns the configured OpenTelemetry tracer.

    Returns:
        Tracer instance for recording spans.
    """
    global _TRACER
    if _TRACER is None:
        _TRACER = trace.get_tracer("travelgenie.agent")
    return _TRACER


@contextmanager
def trace_span(
    name: str,
    attributes: Optional[Dict[str, Any]] = None,
    span_kind: str = "AGENT",
) -> Generator[trace.Span, None, None]:
    """Context manager for tracing agent execution with OpenInference conventions.

    Args:
        name: Span operation name (e.g. 'agent.consult', 'llm.reasoning').
        attributes: Dictionary of metadata attributes to record on the span.
        span_kind: OpenInference kind ('AGENT', 'LLM', 'TOOL', 'RETRIEVER').

    Yields:
        The active OpenTelemetry Span object.
    """
    tracer = get_tracer()
    with tracer.start_as_current_span(name) as span:
        # Standard OpenInference attribute for Arize Phoenix visualization
        span.set_attribute("openinference.span.kind", span_kind)
        if attributes:
            for key, val in attributes.items():
                span.set_attribute(key, str(val))
        yield span
