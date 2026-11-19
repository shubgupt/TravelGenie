# =============================================================================
#  Filename: app/api/v1/endpoints/chat.py
#
#  Short Description: Chat consultation endpoint for travel planning.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Conversational endpoint connecting user queries to TravelGeniePlanner."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from app.agent.planner import TravelGeniePlanner
from app.core.logger import logger
from app.memory.sqlite_memory import AsyncVectorMemory

router = APIRouter(prefix="/chat", tags=["Consultation"])

_memory_singleton: Optional[AsyncVectorMemory] = None


async def get_memory_store() -> AsyncVectorMemory:
    """Dependency provider yielding the initialized AsyncVectorMemory singleton."""
    global _memory_singleton
    if _memory_singleton is None:
        _memory_singleton = AsyncVectorMemory()
        await _memory_singleton.initialize()
    return _memory_singleton


async def get_planner(
    memory: AsyncVectorMemory = Depends(get_memory_store),
) -> TravelGeniePlanner:
    """Dependency provider yielding a configured TravelGeniePlanner instance."""
    return TravelGeniePlanner(memory_store=memory)


class ChatConsultRequest(BaseModel):
    """Strict schema for incoming user chat consultation messages."""

    model_config = ConfigDict(strict=True, extra="forbid")

    user_id: str = Field(default="demo_user", min_length=1, max_length=128)
    message: str = Field(..., min_length=1, max_length=4000)


class ChatConsultResponse(BaseModel):
    """Strict schema for chat consultation response."""

    model_config = ConfigDict(strict=True, extra="forbid")

    reply: str
    itinerary: Dict[str, Any]
    budget: Dict[str, float]
    recalled_memories: List[str]


@router.post("/consult", response_model=ChatConsultResponse)
async def consult_travel_genie(
    request: ChatConsultRequest,
    planner: TravelGeniePlanner = Depends(get_planner),
) -> ChatConsultResponse:
    """Processes consultative travel query and returns recommendations with cost breakdown."""
    logger.info(f"Received API consult request from '{request.user_id}'")
    result = await planner.consult(
        user_id=request.user_id,
        user_message=request.message,
    )

    return ChatConsultResponse(
        reply=result["reply"],
        itinerary=result["itinerary"],
        budget=result["budget"],
        recalled_memories=result["recalled_memories"],
    )
