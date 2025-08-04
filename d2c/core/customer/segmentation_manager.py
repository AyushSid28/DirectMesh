#!/usr/bin/env python3
"""
Customer Segmentation Manager for D2C Platform
Implements RFM analysis, behavioral segmentation, and marketing automation
"""

from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from datetime import datetime, timedelta
import json
import logging
from dataclasses import dataclass

from d2c.data.models.customer import (
    Customer, CustomerInteraction, CustomerSegmentRule, CustomerAnalytics
)
from d2c.data.models.customer import CustomerSegment, CustomerTier, CustomerStatus

logger = logging.getLogger(__name__)

@dataclass
class RFMScore:
    """RFM (Recency, Frequency, Monetary) scoring"""
    recency_days: int
    frequency_count: int
    monetary_value: float
    r_score: int  # 1-5, 5 being most recent
    f_score: int  # 1-5, 5 being most frequent
    m_score: int  # 1-5, 5 being highest value
    rfm_score: str  # Combined score like "555", "432", etc.

@dataclass
class SegmentDefinition:
    """Customer segment with targeting criteria"""
    name: str
    description: str
    criteria: Dict[str, Any]
    size: int
    avg_lifetime_value: float
    churn_risk: float
    engagement_score: float

class SegmentationManager:
    """Manages customer segmentation and targeting"""
    
    def __init__(self):
        self.segment_rules = self._load_default_rules()
        logger.info("🎯 Customer Segmentation Manager initialized")
    
    def _load_default_rules(self) -> Dict[str, Dict[str, Any]]:
        """Load default segmentation rules"""
        return {
            "vip_customers": {
                "name": "VIP Customers",
                "description": "High-value, frequent customers",
                "criteria": {
                    "rfm_score": ["555", "554", "545", "455"],
                    "min_lifetime_value": 1000,
                    "min_orders": 5,
                    "engagement_score": 0.8
                }
            },
            "loyal_customers": {
                "name": "Loyal Customers", 
                "description": "Regular customers with good history",
                "criteria": {
                    "rfm_score": ["444", "443", "434", "344"],
                    "min_lifetime_value": 500,
                    "min_orders": 3,
                    "days_since_last_order": 90
                }
            },
            "at_risk": {
                "name": "At Risk Customers",
                "description": "Customers showing signs of churn",
                "criteria": {
                    "days_since_last_order": 180,
                    "engagement_decline": True,
                    "churn_score": 0.7
                }
            },
            "new_customers": {
                "name": "New Customers",
                "description": "First-time customers",
                "criteria": {
                    "days_since_first_order": 30,
                    "order_count": 1
                }
            },
            "lapsed_customers": {
                "name": "Lapsed Customers", 
                "description": "Inactive customers",
                "criteria": {
                    "days_since_last_order": 365,
                    "engagement_score": 0.2
                }
            }
        }
    
    async def calculate_rfm_scores(
        self, 
        session: AsyncSession, 
        customer_id: str,
        analysis_date: datetime = None
    ) -> RFMScore:
        """Calculate RFM scores for a customer"""
        if not analysis_date:
            analysis_date = datetime.now()
        
        # Get customer data
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one_or_none()
        
        if not customer:
            return RFMScore(0, 0, 0.0, 1, 1, 1, "111")
        
        # Calculate Recency (days since last order)
        recency_days = 0
        if customer.last_order_date:
            recency_days = (analysis_date - customer.last_order_date).days
        
        # Calculate Frequency (orders in last 180 days)
        frequency_count = customer.total_orders
        
        # Calculate Monetary (total spent)
        monetary_value = customer.total_spent
        
        # Score calculation (1-5 scale)
        r_score = self._score_recency(recency_days)
        f_score = self._score_frequency(frequency_count)
        m_score = self._score_monetary(monetary_value)
        
        rfm_score = f"{r_score}{f_score}{m_score}"
        
        return RFMScore(
            recency_days=recency_days,
            frequency_count=frequency_count,
            monetary_value=monetary_value,
            r_score=r_score,
            f_score=f_score,
            m_score=m_score,
            rfm_score=rfm_score
        )
    
    def _score_recency(self, days: int) -> int:
        """Score recency (1-5, 5 being most recent)"""
        if days <= 30: return 5
        elif days <= 60: return 4
        elif days <= 90: return 3
        elif days <= 180: return 2
        else: return 1
    
    def _score_frequency(self, orders: int) -> int:
        """Score frequency (1-5, 5 being most frequent)"""
        if orders >= 10: return 5
        elif orders >= 7: return 4
        elif orders >= 4: return 3
        elif orders >= 2: return 2
        else: return 1
    
    def _score_monetary(self, value: float) -> int:
        """Score monetary value (1-5, 5 being highest)"""
        if value >= 1000: return 5
        elif value >= 500: return 4
        elif value >= 200: return 3
        elif value >= 100: return 2
        else: return 1
    
    async def segment_customer(
        self, 
        session: AsyncSession, 
        customer_id: str
    ) -> Dict[str, Any]:
        """Segment a customer based on RFM and behavioral data"""
        # Get customer data
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one_or_none()
        
        if not customer:
            return {"segment": "unknown", "tier": "prospect", "tags": []}
        
        # Calculate RFM scores
        rfm = await self.calculate_rfm_scores(session, customer_id)
        
        # Determine segment based on rules
        segment = self._determine_segment(customer, rfm)
        tier = self._determine_tier(customer, rfm)
        tags = self._generate_tags(customer, rfm)
        
        # Update customer record
        customer.segment = segment
        customer.tier = tier
        customer.tags = tags
        customer.updated_at = datetime.now()
        
        await session.commit()
        
        return {
            "customer_id": customer_id,
            "segment": segment.value,
            "tier": tier.value,
            "tags": tags,
            "rfm_score": rfm.rfm_score,
            "lifetime_value": customer.lifetime_value,
            "churn_score": customer.churn_score
        }
    
    def _determine_segment(self, customer: Customer, rfm: RFMScore) -> CustomerSegment:
        """Determine customer segment based on RFM and behavior"""
        # VIP customers
        if (rfm.rfm_score in ["555", "554", "545", "455"] and 
            customer.lifetime_value >= 1000 and 
            customer.total_orders >= 5):
            return CustomerSegment.VIP
        
        # Loyal customers
        if (rfm.rfm_score in ["444", "443", "434", "344"] and 
            customer.lifetime_value >= 500 and 
            customer.total_orders >= 3):
            return CustomerSegment.LOYAL
        
        # At risk customers
        if (rfm.recency_days > 180 or 
            customer.churn_score > 0.7):
            return CustomerSegment.AT_RISK
        
        # New customers
        if customer.total_orders <= 1 and rfm.recency_days <= 30:
            return CustomerSegment.NEW
        
        # Inactive customers
        if rfm.recency_days > 365:
            return CustomerSegment.INACTIVE
        
        # Default to active
        return CustomerSegment.ACTIVE
    
    def _determine_tier(self, customer: Customer, rfm: RFMScore) -> CustomerTier:
        """Determine customer tier based on value and engagement"""
        if customer.lifetime_value >= 2000 and rfm.rfm_score in ["555", "554", "545"]:
            return CustomerTier.PLATINUM
        elif customer.lifetime_value >= 1000 and rfm.rfm_score in ["444", "443", "434"]:
            return CustomerTier.GOLD
        elif customer.lifetime_value >= 500 and rfm.rfm_score in ["333", "332", "323"]:
            return CustomerTier.SILVER
        elif customer.lifetime_value >= 100:
            return CustomerTier.BRONZE
        else:
            return CustomerTier.PROSPECT
    
    def _generate_tags(self, customer: Customer, rfm: RFMScore) -> List[str]:
        """Generate behavioral tags for customer"""
        tags = []
        
        # Value-based tags
        if customer.lifetime_value >= 1000:
            tags.append("high_value")
        elif customer.lifetime_value >= 500:
            tags.append("mid_value")
        else:
            tags.append("low_value")
        
        # Frequency tags
        if customer.total_orders >= 10:
            tags.append("frequent_buyer")
        elif customer.total_orders >= 5:
            tags.append("regular_buyer")
        elif customer.total_orders >= 2:
            tags.append("occasional_buyer")
        else:
            tags.append("first_time")
        
        # Recency tags
        if rfm.recency_days <= 30:
            tags.append("recent_buyer")
        elif rfm.recency_days <= 90:
            tags.append("active_buyer")
        elif rfm.recency_days <= 180:
            tags.append("lapsed_buyer")
        else:
            tags.append("inactive")
        
        # Channel preference
        if customer.preferred_channel:
            tags.append(f"prefers_{customer.preferred_channel}")
        
        # Engagement tags
        if customer.satisfaction_score >= 8:
            tags.append("satisfied")
        elif customer.satisfaction_score >= 6:
            tags.append("neutral")
        else:
            tags.append("dissatisfied")
        
        return tags
    
    async def get_segment_customers(
        self, 
        session: AsyncSession, 
        segment_name: str,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get customers in a specific segment"""
        stmt = select(Customer).where(
            Customer.segment == segment_name
        ).limit(limit)
        
        result = await session.execute(stmt)
        customers = result.scalars().all()
        
        return [
            {
                "customer_id": c.customer_id,
                "name": c.name,
                "email": c.email,
                "phone": c.phone,
                "segment": c.segment.value,
                "tier": c.tier.value,
                "lifetime_value": c.lifetime_value,
                "total_orders": c.total_orders,
                "last_activity_date": c.last_activity_date,
                "tags": c.tags
            }
            for c in customers
        ]
    
    async def create_targeting_campaign(
        self,
        session: AsyncSession,
        campaign_name: str,
        segment_criteria: Dict[str, Any],
        message_template: str,
        channel: str
    ) -> Dict[str, Any]:
        """Create a targeted marketing campaign"""
        # Find customers matching criteria
        customers = await self._find_customers_by_criteria(session, segment_criteria)
        
        campaign = {
            "name": campaign_name,
            "criteria": segment_criteria,
            "target_customers": len(customers),
            "message_template": message_template,
            "channel": channel,
            "created_at": datetime.now(),
            "status": "draft"
        }
        
        logger.info(f"🎯 Created campaign '{campaign_name}' targeting {len(customers)} customers")
        
        return campaign
    
    async def _find_customers_by_criteria(
        self, 
        session: AsyncSession, 
        criteria: Dict[str, Any]
    ) -> List[Customer]:
        """Find customers matching specific criteria"""
        query = select(Customer)
        conditions = []
        
        if "segment" in criteria:
            conditions.append(Customer.segment == criteria["segment"])
        
        if "tier" in criteria:
            conditions.append(Customer.tier == criteria["tier"])
        
        if "min_lifetime_value" in criteria:
            conditions.append(Customer.lifetime_value >= criteria["min_lifetime_value"])
        
        if "max_churn_score" in criteria:
            conditions.append(Customer.churn_score <= criteria["max_churn_score"])
        
        if "tags" in criteria:
            # Find customers with any of the specified tags
            tag_conditions = []
            for tag in criteria["tags"]:
                tag_conditions.append(Customer.tags.contains([tag]))
            if tag_conditions:
                conditions.append(or_(*tag_conditions))
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await session.execute(query)
        return result.scalars().all()
    
    async def get_segment_analytics(
        self, 
        session: AsyncSession
    ) -> Dict[str, Any]:
        """Get analytics for all customer segments"""
        # Get segment counts
        stmt = select(
            Customer.segment,
            func.count(Customer.id).label('count'),
            func.avg(Customer.lifetime_value).label('avg_lifetime_value'),
            func.avg(Customer.churn_score).label('avg_churn_score')
        ).group_by(Customer.segment)
        
        result = await session.execute(stmt)
        segment_stats = result.all()
        
        analytics = {
            "total_customers": sum(stat.count for stat in segment_stats),
            "segments": {}
        }
        
        for stat in segment_stats:
            analytics["segments"][stat.segment.value] = {
                "count": stat.count,
                "percentage": round((stat.count / analytics["total_customers"]) * 100, 2),
                "avg_lifetime_value": round(stat.avg_lifetime_value or 0, 2),
                "avg_churn_score": round(stat.avg_churn_score or 0, 2)
            }
        
        return analytics
    
    async def update_customer_interaction(
        self,
        session: AsyncSession,
        customer_id: str,
        interaction_type: str,
        channel: str,
        content: str = None,
        sentiment_score: float = None,
        intent: str = None
    ):
        """Record customer interaction for analytics"""
        interaction = CustomerInteraction(
            customer_id=customer_id,
            interaction_type=interaction_type,
            channel=channel,
            content=content,
            sentiment_score=sentiment_score,
            intent=intent
        )
        
        session.add(interaction)
        await session.commit()
        
        # Update customer's last activity
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one_or_none()
        
        if customer:
            customer.last_activity_date = datetime.now()
            customer.total_conversations = customer.total_conversations + 1
            await session.commit()
    
    async def get_customer_recommendations(
        self,
        session: AsyncSession,
        customer_id: str
    ) -> Dict[str, Any]:
        """Get personalized recommendations for a customer"""
        # Get customer data
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one_or_none()
        
        if not customer:
            return {"recommendations": [], "segment": "unknown"}
        
        # Calculate RFM scores
        rfm = await self.calculate_rfm_scores(session, customer_id)
        
        recommendations = []
        
        # VIP customer recommendations
        if customer.segment == CustomerSegment.VIP:
            recommendations.extend([
                "Exclusive VIP product launches",
                "Priority customer support",
                "Early access to sales",
                "Personalized product recommendations"
            ])
        
        # At-risk customer recommendations
        elif customer.segment == CustomerSegment.AT_RISK:
            recommendations.extend([
                "Re-engagement campaigns",
                "Special discount offers",
                "Customer feedback surveys",
                "Loyalty program enrollment"
            ])
        
        # New customer recommendations
        elif customer.segment == CustomerSegment.NEW:
            recommendations.extend([
                "Welcome series emails",
                "Product tutorials",
                "First purchase incentives",
                "Social media engagement"
            ])
        
        # General recommendations based on RFM
        if rfm.recency_days > 90:
            recommendations.append("Re-engagement campaign")
        
        if rfm.monetary_value < 100:
            recommendations.append("Upselling opportunities")
        
        if customer.total_orders == 1:
            recommendations.append("Second purchase incentive")
        
        return {
            "customer_id": customer_id,
            "segment": customer.segment.value,
            "rfm_score": rfm.rfm_score,
            "recommendations": recommendations,
            "lifetime_value": customer.lifetime_value,
            "churn_risk": customer.churn_score
        } 