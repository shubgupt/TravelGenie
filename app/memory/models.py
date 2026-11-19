# =============================================================================
#  Filename: app/memory/models.py
#
#  Short Description: Strict Pydantic schemas for memory facts and trip state.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Data models for long-term user memories and working trip context."""

from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class MemoryRecord(BaseModel):
    """Represents an atomic extracted user memory fact."""

    model_config = ConfigDict(strict=True, extra="forbid")

    id: Optional[int] = None
    user_id: str = Field(..., min_length=1, max_length=128)
    category: str = Field(..., description="e.g. dietary, lodging, loyalty, constraint")
    fact: str = Field(..., min_length=3, max_length=1000)
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class ActiveTripState(BaseModel):
    """In-memory working state of a trip under consultation."""

    model_config = ConfigDict(strict=True, extra="forbid")

    trip_id: str
    user_id: str
    destination: Optional[str] = None
    dates: Optional[str] = None
    travelers_count: int = Field(default=2, ge=1)
    budget_usd: Optional[float] = None
    selected_lodging: Optional[str] = None
    confirmed_activities: List[str] = Field(default_factory=list)
    total_estimated_cost_usd: float = Field(default=0.0)

    def to_summary(self) -> str:
        """Renders trip state into a compact string representation."""
        dest = self.destination or "Undecided"
        dates = self.dates or "Flexible"
        budget = f"${self.budget_usd:,.2f}" if self.budget_usd else "Flexible"
        return (
            f"Destination: {dest} | Dates: {dates} | Travelers: {self.travelers_count} "
            f"| Budget: {budget} | Estimated Total: ${self.total_estimated_cost_usd:,.2f}"
        )
