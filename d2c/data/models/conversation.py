from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON, ForeignKey
from sqlalchemy.sql import func
from .base import Base
import enum

class ChannelType(str, enum.Enum):
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    META_ADS = "meta_ads"
    SMS = "sms"
    WEB_CHAT = "web_chat"

class ConversationStatus(str, enum.Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    TRANSFERRED = "transferred"
    CLOSED = "closed"

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True)
    customer_id = Column(String, nullable=False, index=True)
    channel = Column(Enum(ChannelType), nullable=False)
    status = Column(Enum(ConversationStatus), default=ConversationStatus.ACTIVE)
    conversation_data = Column(JSON, default={})  # Renamed from metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    content = Column(String, nullable=False)
    sender_type = Column(String, nullable=False)  # "customer", "ai", "human"
    message_data = Column(JSON, default={})  # Renamed from metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now()) 