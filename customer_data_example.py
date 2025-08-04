#!/usr/bin/env python3
"""
Customer Data Storage and Retrieval Example
Demonstrates how customer data is stored and how complete information is retrieved using just a customer ID
"""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from d2c.data.models.customer import Customer, CustomerInteraction, CustomerAnalytics
from d2c.core.customer.segmentation_manager import SegmentationManager

# Database setup
DATABASE_URL = "sqlite+aiosqlite:///./customer_example.db"
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def create_sample_customer_data():
    """Create comprehensive sample customer data"""
    async with async_session() as session:
        # Create a VIP customer with complete data
        customer = Customer(
            customer_id="vip_001",
            email="john.vip@example.com",
            phone="+1234567890",
            name="John VIP",
            
            # Basic info
            location="New York",
            timezone="America/New_York",
            language="en",
            
            # Behavioral data
            total_orders=15,
            total_spent=2500.0,
            avg_order_value=166.67,
            last_order_date=datetime.now() - timedelta(days=5),
            first_order_date=datetime.now() - timedelta(days=180),
            
            # Engagement metrics
            total_conversations=25,
            total_messages=150,
            last_activity_date=datetime.now() - timedelta(days=2),
            preferred_channel="whatsapp",
            
            # Analytics
            churn_score=0.1,
            lifetime_value=2500.0,
            satisfaction_score=9.2,
            
            # Segmentation (will be updated by segmentation manager)
            segment="NEW",
            tier="PROSPECT",
            tags=["high_value", "frequent_buyer"],
            
            # Additional profile data
            profile_data={
                "age": 35,
                "occupation": "Software Engineer",
                "interests": ["technology", "fitness", "travel"],
                "preferred_categories": ["electronics", "books", "fitness"],
                "communication_preferences": {
                    "email_frequency": "weekly",
                    "sms_opt_in": True,
                    "whatsapp_opt_in": True
                }
            }
        )
        
        session.add(customer)
        
        # Create customer interactions
        interactions = [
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
            )
        ]
        
        for interaction in interactions:
            session.add(interaction)
        
        # Create customer analytics
        analytics = CustomerAnalytics(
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
        )
        
        session.add(analytics)
        await session.commit()
        
        print("✅ Sample customer data created successfully!")

async def demonstrate_customer_retrieval():
    """Demonstrate how complete customer data is retrieved using just customer_id"""
    async with async_session() as session:
        customer_id = "vip_001"
        
        print(f"\n🔍 Retrieving complete data for customer: {customer_id}")
        print("=" * 60)
        
        # 1. Get basic customer profile
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one()
        
        print("📋 BASIC CUSTOMER PROFILE:")
        print(f"   ID: {customer.customer_id}")
        print(f"   Name: {customer.name}")
        print(f"   Email: {customer.email}")
        print(f"   Phone: {customer.phone}")
        print(f"   Location: {customer.location}")
        print(f"   Timezone: {customer.timezone}")
        print(f"   Language: {customer.language}")
        
        print("\n💰 BEHAVIORAL DATA:")
        print(f"   Total Orders: {customer.total_orders}")
        print(f"   Total Spent: ${customer.total_spent}")
        print(f"   Average Order Value: ${customer.avg_order_value}")
        print(f"   Lifetime Value: ${customer.lifetime_value}")
        print(f"   First Order: {customer.first_order_date}")
        print(f"   Last Order: {customer.last_order_date}")
        
        print("\n📊 ENGAGEMENT METRICS:")
        print(f"   Total Conversations: {customer.total_conversations}")
        print(f"   Total Messages: {customer.total_messages}")
        print(f"   Last Activity: {customer.last_activity_date}")
        print(f"   Preferred Channel: {customer.preferred_channel}")
        print(f"   Satisfaction Score: {customer.satisfaction_score}/10")
        print(f"   Churn Score: {customer.churn_score}")
        
        print("\n🏷️ SEGMENTATION DATA:")
        print(f"   Segment: {customer.segment}")
        print(f"   Tier: {customer.tier}")
        print(f"   Status: {customer.status}")
        print(f"   Tags: {customer.tags}")
        
        print("\n📝 PROFILE DATA:")
        print(f"   Age: {customer.profile_data.get('age')}")
        print(f"   Occupation: {customer.profile_data.get('occupation')}")
        print(f"   Interests: {customer.profile_data.get('interests')}")
        print(f"   Preferred Categories: {customer.profile_data.get('preferred_categories')}")
        
        # 2. Get customer interactions
        stmt = select(CustomerInteraction).where(CustomerInteraction.customer_id == customer_id)
        result = await session.execute(stmt)
        interactions = result.scalars().all()
        
        print(f"\n💬 CUSTOMER INTERACTIONS ({len(interactions)} total):")
        for interaction in interactions:
            print(f"   📅 {interaction.created_at.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Type: {interaction.interaction_type}")
            print(f"   Channel: {interaction.channel}")
            print(f"   Content: {interaction.content}")
            print(f"   Sentiment: {interaction.sentiment_score}")
            print(f"   Intent: {interaction.intent}")
            print(f"   Data: {interaction.interaction_data}")
            print()
        
        # 3. Get customer analytics
        stmt = select(CustomerAnalytics).where(CustomerAnalytics.customer_id == customer_id)
        result = await session.execute(stmt)
        analytics = result.scalars().all()
        
        print(f"📈 CUSTOMER ANALYTICS ({len(analytics)} records):")
        for analytic in analytics:
            print(f"   Date: {analytic.date}")
            print(f"   Conversations: {analytic.conversations_count}")
            print(f"   Messages: {analytic.messages_count}")
            print(f"   Orders: {analytic.orders_count}")
            print(f"   Revenue: ${analytic.revenue}")
            print(f"   Avg Response Time: {analytic.avg_response_time}s")
            print(f"   Satisfaction: {analytic.satisfaction_score}")
            print(f"   Channel Usage - WhatsApp: {analytic.whatsapp_usage}, SMS: {analytic.sms_usage}, Email: {analytic.email_usage}")
            print()

async def demonstrate_segmentation_analysis():
    """Demonstrate how segmentation analysis works with customer data"""
    async with async_session() as session:
        customer_id = "vip_001"
        
        print(f"\n🎯 SEGMENTATION ANALYSIS FOR: {customer_id}")
        print("=" * 60)
        
        # Initialize segmentation manager
        segmentation_manager = SegmentationManager()
        
        # Calculate RFM scores
        rfm = await segmentation_manager.calculate_rfm_scores(session, customer_id)
        print("📊 RFM ANALYSIS:")
        print(f"   Recency: {rfm.recency_days} days (Score: {rfm.r_score})")
        print(f"   Frequency: {rfm.frequency_count} orders (Score: {rfm.f_score})")
        print(f"   Monetary: ${rfm.monetary_value} (Score: {rfm.m_score})")
        print(f"   Combined RFM Score: {rfm.rfm_score}")
        
        # Segment the customer
        segmentation_result = await segmentation_manager.segment_customer(session, customer_id)
        print(f"\n🏷️ SEGMENTATION RESULT:")
        print(f"   Segment: {segmentation_result['segment']}")
        print(f"   Tier: {segmentation_result['tier']}")
        print(f"   Tags: {segmentation_result['tags']}")
        print(f"   Lifetime Value: ${segmentation_result['lifetime_value']}")
        print(f"   Churn Score: {segmentation_result['churn_score']}")
        
        # Get recommendations
        recommendations = await segmentation_manager.get_customer_recommendations(session, customer_id)
        print(f"\n💡 PERSONALIZED RECOMMENDATIONS:")
        for rec in recommendations['recommendations']:
            print(f"   • {rec}")

async def demonstrate_data_relationships():
    """Demonstrate the relationships between different data tables"""
    print(f"\n🔗 DATA RELATIONSHIPS")
    print("=" * 60)
    
    print("""
    📊 DATABASE STRUCTURE:
    
    1. CUSTOMERS TABLE (Main Profile)
       ├── customer_id (Primary Key)
       ├── Basic Info (name, email, phone, location)
       ├── Behavioral Data (orders, spending, dates)
       ├── Engagement Metrics (conversations, messages)
       ├── Segmentation (segment, tier, tags)
       ├── Analytics (churn_score, lifetime_value)
       └── Profile Data (JSON - additional info)
    
    2. CUSTOMER_INTERACTIONS TABLE (Activity History)
       ├── customer_id (Foreign Key)
       ├── interaction_type (order, conversation, feedback)
       ├── channel (whatsapp, email, sms, web)
       ├── content (actual message/content)
       ├── sentiment_score (-1 to 1)
       ├── intent (purchase, support, feedback)
       └── interaction_data (JSON - additional context)
    
    3. CUSTOMER_ANALYTICS TABLE (Aggregated Metrics)
       ├── customer_id (Foreign Key)
       ├── date (daily metrics)
       ├── conversations_count, messages_count
       ├── orders_count, revenue
       ├── avg_response_time, satisfaction_score
       └── channel_usage (whatsapp, sms, email, web_chat)
    
    🔄 HOW IT WORKS WITH JUST CUSTOMER_ID:
    
    1. Customer ID is the primary key in customers table
    2. Same customer_id is used as foreign key in other tables
    3. All queries join on customer_id to get complete picture
    4. Segmentation manager calculates RFM from stored data
    5. Recommendations based on segment + behavioral data
    6. Analytics aggregated from interaction history
    """)

async def main():
    """Main demonstration function"""
    print("🚀 Customer Data Storage and Retrieval Demonstration")
    print("=" * 70)
    
    # Create database tables
    async with engine.begin() as conn:
        from d2c.data.models.customer import Base
        await conn.run_sync(Base.metadata.create_all)
    
    # Create sample data
    await create_sample_customer_data()
    
    # Demonstrate data retrieval
    await demonstrate_customer_retrieval()
    
    # Demonstrate segmentation analysis
    await demonstrate_segmentation_analysis()
    
    # Show data relationships
    await demonstrate_data_relationships()
    
    print("\n✅ Demonstration completed!")
    print("\n💡 Key Points:")
    print("   • Customer ID is the central identifier")
    print("   • All data is linked through customer_id")
    print("   • Complete profile available with single query")
    print("   • Behavioral data drives segmentation")
    print("   • Interaction history enables personalization")
    print("   • Analytics provide actionable insights")

if __name__ == "__main__":
    asyncio.run(main()) 