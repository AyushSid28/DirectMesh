from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List
from d2c.data.models.base import get_session
from d2c.core.conversation.manager import ConversationManager
from d2c.core.ai.agent_manager import AgentManager
import os

router = APIRouter()

# Initialize agent manager and conversation manager
agent_manager = AgentManager(os.getenv("OPENAI_API_KEY", ""))
conversation_manager = ConversationManager(agent_manager)

@router.get("/history/{customer_id}")
async def get_conversation_history(
    customer_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get conversation history for a customer across all channels"""
    try:
        history = await conversation_manager.get_conversation_history(
            session, customer_id
        )
        return {
            "customer_id": customer_id,
            "conversations": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/handoff")
async def human_handoff(
    conversation_id: int,
    session: AsyncSession = Depends(get_session)
):
    """Transfer conversation to human agent"""
    try:
        # TODO: Implement human handoff logic
        return {
            "conversation_id": conversation_id,
            "status": "transferred",
            "assigned_to": "human_queue"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reply")
async def send_reply(
    conversation_id: int,
    message: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Send reply to a conversation"""
    try:
        # TODO: Implement reply sending logic
        return {
            "conversation_id": conversation_id,
            "status": "sent",
            "message_id": "generated_id"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/active")
async def get_active_conversations(session: AsyncSession = Depends(get_session)):
    """Get all active conversations"""
    try:
        # TODO: Implement active conversations retrieval
        return {
            "active_conversations": []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{conversation_id}")
async def close_conversation(
    conversation_id: int,
    session: AsyncSession = Depends(get_session)
):
    """Close a conversation"""
    try:
        success = await conversation_manager.close_conversation(
            session, conversation_id
        )
        if success:
            return {"status": "closed", "conversation_id": conversation_id}
        else:
            raise HTTPException(status_code=404, detail="Conversation not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/status")
async def get_agents_status():
    """Get status of all AI agents"""
    try:
        return {
            "agents": {
                channel: {
                    "status": "active",
                    "channel": channel,
                    "capabilities": agent.get_system_prompt()[:100] + "..." if hasattr(agent, 'get_system_prompt') else "Standard AI agent"
                }
                for channel, agent in agent_manager.agents.items()
            },
            "total_agents": len(agent_manager.agents)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 