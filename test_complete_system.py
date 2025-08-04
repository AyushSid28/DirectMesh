#!/usr/bin/env python3
"""
Complete System Test for D2C Platform
Tests all components working together
"""

import asyncio
import os
from typing import Dict, Any

# Import our components
from d2c.core.ai.agent_manager import AgentManager
from d2c.core.ai.agents.intent_classifier import IntentClassifier
from d2c.core.actions.action_manager import ActionManager
from d2c.core.conversation.human_handoff import HumanHandoffManager
from d2c.channels.whatsapp.handler import WhatsAppHandler
from d2c.data.simple_vector_store import SimpleVectorStore
from twilio.rest import Client
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# API Keys
API_KEYS = {
    "OPENAI_API_KEY": "YOUR_OPENAI_API_KEY_HERE",
    "TWILIO_ACCOUNT_SID": "YOUR_TWILIO_ACCOUNT_SID_HERE",
    "TWILIO_AUTH_TOKEN": "YOUR_TWILIO_AUTH_TOKEN_HERE",
    "TWILIO_SMS_NUMBER": "YOUR_TWILIO_SMS_NUMBER_HERE",
    "TWILIO_WHATSAPP_NUMBER": "YOUR_TWILIO_WHATSAPP_NUMBER_HERE",
    "SENDGRID_API_KEY": "YOUR_SENDGRID_API_KEY_HERE",
    "SENDGRID_FROM_EMAIL": "YOUR_SENDGRID_FROM_EMAIL_HERE"
}

class CompleteSystemTester:
    def __init__(self):
        """Initialize all system components"""
        # Set environment variables
        for key, value in API_KEYS.items():
            os.environ[key] = value
        
        # Initialize components
        self.agent_manager = AgentManager(API_KEYS["OPENAI_API_KEY"])
        self.intent_classifier = IntentClassifier(API_KEYS["OPENAI_API_KEY"])
        self.action_manager = ActionManager()
        self.handoff_manager = HumanHandoffManager()
        self.vector_store = SimpleVectorStore("./test_complete_vector_db.sqlite")
        
        # Initialize channel handlers
        self.twilio_client = Client(API_KEYS["TWILIO_ACCOUNT_SID"], API_KEYS["TWILIO_AUTH_TOKEN"])
        self.sendgrid_client = SendGridAPIClient(api_key=API_KEYS["SENDGRID_API_KEY"])
        
        print("🚀 Complete System Tester initialized!")
    
    async def test_intent_classification(self):
        """Test intent classification"""
        print("\n🧠 Testing Intent Classification...")
        
        test_messages = [
            "I want to track my order #12345",
            "What products do you have?",
            "I'm having trouble with my order",
            "Hello, how are you?",
            "I need a refund for my purchase"
        ]
        
        results = []
        for message in test_messages:
            result = await self.intent_classifier.classify_intent(message)
            results.append(result)
            print(f"   '{message}' → {result['intent']} (confidence: {result['confidence']})")
        
        return len([r for r in results if r['intent'] != 'general_inquiry']) > 0
    
    async def test_action_system(self):
        """Test action system"""
        print("\n⚡ Testing Action System...")
        
        test_cases = [
            {"intent": "order_tracking", "context": {"order_number": "12345", "customer_id": "test_user"}},
            {"intent": "product_inquiry", "context": {"message": "smartphone", "customer_id": "test_user"}},
            {"intent": "complaint", "context": {"message": "My order is broken", "customer_id": "test_user"}},
            {"intent": "greeting", "context": {"message": "Hello", "customer_id": "test_user"}}
        ]
        
        results = []
        for case in test_cases:
            result = await self.action_manager.execute_action(case["intent"], case["context"])
            results.append(result)
            print(f"   {case['intent']} → {result['status']}")
        
        return len([r for r in results if r['status'] == 'success']) > 0
    
    async def test_human_handoff(self):
        """Test human handoff system"""
        print("\n👥 Testing Human Handoff System...")
        
        test_cases = [
            {"intent": "complaint", "message": "I'm very angry about my order", "confidence": 0.8},
            {"intent": "greeting", "message": "Hello", "confidence": 0.9},
            {"intent": "support_request", "message": "My app is broken", "confidence": 0.7}
        ]
        
        results = []
        for case in test_cases:
            result = await self.handoff_manager.assess_handoff_need(
                case["intent"], 
                case["message"], 
                {"message_count": 1}, 
                case["confidence"]
            )
            results.append(result)
            print(f"   {case['intent']} → Handoff needed: {result['needs_handoff']}")
        
        return len([r for r in results if r['needs_handoff']]) > 0
    
    async def test_channel_integrations(self):
        """Test channel integrations"""
        print("\n📱 Testing Channel Integrations...")
        
        # Test SMS
        try:
            sms_message = self.twilio_client.messages.create(
                body="Complete system test - SMS working!",
                from_=API_KEYS["TWILIO_SMS_NUMBER"],
                to="+919661474996"
            )
            print(f"   ✅ SMS: {sms_message.sid}")
            sms_success = True
        except Exception as e:
            print(f"   ❌ SMS: {e}")
            sms_success = False
        
        # Test WhatsApp
        try:
            whatsapp_message = self.twilio_client.messages.create(
                body="Complete system test - WhatsApp working!",
                from_=f"whatsapp:{API_KEYS['TWILIO_WHATSAPP_NUMBER']}",
                to="whatsapp:+919661474996"
            )
            print(f"   ✅ WhatsApp: {whatsapp_message.sid}")
            whatsapp_success = True
        except Exception as e:
            print(f"   ❌ WhatsApp: {e}")
            whatsapp_success = False
        
        # Test Email
        try:
            email = Mail(
                from_email=API_KEYS["SENDGRID_FROM_EMAIL"],
                to_emails="ayushsiddhant2@gmail.com",
                subject="Complete System Test - Email",
                html_content="<h2>Complete system test - Email working!</h2>"
            )
            response = self.sendgrid_client.send(email)
            print(f"   ✅ Email: Status {response.status_code}")
            email_success = True
        except Exception as e:
            print(f"   ❌ Email: {e}")
            email_success = False
        
        return sms_success and whatsapp_success
    
    async def test_agent_manager(self):
        """Test agent manager"""
        print("\n🤖 Testing Agent Manager...")
        
        test_messages = [
            {"channel": "whatsapp", "message": "Hello, I need help"},
            {"channel": "email", "message": "Product inquiry"},
            {"channel": "sms", "message": "Track my order"}
        ]
        
        results = []
        for test in test_messages:
            try:
                result = await self.agent_manager.process_message(
                    channel=test["channel"],
                    message=test["message"],
                    context={"customer_id": "test_user", "channel": test["channel"]}
                )
                results.append(result)
                print(f"   {test['channel']}: {result.get('response', 'No response')[:50]}...")
            except Exception as e:
                print(f"   ❌ {test['channel']}: {e}")
                results.append({"error": str(e)})
        
        return len([r for r in results if 'response' in r]) > 0
    
    async def test_vector_database(self):
        """Test vector database functionality"""
        print("\n🔍 Testing Vector Database...")
        
        try:
            # Populate sample data
            self.vector_store.populate_sample_data()
            
            # Test FAQ search
            faq_results = self.vector_store.search_faq("order tracking", n_results=3)
            print(f"   FAQ search: Found {len(faq_results)} results")
            
            # Test product search
            product_results = self.vector_store.search_products("smartphone", n_results=3)
            print(f"   Product search: Found {len(product_results)} results")
            
            # Test KB search
            kb_results = self.vector_store.search_knowledge_base("account setup", n_results=3)
            print(f"   KB search: Found {len(kb_results)} results")
            
            # Test conversation storage and search
            conv_id = self.vector_store.add_conversation(
                customer_id="test_user_456",
                message="I need help with my order",
                response="I'll help you track your order. Can you provide your order number?",
                channel="whatsapp"
            )
            conv_results = self.vector_store.search_conversations("order help", customer_id="test_user_456")
            print(f"   Conversation search: Found {len(conv_results)} results")
            
            # Get stats
            stats = self.vector_store.get_collection_stats()
            total_items = sum(stat['count'] for stat in stats.values())
            print(f"   Total items in vector store: {total_items}")
            
            self.vector_store.close()
            return len(faq_results) > 0 and len(product_results) > 0
            
        except Exception as e:
            print(f"   ❌ Vector database error: {e}")
            return False
    
    async def run_complete_test(self):
        """Run all tests"""
        print("=" * 60)
        print("🧪 Complete D2C Platform System Test")
        print("=" * 60)
        
        tests = [
            ("Intent Classification", self.test_intent_classification),
            ("Action System", self.test_action_system),
            ("Human Handoff", self.test_human_handoff),
            ("Vector Database", self.test_vector_database),
            ("Channel Integrations", self.test_channel_integrations),
            ("Agent Manager", self.test_agent_manager)
        ]
        
        results = {}
        for test_name, test_func in tests:
            try:
                result = await test_func()
                results[test_name] = result
            except Exception as e:
                print(f"❌ {test_name} failed: {e}")
                results[test_name] = False
        
        print("\n" + "=" * 60)
        print("📊 Complete System Test Results")
        print("=" * 60)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"   {test_name}: {status}")
        
        passed = sum(results.values())
        total = len(results)
        print(f"\n🎯 Overall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All systems working perfectly!")
        elif passed >= total * 0.8:
            print("✅ Most systems working well!")
        else:
            print("⚠️  Some systems need attention")
        
        return results

async def main():
    """Main function"""
    tester = CompleteSystemTester()
    await tester.run_complete_test()

if __name__ == "__main__":
    asyncio.run(main()) 