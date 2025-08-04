from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from d2c.data.models.conversation import Conversation, Message, ConversationStatus
from d2c.data.models.customer import CustomerInteraction, Customer
from d2c.core.ai.agent_manager import AgentManager
from d2c.core.customer.segmentation_manager import SegmentationManager
import asyncio
from datetime import datetime

class ConversationManager:
    def __init__(self, agent_manager: AgentManager):
        self.agent_manager = agent_manager
        self.segmentation_manager = SegmentationManager()

    async def process_message(
        self,
        session: AsyncSession,
        customer_id: str,
        channel: str,
        message: str,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Process incoming message and generate response"""
        try:
            # Get or create conversation
            conversation = await self._get_or_create_conversation(
                session, customer_id, channel
            )

            # Store customer message
            customer_msg = Message(
                conversation_id=conversation.id,
                content=message,
                sender_type="customer",
                message_data=metadata or {}
            )
            session.add(customer_msg)
            await session.commit()

            # Process with appropriate agent
            context = {
                "conversation_id": conversation.id,
                "customer_id": customer_id,
                "channel": channel,
                "conversation_history": await self._get_recent_messages(session, conversation.id)
            }
            
            result = await self.agent_manager.process_message(channel, message, context)
            
            if result["status"] == "success":
                # Store AI response
                ai_msg = Message(
                    conversation_id=conversation.id,
                    content=result["response"],
                    sender_type="ai",
                    message_data={"agent_result": result}
                )
                session.add(ai_msg)
                await session.commit()
                
                return result
            elif result["status"] == "transferred":
                # Mark conversation as transferred
                conversation.status = ConversationStatus.TRANSFERRED
                await session.commit()
                return result
            else:
                # Handle error
                conversation.status = ConversationStatus.TRANSFERRED
                await session.commit()
                return result

        except Exception as e:
            print(f"Error processing message: {str(e)}")
            return {
                "status": "error",
                "message": "An error occurred while processing your message."
            }

    async def _get_or_create_conversation(
        self,
        session: AsyncSession,
        customer_id: str,
        channel: str
    ) -> Conversation:
        """Get existing active conversation or create new one"""
        # Look for active conversation
        stmt = select(Conversation).where(
            Conversation.customer_id == customer_id,
            Conversation.channel == channel,
            Conversation.status == ConversationStatus.ACTIVE
        )
        result = await session.execute(stmt)
        conversation = result.scalar_one_or_none()

        if not conversation:
            # Create new conversation
            conversation = Conversation(
                customer_id=customer_id,
                channel=channel,
                status=ConversationStatus.ACTIVE
            )
            session.add(conversation)
            await session.commit()

        return conversation

    async def _get_recent_messages(
        self,
        session: AsyncSession,
        conversation_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get recent messages for context"""
        stmt = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.desc()).limit(limit)
        
        result = await session.execute(stmt)
        messages = result.scalars().all()
        
        return [
            {
                "content": msg.content,
                "sender_type": msg.sender_type,
                "created_at": msg.created_at.isoformat()
            }
            for msg in reversed(messages)  # Reverse to get chronological order
        ]

    async def get_conversation_history(
        self,
        session: AsyncSession,
        customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get conversation history for a customer"""
        stmt = select(Conversation).where(
            Conversation.customer_id == customer_id
        ).order_by(Conversation.created_at.desc())
        
        result = await session.execute(stmt)
        conversations = result.scalars().all()
        
        history = []
        for conv in conversations:
            # Get messages for this conversation
            msg_stmt = select(Message).where(
                Message.conversation_id == conv.id
            ).order_by(Message.created_at)
            
            msg_result = await session.execute(msg_stmt)
            messages = msg_result.scalars().all()
            
            history.append({
                "conversation_id": conv.id,
                "channel": conv.channel,
                "status": conv.status,
                "created_at": conv.created_at,
                "messages": [
                    {
                        "content": msg.content,
                        "sender_type": msg.sender_type,
                        "created_at": msg.created_at
                    }
                    for msg in messages
                ]
            })
        
        return history

    async def close_conversation(
        self,
        session: AsyncSession,
        conversation_id: int
    ) -> bool:
        """Close a conversation"""
        try:
            stmt = select(Conversation).where(Conversation.id == conversation_id)
            result = await session.execute(stmt)
            conversation = result.scalar_one_or_none()
            
            if conversation:
                conversation.status = ConversationStatus.CLOSED
                await session.commit()
                return True
            return False
        except Exception as e:
            print(f"Error closing conversation: {str(e)}")
            return False 