# 🧪 D2C Platform Testing Guide

Complete testing guide for all D2C Platform endpoints with curl commands and setup instructions.

## 📋 Table of Contents

- [Setup Instructions](#setup-instructions)
- [Health Check](#health-check)
- [Agent Endpoints](#agent-endpoints)
- [Channel Webhooks](#channel-webhooks)
- [Web Chat Interface](#web-chat-interface)
- [Vector Database Testing](#vector-database-testing)
- [Customer Segmentation Testing](#customer-segmentation-testing)
- [Complete System Testing](#complete-system-testing)

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- curl (usually pre-installed)
- Virtual environment

### Installation Steps

#### **macOS/Linux:**
```bash
# Clone and navigate to project
cd D2C

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r d2c/config/requirements.txt

# Configure API keys
python api_keys_config.py

# Start the server
python -m uvicorn d2c.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### **Windows:**
```cmd
# Clone and navigate to project
cd D2C

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r d2c\config\requirements.txt

# Configure API keys
python api_keys_config.py

# Start the server
python -m uvicorn d2c.api.main:app --reload --host 0.0.0.0 --port 8000
```

## 🔍 Health Check

### Test Server Status
```bash
# Basic health check
curl -s http://localhost:8000/health

# Expected response:
# {"status":"healthy","service":"d2c-platform","version":"1.0.0"}
```

### Test API Documentation
```bash
# Access Swagger UI
curl -s http://localhost:8000/docs

# Expected response: HTML page with API documentation
```

## 🤖 Agent Endpoints

### 1. WhatsApp Agent
```bash
# Test WhatsApp agent with order inquiry
curl -X POST http://localhost:8000/api/v1/channels/agents/whatsapp \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help with my order",
    "customer_id": "whatsapp_user_123"
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Hi there! Please provide me with your order number so I can assist you better. 📦",
#   "intent": {"intent": "general", "confidence": 0.8, "urgency": "medium"},
#   "channel": "whatsapp"
# }
```

### 2. SMS Agent
```bash
# Test SMS agent with order tracking
curl -X POST http://localhost:8000/api/v1/channels/agents/sms \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Track my order",
    "customer_id": "sms_user_456"
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Hi! For order help, call 1-800-XXX-XXXX.",
#   "sms_type": "support",
#   "channel": "sms"
# }
```

### 3. Email Agent
```bash
# Test Email agent with return request
curl -X POST http://localhost:8000/api/v1/channels/agents/email \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to return my product",
    "customer_id": "email_user_789"
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Subject: Assistance with Product Return\n\nDear Customer,\n\nThank you for reaching out...",
#   "email_type": "support",
#   "subject": "Re: Your inquiry",
#   "channel": "email"
# }
```

### 4. Web Chat Agent
```bash
# Test Web Chat agent with product inquiry
curl -X POST http://localhost:8000/api/v1/channels/agents/web-chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What products do you have?",
    "customer_id": "web_user_101"
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Great question! We have a variety of products available...",
#   "intent": {"intent": "general", "confidence": 0.8, "urgency": "medium"},
#   "channel": "web_chat"
# }
```

### 5. Context-Aware Conversation Testing
```bash
# Test conversation with context history
curl -X POST http://localhost:8000/api/v1/channels/agents/test-conversation \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need help with my order",
    "customer_id": "test_user",
    "channel": "web_chat",
    "conversation_history": [
      {
        "content": "Hello",
        "sender_type": "customer",
        "created_at": "2025-08-04T18:00:00"
      },
      {
        "content": "Hello! Welcome to our web chat support. How can I assist you today?",
        "sender_type": "ai",
        "created_at": "2025-08-04T18:00:01"
      }
    ]
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Of course! I can assist you with your order. Could you please provide me with your order number...",
#   "intent": {"intent": "general", "confidence": 0.8, "urgency": "medium"},
#   "channel": "web_chat"
# }
```

## 📱 Channel Webhooks

### 1. WhatsApp Webhook
```bash
# Test WhatsApp webhook (simulated)
curl -X POST http://localhost:8000/api/v1/channels/whatsapp/webhook \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "From=whatsapp:+919661474996&Body=Hello&To=whatsapp:+14155238886"

# Expected response: Processed message with AI response
```

### 2. SMS Webhook
```bash
# Test SMS webhook (simulated)
curl -X POST http://localhost:8000/api/v1/channels/sms/webhook \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "From=+919661474996&Body=Track my order&To=+13183512737"

# Expected response: Processed message with AI response
```

### 3. Email Webhook
```bash
# Test Email webhook
curl -X POST http://localhost:8000/api/v1/channels/email/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "email_user_123",
    "message": "I need help with my order",
    "subject": "Order Help Request",
    "from": "customer@example.com"
  }'

# Expected response: Processed email with AI response
```

### 4. Web Chat Message
```bash
# Test Web Chat message
curl -X POST http://localhost:8000/api/v1/channels/web-chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "web_chat_user_123",
    "message": "Hello, how are you?",
    "channel": "web_chat"
  }'

# Expected response:
# {
#   "status": "success",
#   "response": "Hello! I am here and ready to assist you. How can I help you today?",
#   "intent": {"intent": "general", "confidence": 0.8, "urgency": "medium"},
#   "channel": "web_chat"
# }
```

## 🌐 Web Interfaces

### Web Chat Interface
```bash
# Get the web chat interface
curl -s http://localhost:8000/api/v1/channels/web-chat/interface

# Expected response: HTML page with chat interface
```

### Customer Segmentation Dashboard
```bash
# Get the customer dashboard
curl -s http://localhost:8000/api/v1/channels/customer-dashboard

# Expected response: HTML page with customer segmentation dashboard
```

### Open in Browser
- **Web Chat**: `http://localhost:8000/api/v1/channels/web-chat/interface`
- **Customer Dashboard**: `http://localhost:8000/api/v1/channels/customer-dashboard`

## 🔍 Vector Database Testing

### Test Vector Database
```bash
# Run vector database test
python test_simple_vector_db.py

# Expected output:
# 🔍 Testing Simple Vector Database System...
# ✅ Added FAQ: How do I track my order?...
# ✅ Added Product: Smartphone X1
# ✅ Added KB Article: Setting Up Your Account
# 🎉 All simple vector database tests passed!
```

### Test Vector Database Search
```bash
# Test FAQ search
curl -X POST http://localhost:8000/api/v1/channels/agents/test-conversation \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How do I track my order?",
    "customer_id": "test_user",
    "channel": "web_chat",
    "conversation_history": []
  }'
```

## 🧪 Complete System Testing

### Run Complete System Test
```bash
# Test all components
python test_complete_system.py

# Expected output:
# 🧠 Testing Intent Classification...
# ⚡ Testing Action System...
# 👥 Testing Human Handoff System...
# 🔍 Testing Vector Database...
# 📱 Testing Channel Integrations...
# 🤖 Testing Agent Manager...
# 🎯 Overall: 6/6 tests passed
# 🎉 All systems working perfectly!
```

### Test Channel Integrations
```bash
# Test SMS and WhatsApp sending
python test_optimized.py

# Expected output:
# ✅ SMS: SMxxxxxxxxxxxxxxxxxxxxxxxx
# ✅ WhatsApp: SMxxxxxxxxxxxxxxxxxxxxxxxx
# ❌ Email: HTTP Error 403: Forbidden (domain verification needed)
```

## 🔧 Troubleshooting

### Common Issues

#### 1. **Server Not Starting**
```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill existing process
pkill -f "uvicorn d2c.api.main:app"

# Start server again
python -m uvicorn d2c.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. **API Key Issues**
```bash
# Check environment variables
echo $OPENAI_API_KEY

# Reconfigure API keys
python api_keys_config.py
```

#### 3. **Database Issues**
```bash
# Check database file
ls -la *.db

# Remove test databases
rm -f test_*.sqlite d2c.db
```

#### 4. **Import Errors**
```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r d2c/config/requirements.txt
```

### Error Codes

| Error | Description | Solution |
|-------|-------------|----------|
| `401 Unauthorized` | OpenAI API key invalid | Update API key in `api_keys_config.py` |
| `403 Forbidden` | SendGrid domain not verified | Verify domain in SendGrid dashboard |
| `404 Not Found` | Endpoint doesn't exist | Check URL and server status |
| `500 Internal Server Error` | Server error | Check logs and restart server |

## 📊 Performance Testing

### Load Testing
```bash
# Test multiple concurrent requests
for i in {1..10}; do
  curl -X POST http://localhost:8000/api/v1/channels/agents/whatsapp \
    -H "Content-Type: application/json" \
    -d '{"message": "Test message $i", "customer_id": "test_user_$i"}' &
done
wait
```

### Response Time Testing
```bash
# Test response time
curl -w "@-" -o /dev/null -s "http://localhost:8000/health" <<'EOF'
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
EOF
```

## 🎯 Test Scenarios

### 1. **Order Tracking Flow**
```bash
# Customer asks about order
curl -X POST http://localhost:8000/api/v1/channels/agents/whatsapp \
  -H "Content-Type: application/json" \
  -d '{"message": "Where is my order #12345?", "customer_id": "user123"}'

# Expected: AI asks for order number, provides tracking info
```

### 2. **Product Inquiry Flow**
```bash
# Customer asks about products
curl -X POST http://localhost:8000/api/v1/channels/agents/web-chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What smartphones do you have?", "customer_id": "user456"}'

# Expected: AI provides product information and links
```

### 3. **Return Request Flow**
```bash
# Customer wants to return product
curl -X POST http://localhost:8000/api/v1/channels/agents/email \
  -H "Content-Type: application/json" \
  -d '{"message": "I want to return my phone", "customer_id": "user789"}'

# Expected: AI provides detailed return process
```

### 4. **Context-Aware Conversation**
```bash
# Multi-turn conversation
curl -X POST http://localhost:8000/api/v1/channels/agents/test-conversation \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Yes, my order number is 12345",
    "customer_id": "user123",
    "channel": "web_chat",
    "conversation_history": [
      {"content": "I need help with my order", "sender_type": "customer"},
      {"content": "Could you provide your order number?", "sender_type": "ai"}
    ]
  }'

# Expected: AI remembers previous context and provides order status
```

## 🎯 Customer Segmentation Testing

### 1. **RFM Analysis**
```bash
# Get RFM scores for a customer
curl -X GET http://localhost:8000/api/v1/customers/vip_001/rfm

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "customer_id": "vip_001",
#     "recency_days": 5,
#     "frequency_count": 15,
#     "monetary_value": 2500.0,
#     "r_score": 5,
#     "f_score": 5,
#     "m_score": 5,
#     "rfm_score": "555"
#   }
# }
```

### 2. **Customer Segmentation**
```bash
# Segment a customer based on behavior
curl -X POST http://localhost:8000/api/v1/customers/vip_001/segment

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "customer_id": "vip_001",
#     "segment": "vip",
#     "tier": "platinum",
#     "tags": ["high_value", "frequent_buyer", "recent_buyer", "prefers_whatsapp", "satisfied"],
#     "rfm_score": "555",
#     "lifetime_value": 2500.0,
#     "churn_score": 0.1
#   }
# }
```

### 3. **Customer Recommendations**
```bash
# Get personalized recommendations
curl -X GET http://localhost:8000/api/v1/customers/vip_001/recommendations

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "customer_id": "vip_001",
#     "segment": "vip",
#     "rfm_score": "555",
#     "recommendations": [
#       "Exclusive VIP product launches",
#       "Priority customer support",
#       "Early access to sales",
#       "Personalized product recommendations"
#     ],
#     "lifetime_value": 2500.0,
#     "churn_risk": 0.1
#   }
# }
```

### 4. **Segment Analytics**
```bash
# Get analytics for all segments
curl -X GET http://localhost:8000/api/v1/customers/segments/analytics

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "total_customers": 5,
#     "segments": {
#       "vip": {
#         "count": 1,
#         "percentage": 20.0,
#         "avg_lifetime_value": 2500.0,
#         "avg_churn_score": 0.1
#       },
#       "loyal": {
#         "count": 1,
#         "percentage": 20.0,
#         "avg_lifetime_value": 1200.0,
#         "avg_churn_score": 0.2
#       }
#     }
#   }
# }
```

### 5. **Marketing Campaigns**
```bash
# Create targeted campaign
curl -X POST http://localhost:8000/api/v1/customers/campaigns/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "VIP Exclusive Launch",
    "segment_criteria": {
      "segment": "vip",
      "min_lifetime_value": 1000
    },
    "message_template": "Dear VIP Customer, you are invited to our exclusive product launch! 🎉",
    "channel": "whatsapp"
  }'

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "name": "VIP Exclusive Launch",
#     "criteria": {"segment": "vip", "min_lifetime_value": 1000},
#     "target_customers": 1,
#     "message_template": "Dear VIP Customer, you are invited to our exclusive product launch! 🎉",
#     "channel": "whatsapp",
#     "created_at": "2025-01-27T10:30:00",
#     "status": "draft"
#   }
# }
```

### 6. **Customer Search**
```bash
# Search customers by criteria
curl -X GET "http://localhost:8000/api/v1/customers/search?segment=vip&min_lifetime_value=1000"

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "criteria": {"segment": "vip", "min_lifetime_value": 1000},
#     "count": 1,
#     "customers": [
#       {
#         "customer_id": "vip_001",
#         "name": "John VIP",
#         "email": "john.vip@example.com",
#         "segment": "vip",
#         "tier": "platinum",
#         "lifetime_value": 2500.0,
#         "total_orders": 15,
#         "churn_score": 0.1,
#         "tags": ["high_value", "frequent_buyer"]
#       }
#     ]
#   }
# }
```

### 7. **Customer Profile**
```bash
# Get comprehensive customer profile
curl -X GET http://localhost:8000/api/v1/customers/vip_001/profile

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "customer_id": "vip_001",
#     "name": "John VIP",
#     "email": "john.vip@example.com",
#     "segment": "vip",
#     "tier": "platinum",
#     "rfm_scores": {
#       "recency_days": 5,
#       "frequency_count": 15,
#       "monetary_value": 2500.0,
#       "rfm_score": "555"
#     },
#     "behavioral_data": {
#       "total_orders": 15,
#       "total_spent": 2500.0,
#       "lifetime_value": 2500.0,
#       "satisfaction_score": 9.2,
#       "churn_score": 0.1
#     },
#     "engagement": {
#       "last_activity_date": "2025-01-25T10:30:00",
#       "preferred_channel": "whatsapp",
#       "last_order_date": "2025-01-22T10:30:00"
#     }
#   }
# }
```

### 8. **Record Customer Interaction**
```bash
# Record customer interaction for analytics
curl -X POST http://localhost:8000/api/v1/customers/vip_001/interaction \
  -H "Content-Type: application/json" \
  -d '{
    "interaction_type": "conversation",
    "channel": "whatsapp",
    "content": "I need help with my order",
    "sentiment_score": 0.8,
    "intent": "support_request"
  }'

# Expected response:
# {
#   "status": "success",
#   "message": "Interaction recorded successfully"
# }
```

### 9. **Get Available Segments**
```bash
# Get list of available segments and tiers
curl -X GET http://localhost:8000/api/v1/customers/segments/available

# Expected response:
# {
#   "status": "success",
#   "data": {
#     "segments": [
#       {"value": "vip", "name": "VIP"},
#       {"value": "loyal", "name": "LOYAL"},
#       {"value": "active", "name": "ACTIVE"},
#       {"value": "inactive", "name": "INACTIVE"},
#       {"value": "new", "name": "NEW"},
#       {"value": "at_risk", "name": "AT_RISK"},
#       {"value": "churned", "name": "CHURNED"},
#       {"value": "potential", "name": "POTENTIAL"}
#     ],
#     "tiers": [
#       {"value": "platinum", "name": "PLATINUM"},
#       {"value": "gold", "name": "GOLD"},
#       {"value": "silver", "name": "SILVER"},
#       {"value": "bronze", "name": "BRONZE"},
#       {"value": "prospect", "name": "PROSPECT"}
#     ]
#   }
# }
```

## 📈 Monitoring

### Health Check Monitoring
```bash
# Continuous health monitoring
watch -n 5 'curl -s http://localhost:8000/health'
```

### Log Monitoring
```bash
# Monitor server logs
tail -f logs/d2c.log
```

---

**🎉 Your D2C Platform is ready for comprehensive testing!**

For more information, see the main [README.md](README.md) file. 