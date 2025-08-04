# 🔑 D2C Platform API Keys Guide

## **Required API Keys for Real-World Integration**

### **1. OpenAI API Key (MOST IMPORTANT)**
**For:** All AI agents (WhatsApp, Email, SMS, Web Chat)
- **Get it from:** https://platform.openai.com/account/api-keys
- **Cost:** ~$0.01-0.10 per 1K tokens
- **Setup:** Create account → Billing → API Keys
- **Usage:** Powers all AI responses and intent analysis

```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### **2. Twilio Account (WhatsApp Business + SMS)**
**For:** WhatsApp Business API and SMS messaging
- **Get it from:** https://www.twilio.com/console
- **Cost:** ~$0.005 per WhatsApp message, ~$0.0075 per SMS
- **Setup:** Sign up → Console → Account Info

```bash
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### **3. SendGrid (Email Service)**
**For:** Email support and marketing campaigns
- **Get it from:** https://app.sendgrid.com/settings/api_keys
- **Cost:** ~$0.0001 per email (free tier: 100 emails/day)
- **Setup:** Sign up → Settings → API Keys

```bash
SENDGRID_API_KEY=your_sendgrid_api_key
SENDGRID_FROM_EMAIL=your-verified-email@domain.com
```

### **4. Meta Ads API (Optional)**
**For:** Facebook/Instagram ads management
- **Get it from:** https://developers.facebook.com/
- **Cost:** Free (API calls)
- **Setup:** Create App → Settings → Basic

```bash
META_APP_ID=your_meta_app_id
META_APP_SECRET=your_meta_app_secret
META_ACCESS_TOKEN=your_meta_access_token
```

## **🚀 Quick Setup**

### **Option 1: Interactive Setup**
```bash
python setup_api_keys.py
```

### **Option 2: Manual Setup**
1. Create `.env` file in project root
2. Add your API keys
3. Restart the server

### **Option 3: Environment Variables**
```bash
export OPENAI_API_KEY="sk-your-key"
export TWILIO_ACCOUNT_SID="your-sid"
export TWILIO_AUTH_TOKEN="your-token"
# ... etc
```

## **💰 Estimated Monthly Costs**

| Service | Cost per Message | Monthly (1000 messages) |
|---------|------------------|-------------------------|
| OpenAI | $0.01-0.10 | $10-100 |
| WhatsApp | $0.005 | $5 |
| SMS | $0.0075 | $7.50 |
| Email | $0.0001 | $0.10 |
| **Total** | | **~$22-112** |

## **🔧 Platform-Specific Setup**

### **WhatsApp Business Setup**
1. Get Twilio account
2. Enable WhatsApp Business API
3. Verify business phone number
4. Set webhook URL: `https://your-domain.com/api/v1/channels/whatsapp/webhook`

### **Email Setup**
1. Get SendGrid account
2. Verify sender domain
3. Set webhook URL: `https://your-domain.com/api/v1/channels/email/webhook`

### **SMS Setup**
1. Use same Twilio account
2. Get SMS-enabled phone number
3. Set webhook URL: `https://your-domain.com/api/v1/channels/sms/webhook`

## **✅ Testing Your Setup**

After adding API keys, test each agent:

```bash
# Test Web Chat
curl -X POST http://localhost:8000/api/v1/channels/web-chat/message \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "test", "message": "Hello"}'

# Test Email
curl -X POST http://localhost:8000/api/v1/channels/email/webhook \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "test", "message": "Help me"}'

# Check Agent Status
curl http://localhost:8000/api/v1/conversation/agents/status
```

## **🔒 Security Notes**

1. **Never commit API keys** to version control
2. **Use environment variables** or `.env` files
3. **Rotate keys regularly**
4. **Monitor usage** to avoid unexpected charges
5. **Set up billing alerts** for each service

## **🚨 Troubleshooting**

### **OpenAI Errors**
- Check API key format (starts with `sk-`)
- Verify billing is set up
- Check rate limits

### **Twilio Errors**
- Verify Account SID and Auth Token
- Check phone number format (+1234567890)
- Ensure WhatsApp Business is enabled

### **SendGrid Errors**
- Verify sender email is verified
- Check API key permissions
- Ensure domain is authenticated

## **📞 Support Links**

- **OpenAI:** https://help.openai.com/
- **Twilio:** https://support.twilio.com/
- **SendGrid:** https://support.sendgrid.com/
- **Meta:** https://developers.facebook.com/support/ 