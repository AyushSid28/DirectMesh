#!/usr/bin/env python3
"""
Customer API Router for D2C Platform
Handles customer segmentation, RFM analysis, and marketing campaigns
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from d2c.data.models.base import get_session
from d2c.core.customer.segmentation_manager import SegmentationManager
from d2c.data.models.customer import Customer, CustomerSegment, CustomerTier

logger = logging.getLogger(__name__)

router = APIRouter()
segmentation_manager = SegmentationManager()

@router.post("/{customer_id}/segment")
async def segment_customer(
    customer_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Segment a customer based on RFM and behavioral data"""
    try:
        result = await segmentation_manager.segment_customer(session, customer_id)
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        logger.error(f"Error segmenting customer {customer_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{customer_id}/rfm")
async def get_customer_rfm(
    customer_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get RFM scores for a customer"""
    try:
        rfm = await segmentation_manager.calculate_rfm_scores(session, customer_id)
        return {
            "status": "success",
            "data": {
                "customer_id": customer_id,
                "recency_days": rfm.recency_days,
                "frequency_count": rfm.frequency_count,
                "monetary_value": rfm.monetary_value,
                "r_score": rfm.r_score,
                "f_score": rfm.f_score,
                "m_score": rfm.m_score,
                "rfm_score": rfm.rfm_score
            }
        }
    except Exception as e:
        logger.error(f"Error calculating RFM for customer {customer_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{customer_id}/recommendations")
async def get_customer_recommendations(
    customer_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get personalized recommendations for a customer"""
    try:
        recommendations = await segmentation_manager.get_customer_recommendations(
            session, customer_id
        )
        return {
            "status": "success",
            "data": recommendations
        }
    except Exception as e:
        logger.error(f"Error getting recommendations for customer {customer_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/segments/{segment_name}/customers")
async def get_segment_customers(
    segment_name: str,
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session)
):
    """Get customers in a specific segment"""
    try:
        customers = await segmentation_manager.get_segment_customers(
            session, segment_name, limit
        )
        return {
            "status": "success",
            "data": {
                "segment": segment_name,
                "count": len(customers),
                "customers": customers
            }
        }
    except Exception as e:
        logger.error(f"Error getting customers for segment {segment_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/segments/analytics")
async def get_segment_analytics(
    session: AsyncSession = Depends(get_session)
):
    """Get analytics for all customer segments"""
    try:
        analytics = await segmentation_manager.get_segment_analytics(session)
        return {
            "status": "success",
            "data": analytics
        }
    except Exception as e:
        logger.error(f"Error getting segment analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/campaigns/create")
async def create_targeting_campaign(
    campaign_data: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Create a targeted marketing campaign"""
    try:
        required_fields = ["name", "segment_criteria", "message_template", "channel"]
        for field in required_fields:
            if field not in campaign_data:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Missing required field: {field}"
                )
        
        campaign = await segmentation_manager.create_targeting_campaign(
            session,
            campaign_data["name"],
            campaign_data["segment_criteria"],
            campaign_data["message_template"],
            campaign_data["channel"]
        )
        
        return {
            "status": "success",
            "data": campaign
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{customer_id}/interaction")
async def record_customer_interaction(
    customer_id: str,
    interaction_data: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Record a customer interaction for analytics"""
    try:
        required_fields = ["interaction_type", "channel"]
        for field in required_fields:
            if field not in interaction_data:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required field: {field}"
                )
        
        await segmentation_manager.update_customer_interaction(
            session,
            customer_id,
            interaction_data["interaction_type"],
            interaction_data["channel"],
            interaction_data.get("content"),
            interaction_data.get("sentiment_score"),
            interaction_data.get("intent")
        )
        
        return {
            "status": "success",
            "message": "Interaction recorded successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording interaction for customer {customer_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
async def search_customers(
    segment: Optional[str] = Query(None, description="Customer segment"),
    tier: Optional[str] = Query(None, description="Customer tier"),
    min_lifetime_value: Optional[float] = Query(None, description="Minimum lifetime value"),
    max_churn_score: Optional[float] = Query(None, description="Maximum churn score"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session)
):
    """Search customers by various criteria"""
    try:
        criteria = {}
        
        if segment:
            criteria["segment"] = segment
        if tier:
            criteria["tier"] = tier
        if min_lifetime_value:
            criteria["min_lifetime_value"] = min_lifetime_value
        if max_churn_score:
            criteria["max_churn_score"] = max_churn_score
        if tags:
            criteria["tags"] = [tag.strip() for tag in tags.split(",")]
        
        customers = await segmentation_manager._find_customers_by_criteria(
            session, criteria
        )
        
        return {
            "status": "success",
            "data": {
                "criteria": criteria,
                "count": len(customers),
                "customers": [
                    {
                        "customer_id": c.customer_id,
                        "name": c.name,
                        "email": c.email,
                        "phone": c.phone,
                        "segment": c.segment.value,
                        "tier": c.tier.value,
                        "lifetime_value": c.lifetime_value,
                        "total_orders": c.total_orders,
                        "churn_score": c.churn_score,
                        "tags": c.tags
                    }
                    for c in customers[:limit]
                ]
            }
        }
    except Exception as e:
        logger.error(f"Error searching customers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/segments/available")
async def get_available_segments():
    """Get list of available customer segments"""
    try:
        segments = [
            {"value": segment.value, "name": segment.name}
            for segment in CustomerSegment
        ]
        
        tiers = [
            {"value": tier.value, "name": tier.name}
            for tier in CustomerTier
        ]
        
        return {
            "status": "success",
            "data": {
                "segments": segments,
                "tiers": tiers
            }
        }
    except Exception as e:
        logger.error(f"Error getting available segments: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{customer_id}/profile")
async def get_customer_profile(
    customer_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get comprehensive customer profile with segmentation data"""
    try:
        # Get customer data
        from sqlalchemy import select
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        result = await session.execute(stmt)
        customer = result.scalar_one_or_none()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        # Get RFM scores
        rfm = await segmentation_manager.calculate_rfm_scores(session, customer_id)
        
        profile = {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "segment": customer.segment.value,
            "tier": customer.tier.value,
            "status": customer.status.value,
            "rfm_scores": {
                "recency_days": rfm.recency_days,
                "frequency_count": rfm.frequency_count,
                "monetary_value": rfm.monetary_value,
                "rfm_score": rfm.rfm_score
            },
            "behavioral_data": {
                "total_orders": customer.total_orders,
                "total_spent": customer.total_spent,
                "avg_order_value": customer.avg_order_value,
                "lifetime_value": customer.lifetime_value,
                "total_conversations": customer.total_conversations,
                "total_messages": customer.total_messages,
                "satisfaction_score": customer.satisfaction_score,
                "churn_score": customer.churn_score
            },
            "engagement": {
                "last_activity_date": customer.last_activity_date.isoformat() if customer.last_activity_date else None,
                "preferred_channel": customer.preferred_channel,
                "last_order_date": customer.last_order_date.isoformat() if customer.last_order_date else None,
                "first_order_date": customer.first_order_date.isoformat() if customer.first_order_date else None
            },
            "profile": {
                "location": customer.location,
                "timezone": customer.timezone,
                "language": customer.language,
                "tags": customer.tags
            },
            "created_at": customer.created_at.isoformat(),
            "updated_at": customer.updated_at.isoformat()
        }
        
        return {
            "status": "success",
            "data": profile
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting profile for customer {customer_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e)) 