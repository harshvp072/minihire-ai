"""
AI Agent API route.

POST /api/agent/chat — natural-language interface backed by Gemini function calling
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.agent import AgentChatRequest, AgentChatResponse
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


@router.post("/chat", response_model=AgentChatResponse)
async def agent_chat(
    request: AgentChatRequest,
    db: Session = Depends(get_db),
):
    """
    Natural-language query endpoint.
    Gemini selects and executes backend tools to answer the user's request.
    """
    try:
        svc = AgentService(db)
        return await svc.chat(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error("Agent error: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="The AI agent encountered an error. Please try again.",
        )
