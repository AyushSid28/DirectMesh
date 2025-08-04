#!/usr/bin/env python3
"""
Action Manager for D2C Platform
Handles automated actions based on customer intents and business rules
"""

import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import os

class ActionManager:
    def __init__(self):
        """Initialize action manager"""
        self.actions = {
            "order_tracking": self._handle_order_tracking,
            "product_inquiry": self._handle_product_inquiry,
            "support_request": self._handle_support_request,
            "complaint": self._handle_complaint,
            "return_refund": self._handle_return_refund,
            "general_inquiry": self._handle_general_inquiry,
            "greeting": self._handle_greeting,
            "spam": self._handle_spam
        }
        
        # Action history for tracking
        self.action_history = []
    
    async def execute_action(self, intent: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute action based on intent"""
        try:
            if intent in self.actions:
                action_result = await self.actions[intent](context)
                
                # Log action
                self._log_action(intent, context, action_result)
                
                return {
                    "status": "success",
                    "action": intent,
                    "result": action_result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "message": f"Unknown intent: {intent}",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _handle_order_tracking(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle order tracking requests"""
        order_number = context.get("order_number", "")
        customer_id = context.get("customer_id", "")
        
        # Simulate order lookup
        order_status = await self._lookup_order_status(order_number, customer_id)
        
        return {
            "type": "order_tracking",
            "order_number": order_number,
            "status": order_status,
            "response": f"Your order {order_number} is currently {order_status}.",
            "requires_human": order_status == "delayed" or order_status == "cancelled"
        }
    
    async def _handle_product_inquiry(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle product inquiries"""
        product_query = context.get("message", "")
        
        # Simulate product search
        product_info = await self._search_products(product_query)
        
        return {
            "type": "product_inquiry",
            "query": product_query,
            "products": product_info,
            "response": f"I found {len(product_info)} products matching your query.",
            "requires_human": len(product_info) == 0
        }
    
    async def _handle_support_request(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle support requests"""
        issue = context.get("message", "")
        
        # Check if issue is complex
        complexity = await self._assess_issue_complexity(issue)
        
        return {
            "type": "support_request",
            "issue": issue,
            "complexity": complexity,
            "response": "I understand you need support. Let me connect you with our team.",
            "requires_human": complexity in ["high", "critical"]
        }
    
    async def _handle_complaint(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle customer complaints"""
        complaint = context.get("message", "")
        
        return {
            "type": "complaint",
            "complaint": complaint,
            "response": "I'm sorry to hear about this issue. Let me escalate this to our team immediately.",
            "requires_human": True,  # Complaints always need human attention
            "priority": "high"
        }
    
    async def _handle_return_refund(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle return and refund requests"""
        order_number = context.get("order_number", "")
        
        return {
            "type": "return_refund",
            "order_number": order_number,
            "response": "I'll help you with your return/refund request. Let me connect you with our customer service team.",
            "requires_human": True,  # Returns/refunds need human processing
            "priority": "medium"
        }
    
    async def _handle_general_inquiry(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general inquiries"""
        inquiry = context.get("message", "")
        
        return {
            "type": "general_inquiry",
            "inquiry": inquiry,
            "response": "Thank you for your inquiry. Let me help you with that.",
            "requires_human": False
        }
    
    async def _handle_greeting(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle greetings"""
        return {
            "type": "greeting",
            "response": "Hello! Welcome to our customer service. How can I help you today?",
            "requires_human": False
        }
    
    async def _handle_spam(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle spam messages"""
        return {
            "type": "spam",
            "response": "I'm sorry, I couldn't understand your message. Could you please rephrase?",
            "requires_human": False
        }
    
    async def _lookup_order_status(self, order_number: str, customer_id: str) -> str:
        """Simulate order status lookup"""
        # In real implementation, this would query your order database
        if order_number:
            return "shipped"  # Simulated status
        return "not_found"
    
    async def _search_products(self, query: str) -> List[Dict[str, Any]]:
        """Simulate product search"""
        # In real implementation, this would query your product database
        return [
            {"id": "1", "name": "Sample Product", "price": "$99.99"},
            {"id": "2", "name": "Another Product", "price": "$149.99"}
        ]
    
    async def _assess_issue_complexity(self, issue: str) -> str:
        """Assess the complexity of a support issue"""
        # Simple keyword-based complexity assessment
        complex_keywords = ["broken", "error", "crash", "urgent", "emergency"]
        if any(keyword in issue.lower() for keyword in complex_keywords):
            return "high"
        return "low"
    
    def _log_action(self, intent: str, context: Dict[str, Any], result: Dict[str, Any]):
        """Log action for analytics"""
        self.action_history.append({
            "intent": intent,
            "context": context,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_action_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent action history"""
        return self.action_history[-limit:]
    
    def get_action_stats(self) -> Dict[str, Any]:
        """Get action statistics"""
        if not self.action_history:
            return {"total_actions": 0}
        
        intent_counts = {}
        for action in self.action_history:
            intent = action["intent"]
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        return {
            "total_actions": len(self.action_history),
            "intent_distribution": intent_counts,
            "last_action": self.action_history[-1] if self.action_history else None
        } 