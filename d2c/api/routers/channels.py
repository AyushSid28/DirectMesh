from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from d2c.data.models.base import get_session
from d2c.core.conversation.manager import ConversationManager
from d2c.core.ai.agent_manager import AgentManager
from d2c.channels.whatsapp.handler import WhatsAppHandler
from d2c.data.simple_vector_store import SimpleVectorStore
from d2c.data.document_processor import DocumentProcessor
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

router = APIRouter()

# Initialize agent manager and conversation manager
openai_api_key = os.getenv("OPENAI_API_KEY", "")
if not openai_api_key:
    print("⚠️ Warning: OPENAI_API_KEY not found in environment variables")
    # Fallback to the key from our config
    openai_api_key = "YOUR_OPENAI_API_KEY_HERE"

agent_manager = AgentManager(openai_api_key)
conversation_manager = ConversationManager(agent_manager)
whatsapp_handler = WhatsAppHandler(
    os.getenv("TWILIO_ACCOUNT_SID", ""),
    os.getenv("TWILIO_AUTH_TOKEN", ""),
    os.getenv("TWILIO_PHONE_NUMBER", "")
)

@router.post("/whatsapp/webhook")
async def whatsapp_webhook(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    """Handle WhatsApp webhook events"""
    try:
        # Get form data from Twilio webhook
        form_data = await request.form()
        payload = dict(form_data)
        
        # Validate webhook signature
        signature = request.headers.get("X-Twilio-Signature", "")
        url = str(request.url)
        
        if not whatsapp_handler.validate_webhook(signature, url, payload):
            raise HTTPException(status_code=403, detail="Invalid signature")
        
        # Handle incoming message
        result = await whatsapp_handler.handle_incoming_message(payload)
        
        if result["status"] == "success":
            # Process message through conversation manager
            message_data = result["data"]
            response = await conversation_manager.process_message(
                session,
                message_data["customer_id"],
                message_data["channel"],
                message_data["message"],
                message_data
            )
            
            # Send response back to WhatsApp
            if response["status"] == "success":
                await whatsapp_handler.send_message(
                    message_data["customer_id"],
                    response["response"]
                )
            
            return response
        else:
            raise HTTPException(status_code=400, detail=result["message"])
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/email/webhook")
async def email_webhook(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Handle email webhook events"""
    try:
        # Process email through conversation manager
        response = await conversation_manager.process_message(
            session,
            payload.get("customer_id", "unknown"),
            "email",
            payload.get("message", ""),
            payload
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sms/webhook")
async def sms_webhook(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Handle SMS webhook events"""
    try:
        # Process SMS through conversation manager
        response = await conversation_manager.process_message(
            session,
            payload.get("customer_id", "unknown"),
            "sms",
            payload.get("message", ""),
            payload
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/web-chat/message")
async def web_chat_message(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Handle web chat messages"""
    try:
        # Process message through conversation manager
        response = await conversation_manager.process_message(
            session,
            payload["customer_id"],
            "web_chat",
            payload["message"],
            payload
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/supported")
async def get_supported_agents():
    """Get list of supported AI agents"""
    return {
        "supported_channels": agent_manager.get_supported_channels(),
        "total_agents": len(agent_manager.get_supported_channels())
    }

@router.get("/web-chat/interface", response_class=HTMLResponse)
async def web_chat_interface():
    """Serve the web chat interface"""
    try:
        with open("d2c/channels/web_chat/chat_interface.html", "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Web Chat Interface Not Found</h1>", status_code=404)

@router.get("/customer-dashboard", response_class=HTMLResponse)
async def customer_dashboard():
    """Serve the customer segmentation dashboard"""
    try:
        with open("d2c/channels/web_chat/customer_dashboard.html", "r") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Customer Dashboard Not Found</h1>", status_code=404)

# Individual Agent Endpoints
@router.post("/agents/whatsapp")
async def whatsapp_agent_endpoint(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Direct WhatsApp agent endpoint"""
    try:
        message = payload.get("message", "")
        customer_id = payload.get("customer_id", "test_user")
        context = {
            "customer_id": customer_id,
            "channel": "whatsapp",
            "conversation_history": []
        }
        
        result = await agent_manager.process_message("whatsapp", message, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/email")
async def email_agent_endpoint(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Direct Email agent endpoint"""
    try:
        message = payload.get("message", "")
        customer_id = payload.get("customer_id", "test_user")
        context = {
            "customer_id": customer_id,
            "channel": "email",
            "conversation_history": []
        }
        
        result = await agent_manager.process_message("email", message, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/sms")
async def sms_agent_endpoint(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Direct SMS agent endpoint"""
    try:
        message = payload.get("message", "")
        customer_id = payload.get("customer_id", "test_user")
        context = {
            "customer_id": customer_id,
            "channel": "sms",
            "conversation_history": []
        }
        
        result = await agent_manager.process_message("sms", message, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/web-chat")
async def web_chat_agent_endpoint(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Direct Web Chat agent endpoint"""
    try:
        message = payload.get("message", "")
        customer_id = payload.get("customer_id", "test_user")
        context = {
            "customer_id": customer_id,
            "channel": "web_chat",
            "conversation_history": []
        }
        
        result = await agent_manager.process_message("web_chat", message, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/test-conversation")
async def test_conversation_endpoint(
    payload: Dict[str, Any],
    session: AsyncSession = Depends(get_session)
):
    """Test conversation with context awareness"""
    try:
        message = payload.get("message", "")
        customer_id = payload.get("customer_id", "test_user")
        channel = payload.get("channel", "web_chat")
        conversation_history = payload.get("conversation_history", [])
        
        context = {
            "customer_id": customer_id,
            "channel": channel,
            "conversation_history": conversation_history
        }
        
        result = await agent_manager.process_message(channel, message, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Document Ingestion Endpoints
vector_store = SimpleVectorStore("./d2c_documents.sqlite")
doc_processor = DocumentProcessor(vector_store)

@router.post("/documents/ingest")
async def ingest_document(
    file: UploadFile = File(...),
    category: str = "document"
):
    """Ingest a document (PDF, CSV, TXT, JSON) into the vector database"""
    try:
        # Save uploaded file temporarily
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process the document
        success = doc_processor.ingest_document(temp_path, category)
        
        # Clean up temp file
        os.remove(temp_path)
        
        if success:
            return {
                "status": "success",
                "message": f"Document {file.filename} ingested successfully",
                "filename": file.filename,
                "category": category
            }
        else:
            raise HTTPException(status_code=400, detail=f"Failed to ingest document {file.filename}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/documents/search")
async def search_documents(
    payload: Dict[str, Any]
):
    """Search through ingested documents"""
    try:
        query = payload.get("query", "")
        n_results = payload.get("n_results", 5)
        
        results = doc_processor.search_documents(query, n_results)
        
        return {
            "status": "success",
            "query": query,
            "results": results,
            "total_found": len(results)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/stats")
async def get_document_stats():
    """Get statistics about ingested documents"""
    try:
        stats = doc_processor.get_document_stats()
        return {
            "status": "success",
            "stats": stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/documents/ingest-directory")
async def ingest_directory(
    payload: Dict[str, Any]
):
    """Ingest all supported documents from a directory"""
    try:
        directory_path = payload.get("directory_path", "")
        category = payload.get("category", "document")
        
        if not directory_path:
            raise HTTPException(status_code=400, detail="directory_path is required")
        
        results = doc_processor.ingest_directory(directory_path, category)
        
        return {
            "status": "success",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 