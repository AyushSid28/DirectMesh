# 🗄️ Customer Data Storage & Retrieval System

## 📊 Database Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                    CUSTOMERS TABLE                             │
│  (Primary Profile - One record per customer)                  │
├─────────────────────────────────────────────────────────────────┤
│ customer_id (PRIMARY KEY) ←─── This is the central identifier │
│ name, email, phone, location                                  │
│ total_orders, total_spent, lifetime_value                     │
│ segment, tier, tags                                           │
│ churn_score, satisfaction_score                               │
│ profile_data (JSON) ←─── Flexible additional data             │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ customer_id (FOREIGN KEY)
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│              CUSTOMER_INTERACTIONS TABLE                      │
│  (Activity History - Multiple records per customer)           │
├─────────────────────────────────────────────────────────────────┤
│ customer_id (FOREIGN KEY) ←─── Links to customers table       │
│ interaction_type (order, conversation, feedback)              │
│ channel (whatsapp, email, sms, web)                          │
│ content, sentiment_score, intent                              │
│ interaction_data (JSON) ←─── Additional context               │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ customer_id (FOREIGN KEY)
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│               CUSTOMER_ANALYTICS TABLE                        │
│  (Aggregated Metrics - Daily records per customer)            │
├─────────────────────────────────────────────────────────────────┤
│ customer_id (FOREIGN KEY) ←─── Links to customers table       │
│ date (daily metrics)                                          │
│ conversations_count, messages_count                           │
│ orders_count, revenue                                         │
│ channel_usage (whatsapp, sms, email, web_chat)               │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 How Data Flows with Just Customer ID

### 1. **Data Storage Process**
```
Customer Activity → Interaction Record → Analytics Aggregation
     ↓                    ↓                      ↓
Customer Profile ←─── customer_id ←─── customer_id
```

### 2. **Data Retrieval Process**
```
customer_id = "vip_001"
     ↓
┌─────────────────────────────────────────────────────────────┐
│                    SINGLE QUERY                            │
│  SELECT * FROM customers WHERE customer_id = 'vip_001'    │
└─────────────────────────────────────────────────────────────┘
     ↓
┌─────────────────────────────────────────────────────────────┐
│                 COMPLETE CUSTOMER PROFILE                  │
│  • Basic Info (name, email, phone, location)              │
│  • Behavioral Data (orders, spending, dates)              │
│  • Engagement Metrics (conversations, messages)            │
│  • Segmentation (segment, tier, tags)                     │
│  • Analytics (churn_score, lifetime_value)                │
│  • Profile Data (JSON - age, occupation, interests)       │
└─────────────────────────────────────────────────────────────┘
```

### 3. **Related Data Retrieval**
```
customer_id = "vip_001"
     ↓
┌─────────────────────────────────────────────────────────────┐
│              INTERACTION HISTORY                           │
│  SELECT * FROM customer_interactions                       │
│  WHERE customer_id = 'vip_001'                            │
│  ORDER BY created_at DESC                                  │
└─────────────────────────────────────────────────────────────┘
     ↓
┌─────────────────────────────────────────────────────────────┐
│              ANALYTICS HISTORY                             │
│  SELECT * FROM customer_analytics                          │
│  WHERE customer_id = 'vip_001'                            │
│  ORDER BY date DESC                                        │
└─────────────────────────────────────────────────────────────┘
```

## 🎯 Real-World Example

### **Customer ID: `vip_001`**

#### **1. Basic Profile (from customers table)**
```json
{
  "customer_id": "vip_001",
  "name": "John VIP",
  "email": "john.vip@example.com",
  "phone": "+1234567890",
  "location": "New York",
  "total_orders": 15,
  "total_spent": 2500.0,
  "lifetime_value": 2500.0,
  "segment": "VIP",
  "tier": "PLATINUM",
  "churn_score": 0.1,
  "satisfaction_score": 9.2,
  "profile_data": {
    "age": 35,
    "occupation": "Software Engineer",
    "interests": ["technology", "fitness", "travel"]
  }
}
```

#### **2. Interaction History (from customer_interactions table)**
```json
[
  {
    "customer_id": "vip_001",
    "interaction_type": "order",
    "channel": "web",
    "content": "Order #12345 - iPhone 15 Pro",
    "sentiment_score": 0.9,
    "intent": "purchase",
    "interaction_data": {
      "order_value": 999.99,
      "products": ["iPhone 15 Pro"]
    }
  },
  {
    "customer_id": "vip_001",
    "interaction_type": "conversation",
    "channel": "whatsapp",
    "content": "I need help with my order tracking",
    "sentiment_score": 0.7,
    "intent": "support_request"
  }
]
```

#### **3. Analytics Data (from customer_analytics table)**
```json
[
  {
    "customer_id": "vip_001",
    "date": "2025-08-04",
    "conversations_count": 3,
    "messages_count": 15,
    "orders_count": 1,
    "revenue": 999.99,
    "whatsapp_usage": 10,
    "email_usage": 3
  }
]
```

## 🚀 API Endpoints That Use This System

### **1. Get Customer Profile**
```bash
GET /api/v1/customers/vip_001/profile
```
**Returns**: Complete customer profile with all related data

### **2. Segment Customer**
```bash
POST /api/v1/customers/vip_001/segment
```
**Process**: 
1. Retrieves customer data using customer_id
2. Calculates RFM scores from behavioral data
3. Determines segment based on rules
4. Updates customer record with new segment

### **3. Get RFM Analysis**
```bash
GET /api/v1/customers/vip_001/rfm
```
**Process**:
1. Gets customer's order history from customer_id
2. Calculates Recency, Frequency, Monetary scores
3. Returns detailed RFM analysis

### **4. Record Interaction**
```bash
POST /api/v1/customers/vip_001/interaction
```
**Process**:
1. Creates new interaction record with customer_id
2. Updates customer's activity metrics
3. Triggers analytics aggregation

## 💡 Key Benefits

### **1. Single Source of Truth**
- Customer ID is the central identifier
- All data linked through this ID
- No data duplication or inconsistency

### **2. Complete Customer View**
- One query gets basic profile
- Related queries get history and analytics
- All data available for personalization

### **3. Scalable Architecture**
- Separate tables for different data types
- Efficient indexing on customer_id
- Easy to add new data types

### **4. Real-time Updates**
- New interactions immediately available
- Analytics updated automatically
- Segmentation recalculated as needed

### **5. Flexible Data Storage**
- JSON fields for complex data
- Easy to add new fields
- Backward compatible

## 🔧 How to Add New Customer Data

### **1. Add to Existing Customer**
```python
# Get customer
customer = await session.execute(
    select(Customer).where(Customer.customer_id == "vip_001")
).scalar_one()

# Update data
customer.total_orders += 1
customer.total_spent += 150.0
customer.last_order_date = datetime.now()

# Add interaction
interaction = CustomerInteraction(
    customer_id="vip_001",
    interaction_type="order",
    channel="web",
    content="New order placed",
    sentiment_score=0.9
)
session.add(interaction)
await session.commit()
```

### **2. Create New Customer**
```python
customer = Customer(
    customer_id="new_customer_123",
    name="Jane Doe",
    email="jane@example.com",
    phone="+1234567890",
    location="Los Angeles",
    total_orders=0,
    total_spent=0.0,
    lifetime_value=0.0
)
session.add(customer)
await session.commit()
```

This system ensures that **just by knowing a customer ID**, you can access their complete profile, interaction history, analytics, and get personalized recommendations! 🎯 