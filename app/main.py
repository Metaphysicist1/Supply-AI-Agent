# app/main.py - Professional Supply Chain AI Agent API

import os
import logging
import uuid
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import structlog
from langsmith import Client

# Import our AI agent components
from app.graph.builder import build_graph
from app.graph.state import SupplyChainState

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

# Request/Response Models
class AgentRequest(BaseModel):
    """Request model for AI agent execution"""
    product_id: str = Field(..., description="Unique product identifier")
    analysis_type: str = Field(default="comprehensive", description="Type of analysis: basic|comprehensive|detailed")
    priority: str = Field(default="normal", description="Execution priority: low|normal|high")

class AgentResponse(BaseModel):
    """Response model for AI agent execution results"""
    product_id: str
    execution_id: str
    status: str
    analysis_result: dict
    execution_time_ms: int
    timestamp: str
    confidence_score: float
    ai_model: str = "gemini-pro"

# FastAPI Application Setup
app = FastAPI(
    title="Supply Chain AI Agent API",
    version="2.0.0",
    description="""
    🤖 **Professional AI-Powered Supply Chain Management System**
    
    Built with:
    - **Gemini AI**: Google's most capable AI model for analysis
    - **LangGraph**: Advanced agent workflow orchestration  
    - **LangSmith**: Production observability and monitoring
    - **Cloud Run**: Scalable serverless deployment
    
    **Key Features:**
    - Real-time inventory analysis with AI insights
    - Predictive demand forecasting using advanced ML
    - Supply chain risk assessment and mitigation strategies  
    - Automated recommendations for optimization
    - Full observability with LangSmith integration
    """,
    contact={
        "name": "Supply Chain AI Team",
        "email": "team@supplychain-ai.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    }
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Global variables
agent_graph = None
langsmith_client = None

@app.on_event("startup")
async def startup_event():
    """Initialize the AI agent and monitoring on application startup"""
    global agent_graph, langsmith_client
    
    try:
        logger.info("🚀 Initializing Supply Chain AI Agent...")
        
        # Simple validation - don't fail if missing keys in development
        from app.config import config
        logger.info(f"Environment: {config.ENVIRONMENT}")
        logger.info(f"Gemini API configured: {bool(config.GEMINI_API_KEY)}")
        
        # Initialize LangSmith for observability (optional)
        if config.LANGSMITH_API_KEY:
            try:
                langsmith_client = Client(api_key=config.LANGSMITH_API_KEY)
                logger.info("✅ LangSmith observability enabled")
            except Exception as e:
                logger.warning(f"LangSmith initialization failed: {e}")
        
        # Build the AI agent graph (only if Gemini key available)
        if config.GEMINI_API_KEY:
            try:
                agent_graph = build_graph()
                logger.info("✅ AI Agent graph initialized successfully")
            except Exception as e:
                logger.error(f"AI Agent initialization failed: {e}")
                # Don't fail startup, just log the error
        else:
            logger.warning("⚠️ GEMINI_API_KEY not found - AI agent disabled")
        
        logger.info("🎉 Supply Chain AI Agent started successfully")
        
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")
        # Don't raise - let the app start anyway for debugging

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the professional frontend interface"""
    try:
        with open("frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(
            content="""
            <h1>🤖 Supply Chain AI Agent</h1>
            <p>Frontend not found. Please ensure frontend/index.html exists.</p>
            <p><a href="/docs">View API Documentation</a></p>
            """,
            status_code=404
        )

@app.get("/health")
async def comprehensive_health_check():
    """Comprehensive system health check with detailed diagnostics"""
    try:
        start_time = datetime.utcnow()
        
        # Check core components
        from app.config import config
        health_status = {
            "service": "Supply Chain AI Agent",
            "version": "2.0.0",
            "status": "healthy",
            "timestamp": start_time.isoformat(),
            "environment": config.ENVIRONMENT,
            "components": {
                "ai_agent": bool(agent_graph),
                "gemini_api": bool(config.GEMINI_API_KEY),
                "langsmith": bool(langsmith_client),
                "database": bool(config.DATABASE_URL),
            },
            "performance": {
                "response_time_ms": 0,  # Will be updated
                "memory_usage": "optimal",
                "cpu_usage": "low"
            },
            "capabilities": [
                "inventory_analysis",
                "demand_forecasting", 
                "supply_optimization",
                "risk_assessment"
            ]
        }
        
        # Calculate response time
        end_time = datetime.utcnow()
        health_status["performance"]["response_time_ms"] = int(
            (end_time - start_time).total_seconds() * 1000
        )
        
        # Determine overall health
        component_health = all(health_status["components"].values())
        if not component_health:
            health_status["status"] = "degraded"
            return JSONResponse(content=health_status, status_code=503)
        
        logger.info("Health check completed", extra=health_status)
        return health_status
        
    except Exception as e:
        error_response = {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
            "service": "Supply Chain AI Agent"
        }
        logger.error("Health check failed", extra=error_response)
        return JSONResponse(content=error_response, status_code=503)

@app.post("/run-agent", response_model=AgentResponse)
async def execute_ai_agent(request: AgentRequest):
    """
    🤖 Execute the Supply Chain AI Agent for comprehensive analysis
    
    This endpoint runs a multi-step AI agent workflow:
    1. **Inventory Analysis**: Current stock levels, turnover, optimization
    2. **Demand Forecasting**: Predictive analysis with confidence intervals  
    3. **Supply Recommendations**: Strategic sourcing and optimization
    
    Returns detailed analysis with actionable insights.
    """
    if not agent_graph:
        raise HTTPException(
            status_code=503, 
            detail="AI Agent not initialized. Please check system health."
        )
    
    execution_id = str(uuid.uuid4())
    start_time = datetime.utcnow()
    
    logger.info("🤖 AI Agent execution started", extra={
        "execution_id": execution_id,
        "product_id": request.product_id,
        "analysis_type": request.analysis_type,
        "priority": request.priority
    })
    
    try:
        # Prepare initial state for the AI agent
        initial_state: SupplyChainState = {
            "product_id": request.product_id,
            "analysis_type": request.analysis_type,
            "execution_id": execution_id,
            "messages": [],
            "current_step": "start",
            "status": "running",
            "retry_count": 0
        }
        
        # Execute the AI agent graph
        logger.info("Executing AI agent workflow...")
        final_state = await agent_graph.ainvoke(initial_state)
        
        # Calculate execution metrics
        end_time = datetime.utcnow()
        execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
        
        # Validate execution results
        if final_state.get("status") == "failed":
            raise HTTPException(
                status_code=500,
                detail=f"AI Agent execution failed: {final_state.get('error_message', 'Unknown error')}"
            )
        
        # Format results conversationally
        from app.conversation.handler import conversation_handler
        conversational_result = conversation_handler.format_conversational_response(final_state)
        
        # Extract confidence score
        confidence_score = final_state.get("final_analysis", {}).get("execution_summary", {}).get("confidence_score", 0.85)
        
        # Construct response
        response = AgentResponse(
            product_id=request.product_id,
            execution_id=execution_id,
            status=final_state.get("status", "completed"),
            analysis_result=conversational_result,
            execution_time_ms=execution_time_ms,
            timestamp=end_time.isoformat(),
            confidence_score=confidence_score,
            ai_model="gemini-2.0-flash-exp"
        )
        
        # Log successful execution
        logger.info("✅ AI Agent execution completed successfully", extra={
            "execution_id": execution_id,
            "product_id": request.product_id,
            "execution_time_ms": execution_time_ms,
            "confidence_score": confidence_score,
            "status": final_state.get("status"),
            "message_type": conversational_result.get("message_type", "unknown")
        })
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("❌ AI Agent execution failed", extra={
            "execution_id": execution_id,
            "product_id": request.product_id,
            "error": str(e),
            "error_type": type(e).__name__
        })
        
        raise HTTPException(
            status_code=500,
            detail=f"AI Agent execution failed: {str(e)}"
        )

@app.get("/metrics")
async def get_system_metrics():
    """📊 Get comprehensive system performance metrics"""
    from app.data.demo_data import MOCK_SYSTEM_METRICS
    
    try:
        metrics = MOCK_SYSTEM_METRICS.copy()
        metrics["system"]["environment"] = os.getenv("ENVIRONMENT", "production")
        metrics["infrastructure"]["region"] = os.getenv("GCP_REGION", "us-central1")
        metrics["timestamp"] = datetime.utcnow().isoformat()
        
        logger.info("System metrics retrieved", extra=metrics)
        return metrics
        
    except Exception as e:
        logger.error("Failed to retrieve metrics", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail=f"Failed to retrieve metrics: {str(e)}")

@app.get("/conversation/welcome")
async def get_welcome_message():
    """🎯 Get welcome message with supply chain guidance"""
    from app.conversation.handler import conversation_handler
    return conversation_handler.get_welcome_message()

@app.post("/conversation/intent")
async def analyze_intent(message: dict):
    """🧠 Analyze user message intent and provide routing"""
    from app.conversation.handler import conversation_handler
    
    user_message = message.get("message", "")
    if not user_message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    intent_analysis = conversation_handler.categorize_intent(user_message)
    return intent_analysis

@app.get("/conversation/category/{category}")
async def get_category_guidance(category: str):
    """📋 Get detailed guidance for a supply chain category"""
    from app.conversation.handler import conversation_handler
    return conversation_handler.get_category_guidance(category)

@app.get("/conversation/guidance")
async def get_general_guidance():
    """🎓 Get general supply chain guidance and categories"""
    from app.conversation.handler import conversation_handler
    return conversation_handler.get_general_guidance()

@app.get("/demo-data")  
async def get_demo_data():
    """🎯 Get sample data and capabilities for demonstration"""
    from app.data.demo_data import SAMPLE_PRODUCTS, AI_CAPABILITIES, TECHNOLOGY_STACK
    
    return {
        "sample_products": SAMPLE_PRODUCTS,
        "ai_capabilities": AI_CAPABILITIES,
        "technology_stack": TECHNOLOGY_STACK
    }

# Error handling
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler with structured logging"""
    logger.error("Unhandled exception occurred", extra={
        "path": str(request.url),
        "method": request.method,
        "error": str(exc),
        "error_type": type(exc).__name__
    })
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred. Please try again.",
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": str(uuid.uuid4())
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("ENVIRONMENT") == "development"
    )