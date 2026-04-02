# app/nodes/forecast_node.py - Demand Forecasting Agent

import logging
from typing import Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.graph.state import SupplyChainState
from app.data.demo_data import SAMPLE_DEMAND_FORECAST

logger = logging.getLogger(__name__)

class DemandForecastingNode:
    """AI-powered demand forecasting using Gemini"""
    
    def __init__(self, api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0.2,
            max_tokens=2048
        )
    
    async def forecast_demand(self, state: SupplyChainState) -> SupplyChainState:
        """Generate demand forecast with AI analysis"""
        
        logger.info(f"Starting demand forecasting for product: {state['product_id']}")
        
        try:
            # System prompt for demand forecasting
            system_prompt = """You are an expert data scientist specializing in supply chain demand forecasting.

Your task is to analyze historical data patterns and generate accurate demand forecasts.

Consider the following factors in your analysis:
1. Seasonal patterns and trends
2. Market conditions and economic factors  
3. Product lifecycle stage
4. Historical sales velocity
5. External events and holidays
6. Competitor analysis impact

Provide your forecast in JSON format:
{
    "forecast_periods": {
        "next_week": {"demand": "number", "confidence": "0.0-1.0"},
        "next_month": {"demand": "number", "confidence": "0.0-1.0"},
        "next_quarter": {"demand": "number", "confidence": "0.0-1.0"}
    },
    "trend_analysis": {
        "direction": "increasing|stable|decreasing",
        "strength": "weak|moderate|strong",
        "seasonality_detected": "boolean"
    },
    "risk_factors": [
        "list of factors that could affect forecast accuracy"
    ],
    "recommendations": [
        "actionable recommendations based on forecast"
    ]
}

Be conservative in confidence levels and explicit about uncertainties."""

            # Create messages with inventory context if available
            inventory_context = ""
            if state.get("inventory_data") and isinstance(state["inventory_data"], dict):
                inv_data = state["inventory_data"]
                if "detailed_data" in inv_data:
                    stock_info = inv_data["detailed_data"].get("current_stock_analysis", {})
                elif "current_stock_analysis" in inv_data:
                    stock_info = inv_data["current_stock_analysis"]
                else:
                    stock_info = {}
                
                if stock_info:
                    inventory_context = f"\nCurrent Inventory Context: {stock_info}"

            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"""
                Generate demand forecast for Product ID: {state['product_id']}
                Analysis Type: {state.get('analysis_type', 'comprehensive')}
                {inventory_context}
                
                Please provide detailed demand forecasting analysis with confidence intervals and risk factors.
                """)
            ]
            
            # Get AI forecast
            response = await self.llm.ainvoke(messages)
            
            # Use sample data with AI insights and create conversational response
            forecast_data = SAMPLE_DEMAND_FORECAST.copy()
            forecast_data["model_insights"]["ai_analysis"] = response.content[:400] + "..." if len(response.content) > 400 else response.content
            
            # Create conversational response
            conversational_response = {
                "message_type": "demand_forecast",
                "summary": f"Demand forecasting analysis complete for {state['product_id']}. Here's the outlook:",
                "key_predictions": [
                    f"📈 Next week demand: {forecast_data['forecast_periods']['next_week']['demand']} units ({int(forecast_data['forecast_periods']['next_week']['confidence']*100)}% confidence)",
                    f"📊 Next month demand: {forecast_data['forecast_periods']['next_month']['demand']} units ({int(forecast_data['forecast_periods']['next_month']['confidence']*100)}% confidence)",
                    f"📅 Next quarter demand: {forecast_data['forecast_periods']['next_quarter']['demand']} units ({int(forecast_data['forecast_periods']['next_quarter']['confidence']*100)}% confidence)",
                    f"🔮 Trend: {forecast_data['trend_analysis']['direction']} ({forecast_data['trend_analysis']['strength']} strength)"
                ],
                "risk_alerts": forecast_data['risk_factors'][:3],
                "action_items": forecast_data['recommendations'][:3],
                "next_analysis": [
                    "Should I generate supply recommendations now?",
                    "Would you like risk assessment details?",
                    "Do you want to see cost optimization opportunities?"
                ],
                "detailed_data": forecast_data
            }
            
            # Update state
            state["demand_forecast"] = conversational_response
            state["current_step"] = "forecast_complete"
            if "messages" not in state:
                state["messages"] = []
            state["messages"].append(response)
            
            logger.info(f"Demand forecasting completed for product: {state['product_id']}")
            return state
            
        except Exception as e:
            logger.error(f"Demand forecasting failed: {e}")
            state["error_message"] = f"Demand forecasting failed: {str(e)}"
            state["status"] = "failed"
            return state

def create_forecast_node(api_key: str):
    """Factory function to create demand forecasting node"""
    node = DemandForecastingNode(api_key)
    return node.forecast_demand