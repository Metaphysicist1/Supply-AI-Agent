# app/graph/builder.py - AI Agent Graph Builder

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langsmith import Client
from app.config import config
from app.graph.state import SupplyChainState
from app.nodes.inventory_node import create_inventory_node
from app.nodes.forecast_node import create_forecast_node
from app.nodes.review_node import create_review_node

logger = logging.getLogger(__name__)

class SupplyChainAgentBuilder:
    """Builder for the supply chain AI agent graph"""
    
    def __init__(self):
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Initialize LangSmith for observability
        if config.LANGSMITH_API_KEY:
            self.langsmith_client = Client(api_key=config.LANGSMITH_API_KEY)
            logger.info("LangSmith observability enabled")
        else:
            self.langsmith_client = None
            logger.warning("LangSmith not configured - observability limited")
    
    def should_continue_to_forecast(self, state: SupplyChainState) -> str:
        """Conditional edge: Continue to forecasting if inventory analysis successful"""
        if state.get("error_message"):
            return END
        if state.get("current_step") == "inventory_complete":
            return "forecast_demand"
        return END
    
    def should_continue_to_review(self, state: SupplyChainState) -> str:
        """Conditional edge: Continue to review if forecasting successful"""
        if state.get("error_message"):
            return END
        if state.get("current_step") == "forecast_complete":
            return "generate_recommendations"
        return END
    
    def should_end(self, state: SupplyChainState) -> str:
        """Conditional edge: End the workflow"""
        if state.get("error_message") or state.get("status") == "completed":
            return END
        return END
    
    def build_graph(self) -> StateGraph:
        """Build the complete supply chain agent graph"""
        
        # Create the graph
        workflow = StateGraph(SupplyChainState)
        
        # Create node functions
        inventory_node = create_inventory_node(config.GEMINI_API_KEY)
        forecast_node = create_forecast_node(config.GEMINI_API_KEY)
        review_node = create_review_node(config.GEMINI_API_KEY)
        
        # Add nodes to the graph
        workflow.add_node("analyze_inventory", inventory_node)
        workflow.add_node("forecast_demand", forecast_node)  
        workflow.add_node("generate_recommendations", review_node)
        
        # Set entry point
        workflow.set_entry_point("analyze_inventory")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "analyze_inventory",
            self.should_continue_to_forecast,
            {
                "forecast_demand": "forecast_demand",
                END: END
            }
        )
        
        workflow.add_conditional_edges(
            "forecast_demand", 
            self.should_continue_to_review,
            {
                "generate_recommendations": "generate_recommendations",
                END: END
            }
        )
        
        workflow.add_conditional_edges(
            "generate_recommendations",
            self.should_end,
            {
                END: END
            }
        )
        
        # Compile the graph
        app = workflow.compile()
        
        logger.info("Supply chain AI agent graph compiled successfully")
        return app

# Global builder instance
_builder = None

def get_agent_builder() -> SupplyChainAgentBuilder:
    """Get or create the global agent builder"""
    global _builder
    if _builder is None:
        _builder = SupplyChainAgentBuilder()
    return _builder

def build_graph() -> StateGraph:
    """Build and return the supply chain agent graph"""
    builder = get_agent_builder()
    return builder.build_graph()