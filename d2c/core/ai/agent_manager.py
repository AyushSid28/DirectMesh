from typing import Dict, Any, Optional
from .agents.whatsapp_agent import WhatsAppAgent
from .agents.email_agent import EmailAgent
from .agents.sms_agent import SMSAgent
from .agents.web_chat_agent import WebChatAgent
import os

class AgentManager:
    """Manages all AI agents for different channels"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.agents = {
            "whatsapp": WhatsAppAgent(self.api_key),
            "email": EmailAgent(self.api_key),
            "sms": SMSAgent(self.api_key),
            "web_chat": WebChatAgent(self.api_key)
        }
    
    async def process_message(
        self,
        channel: str,
        message: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process message using appropriate agent"""
        try:
            # Get the right agent for the channel
            agent = self.agents.get(channel.lower())
            
            if not agent:
                return {
                    "status": "error",
                    "message": f"Unsupported channel: {channel}",
                    "channel": channel
                }
            
            # Process with the appropriate agent
            result = await agent.process_message(message, context)
            
            # Add channel info to result
            result["channel"] = channel
            
            return result
            
        except Exception as e:
            print(f"Error in AgentManager: {str(e)}")
            return {
                "status": "error",
                "message": "An error occurred while processing your message.",
                "channel": channel
            }
    
    def get_agent(self, channel: str):
        """Get a specific agent"""
        return self.agents.get(channel.lower())
    
    def get_supported_channels(self) -> list:
        """Get list of supported channels"""
        return list(self.agents.keys())
    
    async def analyze_intent(self, channel: str, message: str) -> Dict[str, Any]:
        """Analyze intent using channel-specific agent"""
        try:
            agent = self.agents.get(channel.lower())
            if agent and hasattr(agent, '_analyze_intent'):
                return await agent._analyze_intent(message)
            else:
                return {
                    "intent": "general",
                    "confidence": 0.5,
                    "urgency": "medium"
                }
        except Exception as e:
            print(f"Error analyzing intent: {str(e)}")
            return {
                "intent": "general",
                "confidence": 0.5,
                "urgency": "medium"
            } 