#!/usr/bin/env python3
"""
D2C Platform API Keys Configuration
This file contains your API keys for easy setup.
"""

import os
import secrets

# Your API Keys (from user input)
API_KEYS = {
    # OpenAI API Key (Required for AI)
    "OPENAI_API_KEY": "YOUR_OPENAI_API_KEY_HERE",
    
    # Twilio (WhatsApp + SMS)
    "TWILIO_ACCOUNT_SID": "YOUR_TWILIO_ACCOUNT_SID_HERE",
    "TWILIO_AUTH_TOKEN": "YOUR_TWILIO_AUTH_TOKEN_HERE",
    "TWILIO_PHONE_NUMBER": "YOUR_TWILIO_PHONE_NUMBER_HERE",  # SMS number
    "TWILIO_WHATSAPP_NUMBER": "YOUR_TWILIO_WHATSAPP_NUMBER_HERE",  # WhatsApp Sandbox
    
    # SendGrid (Email)
    "SENDGRID_API_KEY": "YOUR_SENDGRID_API_KEY_HERE",
    "SENDGRID_FROM_EMAIL": "YOUR_SENDGRID_FROM_EMAIL_HERE",
    
    # Security (Auto-generated)
    "JWT_SECRET_KEY": secrets.token_urlsafe(32),
    "JWT_ALGORITHM": "HS256",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
}

def setup_environment():
    """Set up environment variables from API keys"""
    for key, value in API_KEYS.items():
        os.environ[key] = value
        print(f"✅ Set {key}")

def create_env_file():
    """Create .env file with API keys"""
    env_content = """# D2C Platform Environment Variables
# Generated from api_keys_config.py

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Database URLs
DATABASE_URL=sqlite+aiosqlite:///./d2c.db
REDIS_URL=redis://localhost:6379
MONGODB_URL=mongodb://localhost:27017/d2c

# AI/ML
OPENAI_API_KEY={openai_key}

# Channel Integration Keys
# WhatsApp (Twilio)
TWILIO_ACCOUNT_SID={twilio_sid}
TWILIO_AUTH_TOKEN={twilio_token}
TWILIO_PHONE_NUMBER={twilio_phone}

# Email (SendGrid)
SENDGRID_API_KEY={sendgrid_key}
SENDGRID_FROM_EMAIL={sendgrid_email}

# Meta Ads
META_APP_ID=your_meta_app_id
META_APP_SECRET=your_meta_app_secret
META_ACCESS_TOKEN=your_meta_access_token

# Security
JWT_SECRET_KEY={jwt_secret}
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30



# Feature Flags
ENABLE_HUMAN_HANDOFF=True
ENABLE_MULTILINGUAL=True
ENABLE_SENTIMENT_ANALYSIS=True
""".format(
        openai_key=API_KEYS["OPENAI_API_KEY"],
        twilio_sid=API_KEYS["TWILIO_ACCOUNT_SID"],
        twilio_token=API_KEYS["TWILIO_AUTH_TOKEN"],
        twilio_phone=API_KEYS["TWILIO_PHONE_NUMBER"],
        sendgrid_key=API_KEYS["SENDGRID_API_KEY"],
        sendgrid_email=API_KEYS["SENDGRID_FROM_EMAIL"],
        jwt_secret=API_KEYS["JWT_SECRET_KEY"]
    )
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ Created .env file with your API keys")
        print("📁 File location: .env")
    except Exception as e:
        print(f"❌ Could not create .env file: {e}")
        print("📝 Please create .env file manually with the content above")

def print_setup_instructions():
    """Print setup instructions"""
    print("\n" + "=" * 60)
    print("🔑 D2C Platform API Keys Setup")
    print("=" * 60)
    
    print("\n✅ Configured API Keys:")
    print(f"   • OpenAI API Key: {API_KEYS['OPENAI_API_KEY'][:20]}...")
    print(f"   • Twilio Auth Token: {API_KEYS['TWILIO_AUTH_TOKEN']}")
    print(f"   • Twilio Phone: {API_KEYS['TWILIO_PHONE_NUMBER']}")
    print(f"   • SendGrid API Key: {API_KEYS['SENDGRID_API_KEY']}")
    print(f"   • SendGrid Email: {API_KEYS['SENDGRID_FROM_EMAIL']}")
    
    print("\n⚠️  Missing Information:")
    print("   • Twilio Account SID (get from https://www.twilio.com/console)")
    
    print("\n🚀 Next Steps:")
    print("1. Get your Twilio Account SID from the Twilio console")
    print("2. Update the TWILIO_ACCOUNT_SID in this file")
    print("3. Run: python api_keys_config.py")
    print("4. Start the server: python -m uvicorn d2c.api.main:app --reload")

if __name__ == "__main__":
    print_setup_instructions()
    
    # Check if Twilio Account SID is missing
    if API_KEYS["TWILIO_ACCOUNT_SID"] == "YOUR_TWILIO_ACCOUNT_SID_HERE":
        print("\n❌ Please get your Twilio Account SID and update this file")
        print("   Visit: https://www.twilio.com/console")
    else:
        print("\n🎉 All API keys are configured!")
        create_env_file()
        setup_environment()
        print("\n✅ Environment is ready to use!") 