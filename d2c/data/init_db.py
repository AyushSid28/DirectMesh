import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from d2c.data.models.base import engine, async_session
from d2c.data.models.conversation import Base, Conversation, Message

async def init_db():
    """Initialize the database with tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully!")

async def create_sample_data():
    """Create sample data for testing"""
    async with async_session() as session:
        # Create sample conversation
        conversation = Conversation(
            customer_id="sample_customer_123",
            channel="whatsapp",
            status="active"
        )
        session.add(conversation)
        await session.commit()
        
        # Create sample message
        message = Message(
            conversation_id=conversation.id,
            content="Hello, I need help with my order",
            sender_type="customer"
        )
        session.add(message)
        await session.commit()
        print("Sample data created successfully!")

if __name__ == "__main__":
    asyncio.run(init_db())
    asyncio.run(create_sample_data()) 