#!/usr/bin/env python3
"""
Human Handoff System for D2C Platform
Manages transitions from AI to human agents
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

class HandoffPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class HandoffReason(Enum):
    COMPLEX_QUERY = "complex_query"
    COMPLAINT = "complaint"
    TECHNICAL_ISSUE = "technical_issue"
    REFUND_REQUEST = "refund_request"
    CUSTOMER_REQUEST = "customer_request"
    AI_CONFUSION = "ai_confusion"

class HumanHandoffManager:
    def __init__(self):
        """Initialize human handoff manager"""
        self.active_handoffs = {}
        self.handoff_history = []
        self.available_agents = []
        
        # Handoff rules
        self.handoff_rules = {
            "complaint": {"priority": HandoffPriority.HIGH, "auto_handoff": True},
            "return_refund": {"priority": HandoffPriority.MEDIUM, "auto_handoff": True},
            "support_request": {"priority": HandoffPriority.MEDIUM, "auto_handoff": False},
            "complex_query": {"priority": HandoffPriority.LOW, "auto_handoff": False}
        }
    
    async def assess_handoff_need(self, 
                                 intent: str, 
                                 message: str, 
                                 context: Dict[str, Any],
                                 confidence: float) -> Dict[str, Any]:
        """Assess if a conversation needs human handoff"""
        
        # Check confidence threshold
        if confidence < 0.3:
            return {
                "needs_handoff": True,
                "reason": HandoffReason.AI_CONFUSION,
                "priority": HandoffPriority.MEDIUM,
                "message": "AI confidence is low, transferring to human agent"
            }
        
        # Check intent-based rules
        if intent in self.handoff_rules:
            rule = self.handoff_rules[intent]
            if rule["auto_handoff"]:
                return {
                    "needs_handoff": True,
                    "reason": HandoffReason(intent),
                    "priority": rule["priority"],
                    "message": f"Auto handoff for {intent}"
                }
        
        # Check for keywords that indicate human intervention needed
        urgent_keywords = ["urgent", "emergency", "broken", "angry", "frustrated"]
        if any(keyword in message.lower() for keyword in urgent_keywords):
            return {
                "needs_handoff": True,
                "reason": HandoffReason.COMPLAINT,
                "priority": HandoffPriority.URGENT,
                "message": "Urgent keywords detected, immediate handoff"
            }
        
        # Check conversation length (long conversations might need human)
        conversation_length = context.get("message_count", 0)
        if conversation_length > 10:
            return {
                "needs_handoff": True,
                "reason": HandoffReason.COMPLEX_QUERY,
                "priority": HandoffPriority.LOW,
                "message": "Long conversation, transferring to human"
            }
        
        return {
            "needs_handoff": False,
            "reason": None,
            "priority": None,
            "message": "No handoff needed"
        }
    
    async def initiate_handoff(self, 
                              conversation_id: str,
                              customer_id: str,
                              reason: HandoffReason,
                              priority: HandoffPriority,
                              context: Dict[str, Any]) -> Dict[str, Any]:
        """Initiate a human handoff"""
        
        # Find available agent
        agent = await self._find_available_agent(priority)
        
        if not agent:
            return {
                "status": "error",
                "message": "No available agents",
                "handoff_id": None
            }
        
        # Create handoff record
        handoff_id = f"handoff_{conversation_id}_{datetime.now().timestamp()}"
        
        handoff_record = {
            "handoff_id": handoff_id,
            "conversation_id": conversation_id,
            "customer_id": customer_id,
            "agent_id": agent["id"],
            "reason": reason.value,
            "priority": priority.value,
            "status": "initiated",
            "created_at": datetime.now().isoformat(),
            "context": context
        }
        
        # Store handoff
        self.active_handoffs[handoff_id] = handoff_record
        self.handoff_history.append(handoff_record)
        
        # Notify agent
        await self._notify_agent(agent, handoff_record)
        
        return {
            "status": "success",
            "handoff_id": handoff_id,
            "agent": agent,
            "estimated_wait_time": self._calculate_wait_time(priority)
        }
    
    async def _find_available_agent(self, priority: HandoffPriority) -> Optional[Dict[str, Any]]:
        """Find an available agent based on priority"""
        # Simulate agent availability
        available_agents = [
            {"id": "agent_1", "name": "Sarah", "specialties": ["complaints", "refunds"], "available": True},
            {"id": "agent_2", "name": "Mike", "specialties": ["technical", "support"], "available": True},
            {"id": "agent_3", "name": "Lisa", "specialties": ["general", "sales"], "available": True}
        ]
        
        # Filter by availability
        available = [agent for agent in available_agents if agent["available"]]
        
        if not available:
            return None
        
        # For urgent cases, return first available
        if priority == HandoffPriority.URGENT:
            return available[0]
        
        # For other cases, try to match specialty
        if priority == HandoffPriority.HIGH:
            # Prefer agents with complaint/refund experience
            for agent in available:
                if any(specialty in ["complaints", "refunds"] for specialty in agent["specialties"]):
                    return agent
        
        # Return first available agent
        return available[0]
    
    async def _notify_agent(self, agent: Dict[str, Any], handoff_record: Dict[str, Any]):
        """Notify agent about new handoff"""
        # In real implementation, this would send notification to agent
        print(f"🔔 Notifying agent {agent['name']} about handoff {handoff_record['handoff_id']}")
    
    def _calculate_wait_time(self, priority: HandoffPriority) -> int:
        """Calculate estimated wait time in minutes"""
        wait_times = {
            HandoffPriority.URGENT: 1,
            HandoffPriority.HIGH: 3,
            HandoffPriority.MEDIUM: 5,
            HandoffPriority.LOW: 10
        }
        return wait_times.get(priority, 5)
    
    async def complete_handoff(self, handoff_id: str, resolution: str) -> Dict[str, Any]:
        """Complete a handoff"""
        if handoff_id not in self.active_handoffs:
            return {
                "status": "error",
                "message": "Handoff not found"
            }
        
        handoff = self.active_handoffs[handoff_id]
        handoff["status"] = "completed"
        handoff["completed_at"] = datetime.now().isoformat()
        handoff["resolution"] = resolution
        
        # Remove from active handoffs
        del self.active_handoffs[handoff_id]
        
        return {
            "status": "success",
            "handoff_id": handoff_id,
            "completion_time": handoff["completed_at"]
        }
    
    def get_active_handoffs(self) -> List[Dict[str, Any]]:
        """Get all active handoffs"""
        return list(self.active_handoffs.values())
    
    def get_handoff_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get handoff history"""
        return self.handoff_history[-limit:]
    
    def get_handoff_stats(self) -> Dict[str, Any]:
        """Get handoff statistics"""
        if not self.handoff_history:
            return {"total_handoffs": 0}
        
        reason_counts = {}
        priority_counts = {}
        
        for handoff in self.handoff_history:
            reason = handoff["reason"]
            priority = handoff["priority"]
            
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        return {
            "total_handoffs": len(self.handoff_history),
            "active_handoffs": len(self.active_handoffs),
            "reason_distribution": reason_counts,
            "priority_distribution": priority_counts
        } 