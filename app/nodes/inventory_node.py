# app/nodes/inventory_node.py - Inventory Analysis Agent

import logging
from typing import Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.graph.state import SupplyChainState
from app.data.demo_data import SAMPLE_INVENTORY_ANALYSIS

logger = logging.getLogger(__name__)

class InventoryAnalysisNode:
    """AI-powered inventory analysis using Gemini"""
    
    def __init__(self, api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0.1,
            max_tokens=2048
        )
    
    async def analyze_inventory(self, state: SupplyChainState) -> SupplyChainState:
        """Analyze current inventory status with AI"""
        
        logger.info(f"Starting inventory analysis for product: {state['product_id']}")
        
        try:
            # System prompt for inventory analysis
            system_prompt = """You are an expert supply chain analyst specializing in inventory management.

Your task is to analyze inventory data and provide actionable insights.

Given a product ID, analyze the following aspects:
1. Current stock levels and turnover rates
2. Safety stock requirements
3. Inventory optimization opportunities  
4. Seasonal patterns and trends
5. Cost implications

Provide your analysis in JSON format with the following structure:
{
    "current_stock_analysis": {
        "stock_level": "number",
        "turnover_rate": "number", 
        "days_of_supply": "number",
        "status": "healthy|low|critical|overstocked"
    },
    "safety_stock_recommendation": {
        "recommended_level": "number",
        "current_level": "number", 
        "adjustment_needed": "increase|decrease|maintain"
    },
    "optimization_opportunities": [
        "list of specific recommendations"
    ],
    "cost_analysis": {
        "holding_cost_annual": "number",
        "stockout_risk": "low|medium|high",
        "potential_savings": "number"
    }
}

Be specific and provide numerical recommendations where possible."""

            # Create messages
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"""
                Analyze inventory for Product ID: {state['product_id']}
                Analysis Type: {state.get('analysis_type', 'comprehensive')}
                
                Please provide detailed inventory analysis including stock levels, safety stock recommendations, and optimization opportunities.
                """)
            ]
            
            # Get AI analysis
            response = await self.llm.ainvoke(messages)
            
            # Use sample data with AI insights and format as conversational response
            inventory_analysis = SAMPLE_INVENTORY_ANALYSIS.copy()
            inventory_analysis["ai_insights"] = response.content[:500] + "..." if len(response.content) > 500 else response.content
            
            # Create conversational response
            conversational_response = {
                "message_type": "inventory_analysis",
                "summary": f"I've completed the inventory analysis for {state['product_id']}. Here's what I found:",
                "key_findings": [
                    f"📊 Current stock level: {inventory_analysis['current_stock_analysis']['stock_level']} units ({inventory_analysis['current_stock_analysis']['status']})",
                    f"🔄 Inventory turnover: {inventory_analysis['current_stock_analysis']['turnover_rate']}x annually",
                    f"📅 Days of supply remaining: {inventory_analysis['current_stock_analysis']['days_of_supply']} days",
                    f"⚠️ Safety stock needs: {inventory_analysis['safety_stock_recommendation']['adjustment_needed']} by {inventory_analysis['safety_stock_recommendation']['recommended_level'] - inventory_analysis['safety_stock_recommendation']['current_level']} units"
                ],
                "recommendations": inventory_analysis['optimization_opportunities'][:3],
                "next_steps": [
                    "Would you like me to analyze demand forecasting next?",
                    "Should I assess supply chain risks?", 
                    "Do you want cost optimization recommendations?"
                ],
                "detailed_data": inventory_analysis
            }
            
            # Update state
            state["inventory_data"] = conversational_response
            state["current_step"] = "inventory_complete"
            if "messages" not in state:
                state["messages"] = []
            state["messages"].append(response)
            
            logger.info(f"Inventory analysis completed for product: {state['product_id']}")
            return state
            
        except Exception as e:
            logger.error(f"Inventory analysis failed: {e}")
            state["error_message"] = f"Inventory analysis failed: {str(e)}"
            state["status"] = "failed"
            return state

def create_inventory_node(api_key: str):
    """Factory function to create inventory analysis node"""
    node = InventoryAnalysisNode(api_key)
    return node.analyze_inventory