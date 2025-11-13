from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import json
import logging
from datetime import datetime, timedelta

# Import our modules
from ai_engine.gemini_client import GeminiClient
from ai_engine.financial_analyzer import FinancialAnalyzer
from data_processors.fi_mcp_client import FiMCPClient
from data_processors.data_processor import DataProcessor
from data_processors.dummy_provider import DummyProvider
from models.user import User
from models.financial_data import FinancialData
from utils.auth import get_current_user, create_access_token
from utils.config import Settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize settings
settings = Settings()

# Create FastAPI app
app = FastAPI(
    title="AI-Powered Personal Finance Assistant",
    description="An intelligent financial assistant powered by Google AI and Fi Money MCP",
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

# Initialize clients
gemini_client = GeminiClient(api_key=settings.GOOGLE_API_KEY, model_name=settings.GOOGLE_GEMINI_MODEL)
fi_mcp_client = FiMCPClient(server_url=settings.FI_MCP_SERVER_URL)
dummy_provider = DummyProvider(base_dir=settings.DUMMY_DATA_DIR)
financial_analyzer = FinancialAnalyzer(gemini_client)
data_processor = DataProcessor()

# Security
security = HTTPBearer()

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class FinancialInsightRequest(BaseModel):
    insight_type: str
    user_id: str

class FinancialDataResponse(BaseModel):
    status: str
    login_url: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None

class AnalyticsResponse(BaseModel):
    anomalies: Optional[List[Dict[str, Any]]] = None
    clusters: Optional[List[Dict[str, Any]]] = None
    credit_risk_score: Optional[float] = None
    error: Optional[str] = None

@app.get("/")
async def root():
    return {
        "message": "AI-Powered Personal Finance Assistant",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.get("/api/financial-data", response_model=FinancialDataResponse)
async def get_financial_data(user_id: Optional[str] = None, session_id: Optional[str] = None):
    try:
        uid = user_id or "test_user"
        # Force dummy-only: always serve from local test_data_dir for the phone number
        raw = await dummy_provider.get_user_financial_data(uid)
        processed = data_processor.process_financial_data(raw)
        return {"status": "ok", "data": processed, "session_id": None}
    except Exception as e:
        logger.error(f"Error in financial-data endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/mcp-session")
async def get_mcp_session():
    return {"session_id": fi_mcp_client.session_id}

@app.get("/api/analytics", response_model=AnalyticsResponse)
async def get_analytics(user_id: Optional[str] = None, session_id: Optional[str] = None):
    try:
        uid = user_id or "test_user"
        # Force dummy-only pipeline and pass processed data into ML analytics
        raw = await dummy_provider.get_user_financial_data(uid)
        processed = data_processor.process_financial_data(raw)
        return await financial_analyzer.ml_analytics(processed)
    except Exception as e:
        logger.error(f"Error in analytics endpoint: {e}")
        return {"error": str(e)}

@app.post("/api/chat")
async def chat_with_assistant(chat_request: ChatMessage):
    try:
        # Use provided user_id or default to test_user
        user_id = chat_request.user_id or "test_user"
        # Dev mode: do not require session; ignore session_id
        
        logger.info(f"Processing chat request for user: {user_id}")
        
        # Get user's financial data from configured source
        # Force dummy-only: always serve from local test_data_dir
        raw = await dummy_provider.get_user_financial_data(user_id)
        financial_data = data_processor.process_financial_data(raw)

        # Process the financial data (already processed, but ensure completeness for AI)
        processed_data = financial_data

        # Generate AI response using Gemini
        ai_response = await financial_analyzer.generate_financial_insight(
            user_message=chat_request.message,
            financial_data=processed_data
        )
        
        return {
            "response": ai_response,
            "user_id": user_id,
            "timestamp": datetime.utcnow(),
            "data_sources": ["fi_mcp", "gemini_ai"]
        }
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        # Return a fallback response instead of throwing an error
        return {
            "response": f"I'm sorry, I'm having trouble accessing your financial data right now. Please try again later. (Error: {str(e)})",
            "user_id": chat_request.user_id or "test_user",
            "timestamp": datetime.utcnow(),
            "data_sources": ["fallback"]
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
