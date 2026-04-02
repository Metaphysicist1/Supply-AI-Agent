# app/graph/state.py - AI Agent State Management

from typing import Dict, List, Optional, TypedDict, Annotated
from langchain_core.messages import BaseMessage
import operator

class SupplyChainState(TypedDict):
    """State for the supply chain AI agent"""
    
    # Input parameters
    product_id: str
    analysis_type: str
    
    # Messages for conversation flow
    messages: Annotated[List[BaseMessage], operator.add]
    
    # Analysis results
    inventory_data: Optional[Dict] = None
    demand_forecast: Optional[Dict] = None
    supply_recommendations: Optional[Dict] = None
    risk_assessment: Optional[Dict] = None
    
    # Execution metadata
    execution_id: Optional[str] = None
    current_step: str = "start"
    retry_count: int = 0
    
    # Final output
    final_analysis: Optional[Dict] = None
    
    # Error handling
    error_message: Optional[str] = None
    status: str = "pending"  # pending, running, completed, failed