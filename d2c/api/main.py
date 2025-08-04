from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app
app = FastAPI(
    title="D2C Platform",
    description="AI-powered Omnichannel D2C Platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "d2c-platform",
        "version": "1.0.0"
    }

# Import and include routers
from d2c.api.routers import channels, conversation, analytics, customers
app.include_router(channels.router, prefix="/api/v1/channels", tags=["channels"])
app.include_router(conversation.router, prefix="/api/v1/conversation", tags=["conversation"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(customers.router, prefix="/api/v1/customers", tags=["customers"]) 