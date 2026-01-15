"""
FastAPI Application for EliseAI SDR Chatbot

Provides the REST API endpoints for the chat interface.
"""

import os
import logging
from typing import List, Optional
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Body, APIRouter, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("eliseai.api")

# Import agent components
from agent.sdr_agent import SDRChatbot, initialize_agent
from tools.retrieval import initialize_vectorstore

# Global chatbot instance
chatbot: Optional[SDRChatbot] = None


# Request/Response Models
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    response: str


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, cleanup on shutdown."""
    global chatbot
    
    print("=" * 50)
    print("Initializing EliseAI SDR Chatbot...")
    print("=" * 50)
    
    # Initialize vectorstore (will load from disk if exists)
    print("\n[1/2] Loading knowledge base...")
    initialize_vectorstore(force_rebuild=False)
    
    # Initialize chatbot
    print("\n[2/2] Creating SDR agent...")
    chatbot = SDRChatbot(verbose=False)
    
    print("\n" + "=" * 50)
    print("EliseAI SDR Chatbot ready!")
    print("=" * 50 + "\n")
    
    yield
    
    # Cleanup on shutdown
    print("Shutting down EliseAI SDR Chatbot...")


# Create FastAPI app with lifespan
app = FastAPI(
    title="EliseAI SDR Chatbot API",
    description="AI-powered Sales Development Representative chatbot for EliseAI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Router
api_router = APIRouter(prefix="/api")


@api_router.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "EliseAI SDR Chatbot",
        "version": "1.0.0"
    }


@api_router.get("/health")
def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "chatbot_initialized": chatbot is not None
    }


@api_router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Chat with the SDR agent.
    
    Args:
        request: ChatRequest with message and optional history
    
    Returns:
        ChatResponse with the agent's response
    """
    global chatbot
    
    # Log incoming request
    logger.info("=" * 70)
    logger.info("📨 INCOMING CHAT REQUEST")
    logger.info(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"💬 User Message: \"{request.message}\"")
    logger.info(f"📜 History Length: {len(request.history)} messages")
    if request.history:
        logger.info("   Recent history:")
        for msg in request.history[-4:]:  # Show last 4 messages
            role_icon = "👤" if msg.role == "user" else "🤖"
            logger.info(f"   {role_icon} {msg.role}: {msg.content[:50]}...")
    logger.info("-" * 70)
    
    if chatbot is None:
        logger.error("❌ Chatbot not initialized!")
        raise HTTPException(
            status_code=503,
            detail="Chatbot not initialized. Please try again later."
        )
    
    try:
        # Convert history to the format expected by the chatbot
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]
        
        logger.info("🧠 Invoking SDR Agent...")
        
        # Get response from chatbot (stateless mode with provided history)
        response = chatbot.chat_with_history(
            user_message=request.message,
            history=history
        )
        
        # Log response
        logger.info("-" * 70)
        logger.info("📤 AGENT RESPONSE")
        logger.info(f"📝 Response Length: {len(response)} characters")
        logger.info(f"💬 Preview: {response[:150]}...")
        logger.info("=" * 70)
        
        return ChatResponse(response=response)
    
    except Exception as e:
        logger.error(f"❌ Error in chat endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )


# Include router
app.include_router(api_router)


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
