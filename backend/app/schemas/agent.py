"""Pydantic schemas for the AI agent chat endpoint."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentMessage(BaseModel):
    role: str = Field(description="user | assistant")
    content: str


class AgentChatRequest(BaseModel):
    message: str
    candidate_id: Optional[int] = None
    conversation_history: List[AgentMessage] = Field(default_factory=list)


class ToolCall(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    result: Any


class AgentChatResponse(BaseModel):
    response: str
    tool_calls: List[ToolCall] = Field(default_factory=list)
    candidate_id: Optional[int] = None
