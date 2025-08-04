from typing import Dict, Any
from twilio.rest import Client
from twilio.request_validator import RequestValidator
import os

class WhatsAppHandler:
    def __init__(self, account_sid: str, auth_token: str, phone_number: str):
        """Initialize WhatsApp handler with Twilio credentials"""
        self.client = Client(account_sid, auth_token)
        self.phone_number = phone_number
        self.validator = RequestValidator(auth_token)

    def validate_webhook(self, signature: str, url: str, params: Dict[str, Any]) -> bool:
        """Validate incoming webhook signature"""
        return self.validator.validate(url, params, signature)

    async def send_message(self, to: str, message: str) -> Dict[str, Any]:
        """Send WhatsApp message"""
        try:
            message = self.client.messages.create(
                from_=f"whatsapp:{self.phone_number}",
                body=message,
                to=f"whatsapp:{to}"
            )
            return {
                "status": "sent",
                "message_sid": message.sid,
                "to": to
            }
        except Exception as e:
            print(f"Error sending WhatsApp message: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }

    def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Parse incoming webhook payload"""
        try:
            # Extract message details from Twilio webhook
            message_data = {
                "customer_id": payload.get("From", "").replace("whatsapp:", ""),
                "message": payload.get("Body", ""),
                "message_sid": payload.get("MessageSid", ""),
                "timestamp": payload.get("MessageTimestamp", ""),
                "channel": "whatsapp"
            }
            return message_data
        except Exception as e:
            print(f"Error parsing WhatsApp webhook: {str(e)}")
            return {}

    async def handle_incoming_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming WhatsApp message"""
        try:
            # Parse the webhook payload
            message_data = self.parse_webhook(payload)
            
            if not message_data:
                return {"status": "error", "message": "Invalid webhook payload"}

            return {
                "status": "success",
                "data": message_data
            }
        except Exception as e:
            print(f"Error handling WhatsApp message: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            } 