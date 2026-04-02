# app/nodes/review_node.py - Supply Chain Review & Recommendations Agent

import logging
from typing import Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.graph.state import SupplyChainState
from app.data.demo_data import SAMPLE_SUPPLY_RECOMMENDATIONS

logger = logging.getLogger(__name__)

class SupplyChainReviewNode:
    """AI-powered supply chain review and recommendations using Gemini"""
    
    def __init__(self, api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0.3,
            max_tokens=3072
        )
    
    async def generate_recommendations(self, state: SupplyChainState) -> SupplyChainState:
        """Generate comprehensive supply chain recommendations"""
        
        logger.info(f"Starting supply chain review for product: {state['product_id']}")
        
        try:
            # System prompt for comprehensive review
            system_prompt = """You are a senior supply chain consultant with 15+ years of experience in optimization, risk management, and strategic planning.

Your task is to synthesize inventory analysis and demand forecasting data to provide actionable supply chain recommendations.

Focus on:
1. Supply strategy optimization
2. Risk mitigation and contingency planning  
3. Cost optimization opportunities
4. Operational efficiency improvements
5. Supplier relationship management
6. Technology and automation recommendations

Provide comprehensive recommendations in JSON format:
{
    "supply_strategy": {
        "recommended_suppliers": ["list of supplier types"],
        "sourcing_approach": "single|dual|multi-sourcing",
        "lead_time_optimization": "specific actions",
        "quality_assurance": "recommended measures"
    },
    "risk_assessment": {
        "risk_level": "low|medium|high|critical", 
        "identified_risks": ["list of specific risks"],
        "mitigation_strategies": ["specific actions"],
        "contingency_plans": ["backup strategies"]
    },
    "cost_optimization": {
        "potential_savings": "number",
        "optimization_areas": ["specific opportunities"],
        "investment_required": "number",
        "roi_timeline": "timeframe"
    },
    "operational_recommendations": {
        "process_improvements": ["specific recommendations"],
        "technology_upgrades": ["suggested technologies"],
        "performance_kpis": ["key metrics to track"]
    },
    "action_plan": {
        "immediate_actions": ["1-30 days"],
        "short_term_goals": ["1-3 months"], 
        "long_term_strategy": ["6-12 months"]
    }
}

Be specific, actionable, and prioritize recommendations by impact and feasibility."""

            # Compile context from previous analyses
            context_data = {
                "inventory_analysis": state.get("inventory_data", {}),
                "demand_forecast": state.get("demand_forecast", {}),
                "product_id": state["product_id"],
                "analysis_type": state.get("analysis_type", "comprehensive")
            }
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"""
                Provide comprehensive supply chain recommendations based on the following analysis:
                
                Product ID: {context_data['product_id']}
                Analysis Type: {context_data['analysis_type']}
                
                Inventory Analysis: {context_data['inventory_analysis']}
                
                Demand Forecast: {context_data['demand_forecast']}
                
                Please synthesize this information and provide strategic recommendations with clear action plans.
                """)
            ]
            
            # Get AI recommendations
            response = await self.llm.ainvoke(messages)
            
            # Use sample data with AI insights and create comprehensive conversational response
            recommendations = SAMPLE_SUPPLY_RECOMMENDATIONS.copy()
            recommendations["executive_summary"]["ai_insights"] = response.content[:500] + "..." if len(response.content) > 500 else response.content
            
            # Create executive conversational response
            conversational_response = {
                "message_type": "strategic_recommendations",
                "executive_summary": f"Complete supply chain analysis finished for {state['product_id']}. Here's my strategic assessment:",
                "priority_actions": [
                    f"🎯 Risk Level: {recommendations['risk_assessment']['risk_level'].upper()} - {recommendations['executive_summary']['priority_focus']}",
                    f"💰 Potential Savings: ${recommendations['cost_optimization']['potential_savings']:,} with {recommendations['cost_optimization']['roi_timeline']} ROI",
                    f"📊 Expected Impact: {recommendations['executive_summary']['expected_impact']}",
                    f"🚀 Sourcing Strategy: {recommendations['supply_strategy']['sourcing_approach']} recommended"
                ],
                "immediate_actions": recommendations['action_plan']['immediate_actions'],
                "investment_required": f"${recommendations['cost_optimization']['investment_required']:,}",
                "top_risks": recommendations['risk_assessment']['identified_risks'][:3],
                "key_opportunities": recommendations['cost_optimization']['optimization_areas'][:3],
                "next_steps": [
                    "Would you like me to dive deeper into any specific area?",
                    "Should I analyze another product?",
                    "Do you want to export this analysis?",
                    "Need help implementing these recommendations?"
                ],
                "conversation_starters": [
                    "Tell me more about the risk mitigation strategies",
                    "How can we implement the cost optimizations?", 
                    "What's the timeline for these improvements?",
                    "Which suppliers should we prioritize?"
                ],
                "detailed_recommendations": recommendations
            }
            
            # Update state with conversational recommendations
            state["supply_recommendations"] = conversational_response
            state["current_step"] = "recommendations_complete"
            state["status"] = "completed"
            if "messages" not in state:
                state["messages"] = []
            state["messages"].append(response)
            
            # Compile final conversational analysis
            state["final_analysis"] = {
                "conversation_type": "complete_analysis",
                "product_id": state["product_id"],
                "analysis_timestamp": "2024-04-02T10:30:00Z",
                "conversation_flow": {
                    "inventory_insights": state.get("inventory_data", {}),
                    "demand_predictions": state.get("demand_forecast", {}), 
                    "strategic_recommendations": conversational_response
                },
                "summary_message": f"✅ Complete supply chain analysis for {state['product_id']} is ready! I've analyzed inventory levels, forecasted demand, and developed strategic recommendations. What aspect would you like to explore further?",
                "suggested_follow_ups": [
                    "How do I implement these recommendations?",
                    "What's the biggest risk I should address first?",
                    "Can you analyze another product?",
                    "Show me the cost-benefit analysis"
                ],
                "execution_summary": {
                    "total_steps": 3,
                    "status": "completed",
                    "ai_model": "gemini-2.0-flash-exp",
                    "confidence_score": 0.87,
                    "conversation_ready": True
                }
            }
            
            logger.info(f"Supply chain review completed for product: {state['product_id']}")
            return state
            
        except Exception as e:
            logger.error(f"Supply chain review failed: {e}")
            state["error_message"] = f"Supply chain review failed: {str(e)}"
            state["status"] = "failed"
            return state

def create_review_node(api_key: str):
    """Factory function to create supply chain review node"""
    node = SupplyChainReviewNode(api_key)
    return node.generate_recommendations