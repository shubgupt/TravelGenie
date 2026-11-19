# =============================================================================
#  Filename: tests/test_telemetry.py
#
#  Short Description: Unit tests for OpenTelemetry tracing and telemetry engine.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Test suite verifying OpenTelemetry tracing contexts and fallback behaviors."""

from app.core.telemetry import get_tracer, trace_span


def test_tracer_instance() -> None:
    """Verifies that an OpenTelemetry tracer is properly provided."""
    tracer = get_tracer()
    assert tracer is not None


def test_trace_span_context() -> None:
    """Verifies that trace_span starts and completes without throwing exceptions."""
    with trace_span("test.operation", attributes={"test_key": "test_val"}) as span:
        assert span is not None
