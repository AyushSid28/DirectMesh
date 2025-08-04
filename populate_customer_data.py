#!/usr/bin/env python3
"""
Populate Customer Data in D2C Database
Creates sample customer data in the d2c.db database used by the API
"""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from d2c.data.models.customer import Customer, CustomerInteraction, CustomerAnalytics, Base

# Use the same database as the API
DATABASE_URL = "sqlite+aiosqlite:///./d2c.db"
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def create_customer_tables():
    """Create customer tables in the main database"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Customer tables created in d2c.db")

async def populate_sample_customers():
    """Create sample customer data"""
    async with async_session() as session:
        # Create VIP customer
        vip_customer = Customer(
            customer_id="vip_001",
            email="john.vip@example.com",
            phone="+1234567890",
            name="John VIP",
            location="New York",
            timezone="America/New_York",
            language="en",
            total_orders=15,
            total_spent=2500.0,
            avg_order_value=166.67,
            last_order_date=datetime.now() - timedelta(days=5),
            first_order_date=datetime.now() - timedelta(days=180),
            total_conversations=25,
            total_messages=150,
            last_activity_date=datetime.now() - timedelta(days=2),
            preferred_channel="whatsapp",
            churn_score=0.1,
            lifetime_value=2500.0,
            satisfaction_score=9.2,
            segment="NEW",
            tier="PROSPECT",
            tags=["high_value", "frequent_buyer"],
            profile_data={
                "age": 35,
                "occupation": "Software Engineer",
                "interests": ["technology", "fitness", "travel"],
                "preferred_categories": ["electronics", "books", "fitness"]
            }
        )
        
        # Create Loyal customer
        loyal_customer = Customer(
            customer_id="loyal_002",
            email="sarah.loyal@example.com",
            phone="+1234567891",
            name="Sarah Loyal",
            location="Los Angeles",
            timezone="America/Los_Angeles",
            language="en",
            total_orders=8,
            total_spent=1200.0,
            avg_order_value=150.0,
            last_order_date=datetime.now() - timedelta(days=15),
            first_order_date=datetime.now() - timedelta(days=120),
            total_conversations=15,
            total_messages=80,
            last_activity_date=datetime.now() - timedelta(days=5),
            preferred_channel="email",
            churn_score=0.2,
            lifetime_value=1200.0,
            satisfaction_score=8.5,
            segment="NEW",
            tier="PROSPECT",
            tags=["mid_value", "regular_buyer"],
            profile_data={
                "age": 28,
                "occupation": "Marketing Manager",
                "interests": ["fashion", "travel", "cooking"],
                "preferred_categories": ["clothing", "home", "beauty"]
            }
        )
        
        # Create At-Risk customer
        at_risk_customer = Customer(
            customer_id="at_risk_003",
            email="mike.atrisk@example.com",
            phone="+1234567892",
            name="Mike AtRisk",
            location="Chicago",
            timezone="America/Chicago",
            language="en",
            total_orders=5,
            total_spent=800.0,
            avg_order_value=160.0,
            last_order_date=datetime.now() - timedelta(days=200),
            first_order_date=datetime.now() - timedelta(days=300),
            total_conversations=8,
            total_messages=40,
            last_activity_date=datetime.now() - timedelta(days=180),
            preferred_channel="sms",
            churn_score=0.8,
            lifetime_value=800.0,
            satisfaction_score=6.8,
            segment="NEW",
            tier="PROSPECT",
            tags=["mid_value", "regular_buyer"],
            profile_data={
                "age": 42,
                "occupation": "Accountant",
                "interests": ["sports", "reading", "music"],
                "preferred_categories": ["sports", "books", "electronics"]
            }
        )
        
        session.add_all([vip_customer, loyal_customer, at_risk_customer])
        
        # Create customer interactions
        interactions = [
            # VIP customer interactions
            CustomerInteraction(
                customer_id="vip_001",
                interaction_type="order",
                channel="web",
                content="Order #12345 - iPhone 15 Pro",
                sentiment_score=0.9,
                intent="purchase",
                interaction_data={"order_value": 999.99, "products": ["iPhone 15 Pro"]}
            ),
            CustomerInteraction(
                customer_id="vip_001",
                interaction_type="conversation",
                channel="whatsapp",
                content="I need help with my order tracking",
                sentiment_score=0.7,
                intent="support_request",
                interaction_data={"conversation_duration": 300, "resolved": True}
            ),
            CustomerInteraction(
                customer_id="vip_001",
                interaction_type="feedback",
                channel="email",
                content="Great service! Very satisfied with the delivery",
                sentiment_score=0.9,
                intent="positive_feedback",
                interaction_data={"rating": 5, "category": "delivery"}
            ),
            
            # Loyal customer interactions
            CustomerInteraction(
                customer_id="loyal_002",
                interaction_type="order",
                channel="web",
                content="Order #12346 - Fashion items",
                sentiment_score=0.8,
                intent="purchase",
                interaction_data={"order_value": 150.0, "products": ["Dress", "Shoes"]}
            ),
            CustomerInteraction(
                customer_id="loyal_002",
                interaction_type="conversation",
                channel="email",
                content="When will my order arrive?",
                sentiment_score=0.6,
                intent="support_request",
                interaction_data={"conversation_duration": 180, "resolved": True}
            ),
            
            # At-risk customer interactions
            CustomerInteraction(
                customer_id="at_risk_003",
                interaction_type="order",
                channel="web",
                content="Order #12347 - Sports equipment",
                sentiment_score=0.5,
                intent="purchase",
                interaction_data={"order_value": 200.0, "products": ["Basketball", "Shoes"]}
            ),
            CustomerInteraction(
                customer_id="at_risk_003",
                interaction_type="feedback",
                channel="sms",
                content="Service was okay",
                sentiment_score=0.5,
                intent="neutral_feedback",
                interaction_data={"rating": 3, "category": "service"}
            )
        ]
        
        for interaction in interactions:
            session.add(interaction)
        
        # Create customer analytics
        analytics = [
            CustomerAnalytics(
                customer_id="vip_001",
                date=datetime.now().date(),
                conversations_count=3,
                messages_count=15,
                orders_count=1,
                revenue=999.99,
                avg_response_time=120.0,
                satisfaction_score=9.2,
                whatsapp_usage=10,
                sms_usage=2,
                email_usage=3,
                web_chat_usage=0
            ),
            CustomerAnalytics(
                customer_id="loyal_002",
                date=datetime.now().date(),
                conversations_count=2,
                messages_count=8,
                orders_count=1,
                revenue=150.0,
                avg_response_time=180.0,
                satisfaction_score=8.5,
                whatsapp_usage=0,
                sms_usage=1,
                email_usage=7,
                web_chat_usage=0
            ),
            CustomerAnalytics(
                customer_id="at_risk_003",
                date=datetime.now().date(),
                conversations_count=1,
                messages_count=3,
                orders_count=0,
                revenue=0.0,
                avg_response_time=300.0,
                satisfaction_score=6.8,
                whatsapp_usage=0,
                sms_usage=3,
                email_usage=0,
                web_chat_usage=0
            )
        ]
        
        for analytic in analytics:
            session.add(analytic)
        
        await session.commit()
        print("✅ Sample customer data created successfully!")
        print("   • vip_001 - VIP customer with high engagement")
        print("   • loyal_002 - Loyal customer with good history")
        print("   • at_risk_003 - At-risk customer with declining engagement")

async def main():
    """Main function to populate customer data"""
    print("🚀 Populating Customer Data in D2C Database")
    print("=" * 50)
    
    try:
        # Create tables
        await create_customer_tables()
        
        # Populate data
        await populate_sample_customers()
        
        print("\n✅ Customer data population completed!")
        print("\n🎯 You can now test the API endpoints:")
        print("   • GET /api/v1/customers/vip_001/rfm")
        print("   • POST /api/v1/customers/vip_001/segment")
        print("   • GET /api/v1/customers/vip_001/profile")
        print("   • GET /api/v1/customers/segments/analytics")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main()) 