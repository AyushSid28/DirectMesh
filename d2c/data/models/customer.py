#!/usr/bin/env python3
"""
Customer Models for D2C Platform
Includes customer profiles, segmentation, and analytics
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, Enum, Float, Boolean, Text
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from enum import Enum as PyEnum
import enum

Base = declarative_base()

class CustomerSegment(str, enum.Enum):
    """Customer segments based on behavior and value"""
    VIP = "vip"                    # High-value, frequent customers
    LOYAL = "loyal"                # Regular customers with good history
    ACTIVE = "active"              # Recently active customers
    INACTIVE = "inactive"          # Customers who haven't engaged recently
    NEW = "new"                    # First-time customers
    AT_RISK = "at_risk"           # Customers showing signs of churn
    CHURNED = "churned"           # Customers who have stopped engaging
    POTENTIAL = "potential"        # Prospects who haven't converted yet

class CustomerTier(str, enum.Enum):
    """Customer tiers based on spending and engagement"""
    PLATINUM = "platinum"          # Highest tier customers
    GOLD = "gold"                  # High-value customers
    SILVER = "silver"              # Regular customers
    BRONZE = "bronze"              # Basic customers
    PROSPECT = "prospect"          # Potential customers

class CustomerStatus(str, enum.Enum):
    """Customer account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"

class Customer(Base):
    """Customer profile with segmentation data"""
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    customer_id = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, nullable=True, index=True)
    phone = Column(String, nullable=True, index=True)
    name = Column(String, nullable=True)
    
    # Segmentation fields
    segment = Column(Enum(CustomerSegment), default=CustomerSegment.NEW)
    tier = Column(Enum(CustomerTier), default=CustomerTier.PROSPECT)
    status = Column(Enum(CustomerStatus), default=CustomerStatus.ACTIVE)
    
    # Behavioral data
    total_orders = Column(Integer, default=0)
    total_spent = Column(Float, default=0.0)
    avg_order_value = Column(Float, default=0.0)
    last_order_date = Column(DateTime(timezone=True), nullable=True)
    first_order_date = Column(DateTime(timezone=True), nullable=True)
    
    # Engagement metrics
    total_conversations = Column(Integer, default=0)
    total_messages = Column(Integer, default=0)
    last_activity_date = Column(DateTime(timezone=True), nullable=True)
    preferred_channel = Column(String, nullable=True)
    
    # Customer profile
    location = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    language = Column(String, default="en")
    tags = Column(JSON, default=[])  # Custom tags for segmentation
    
    # Analytics
    churn_score = Column(Float, default=0.0)  # 0-100, higher = more likely to churn
    lifetime_value = Column(Float, default=0.0)
    satisfaction_score = Column(Float, default=0.0)  # 0-10
    
    # Metadata
    profile_data = Column(JSON, default={})  # Additional customer data
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class CustomerInteraction(Base):
    """Track customer interactions for analytics"""
    __tablename__ = "customer_interactions"

    id = Column(Integer, primary_key=True)
    customer_id = Column(String, nullable=False, index=True)
    interaction_type = Column(String, nullable=False)  # "conversation", "order", "support", "feedback"
    channel = Column(String, nullable=False)
    content = Column(Text, nullable=True)
    sentiment_score = Column(Float, nullable=True)  # -1 to 1
    intent = Column(String, nullable=True)
    interaction_data = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CustomerSegmentRule(Base):
    """Rules for automatic customer segmentation"""
    __tablename__ = "customer_segment_rules"

    id = Column(Integer, primary_key=True)
    rule_name = Column(String, nullable=False, unique=True)
    segment = Column(Enum(CustomerSegment), nullable=False)
    conditions = Column(JSON, nullable=False)  # Rule conditions
    priority = Column(Integer, default=0)  # Higher priority rules are applied first
    is_active = Column(Boolean, default=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class CustomerAnalytics(Base):
    """Aggregated customer analytics"""
    __tablename__ = "customer_analytics"

    id = Column(Integer, primary_key=True)
    customer_id = Column(String, nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False)
    
    # Daily metrics
    conversations_count = Column(Integer, default=0)
    messages_count = Column(Integer, default=0)
    orders_count = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    
    # Engagement metrics
    avg_response_time = Column(Float, default=0.0)  # in seconds
    satisfaction_score = Column(Float, default=0.0)
    
    # Channel usage
    whatsapp_usage = Column(Integer, default=0)
    sms_usage = Column(Integer, default=0)
    email_usage = Column(Integer, default=0)
    web_chat_usage = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now()) 