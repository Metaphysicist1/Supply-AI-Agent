# app/conversation/handler.py - Intelligent Conversation Handler

import logging
from typing import Dict, Any, List
from app.data.demo_data import SAMPLE_PRODUCTS, AI_CAPABILITIES, TECHNOLOGY_STACK

logger = logging.getLogger(__name__)

class ConversationHandler:
    """Handles conversational interactions and intelligent routing"""
    
    def __init__(self):
        self.supply_chain_categories = {
            "inventory": {
                "description": "Inventory Management & Optimization",
                "capabilities": [
                    "Current stock level analysis",
                    "Safety stock calculations", 
                    "Turnover rate optimization",
                    "Carrying cost reduction",
                    "ABC analysis implementation"
                ],
                "sample_questions": [
                    "How much inventory should I keep?",
                    "Is my stock level healthy?",
                    "How can I reduce carrying costs?"
                ]
            },
            "demand": {
                "description": "Demand Forecasting & Planning", 
                "capabilities": [
                    "ML-powered demand prediction",
                    "Seasonal pattern recognition",
                    "Market trend analysis",
                    "Confidence interval calculation",
                    "Risk factor identification"
                ],
                "sample_questions": [
                    "What will demand be next month?",
                    "Are there seasonal patterns?",
                    "How accurate are your predictions?"
                ]
            },
            "supply": {
                "description": "Supply Chain Strategy & Sourcing",
                "capabilities": [
                    "Supplier evaluation & selection",
                    "Lead time optimization", 
                    "Multi-sourcing strategies",
                    "Contract negotiation support",
                    "Quality assurance planning"
                ],
                "sample_questions": [
                    "Which suppliers should I use?",
                    "How can I reduce lead times?", 
                    "Should I use multiple suppliers?"
                ]
            },
            "risk": {
                "description": "Risk Assessment & Mitigation",
                "capabilities": [
                    "Supply chain risk identification",
                    "Scenario planning & modeling",
                    "Contingency plan development", 
                    "Disruption impact analysis",
                    "Mitigation strategy design"
                ],
                "sample_questions": [
                    "What are my biggest risks?",
                    "How do I prepare for disruptions?",
                    "What if my supplier fails?"
                ]
            },
            "cost": {
                "description": "Cost Optimization & Analysis",
                "capabilities": [
                    "Total cost of ownership analysis",
                    "Cost reduction opportunity identification",
                    "ROI calculations",
                    "Budget planning support", 
                    "Value engineering recommendations"
                ],
                "sample_questions": [
                    "How can I reduce costs?",
                    "What's my ROI on improvements?",
                    "Where should I invest first?"
                ]
            }
        }
    
    def get_welcome_message(self) -> Dict[str, Any]:
        """Generate welcome message with guidance"""
        welcome_text = """👋 **Welcome to Supply Chain AI Agent**
        
I'm powered by Gemini 2.0 and specialize in supply chain optimization. Here's how I can help:

🔧 **MY SPECIALTIES**
─────────────────────
📦 **Inventory Management** - Stock optimization, safety levels, turnover analysis
📈 **Demand Forecasting** - ML predictions, seasonal patterns, market trends
🎯 **Supply Strategy** - Sourcing, supplier evaluation, lead time optimization
⚠️ **Risk Assessment** - Disruption planning, scenario modeling, mitigation
💰 **Cost Optimization** - ROI analysis, savings opportunities, budget planning

🚀 **QUICK START**
──────────────
• **Analyze a product:** "Analyze inventory for SKU-12345"
• **Get guidance:** "Help me with demand forecasting"
• **Check status:** "System health" or "Show metrics"
• **Explore categories:** "Tell me about supply chain risks"

💬 **TRY ASKING:**
─────────────
• "What's my inventory turnover looking like?"
• "How can I reduce supply chain costs?"
• "What are the biggest risks to my operations?"
• "Show me next quarter's demand forecast"

Just tell me what you'd like to explore! 🎯"""
        
        return {
            "message_type": "structured_welcome",
            "formatted_message": welcome_text,
            "is_structured": True
        }
    
    def categorize_intent(self, user_message: str) -> Dict[str, Any]:
        """Categorize user intent and provide appropriate routing"""
        message_lower = user_message.lower()
        
        # Check for product ID patterns
        product_patterns = ['sku', 'product', 'item', 'analyze']
        has_product = any(pattern in message_lower for pattern in product_patterns)
        
        # Check for category-specific keywords
        category_matches = {}
        for category, details in self.supply_chain_categories.items():
            keywords = [category, details['description'].lower()] + \
                      [cap.lower() for cap in details['capabilities']]
            
            matches = sum(1 for keyword in keywords if keyword in message_lower)
            if matches > 0:
                category_matches[category] = matches
        
        # Determine primary intent
        if category_matches:
            primary_category = max(category_matches.items(), key=lambda x: x[1])[0]
        else:
            primary_category = "general"
        
        return {
            "intent": "product_analysis" if has_product else "category_inquiry",
            "primary_category": primary_category,
            "has_product_reference": has_product,
            "confidence": max(category_matches.values()) / 3 if category_matches else 0.5,
            "suggested_actions": self._get_suggested_actions(primary_category, has_product)
        }
    
    def _get_suggested_actions(self, category: str, has_product: bool) -> List[str]:
        """Get suggested follow-up actions"""
        if has_product:
            return [
                f"Run comprehensive {category} analysis",
                f"Focus on {category} optimization only",
                "Analyze all supply chain aspects",
                "Compare with similar products"
            ]
        else:
            if category in self.supply_chain_categories:
                return self.supply_chain_categories[category]["sample_questions"]
            return [
                "Tell me about a specific product",
                "Explore supply chain categories",
                "View system capabilities",
                "See sample analysis"
            ]
    
    def get_category_guidance(self, category: str) -> Dict[str, Any]:
        """Get detailed guidance for a specific category"""
        if category not in self.supply_chain_categories:
            return self.get_general_guidance()
        
        cat_info = self.supply_chain_categories[category]
        
        guidance_text = f"""🎯 **{cat_info['description'].upper()}**

📋 **WHAT I CAN DO FOR YOU**
──────────────────────────
"""
        
        for capability in cat_info['capabilities']:
            guidance_text += f"• {capability}\n"
        
        guidance_text += f"""
💬 **SAMPLE QUESTIONS**
────────────────────
"""
        
        for question in cat_info['sample_questions']:
            guidance_text += f'❓ "{question}"\n'
        
        guidance_text += f"""
🚀 **GET STARTED**
────────────────
1. **Ask specific questions** about {category} challenges
2. **Share product details** for personalized analysis  
3. **Request best practices** and optimization strategies
4. **Explore real examples** and case studies

**Ready to dive deeper into {category}?** Just ask me anything! 💪"""
        
        return {
            "message_type": "structured_guidance",
            "formatted_message": guidance_text,
            "is_structured": True,
            "category": category
        }
    
    def get_general_guidance(self) -> Dict[str, Any]:
        """Get general supply chain guidance"""
        guidance_text = """📊 **SUPPLY CHAIN MANAGEMENT GUIDE**

🎯 **MY EXPERTISE AREAS**
─────────────────────────
"""
        
        for name, details in self.supply_chain_categories.items():
            guidance_text += f"""
🔸 **{details['description']}**
"""
            for benefit in details['key_benefits']:
                guidance_text += f"   • {benefit}\n"
        
        guidance_text += """
🚀 **HOW TO GET STARTED**
───────────────────────
**1. Tell me about your product**
   Share a SKU, product name, or category you want to analyze

**2. Choose your focus area** 
   Pick what's most important: costs, risks, inventory, forecasting

**3. Get actionable insights**
   I'll analyze and provide specific recommendations

**4. Implement with guidance**
   Follow my step-by-step implementation suggestions

💼 **REAL-WORLD SCENARIOS**
─────────────────────────
🏭 **Manufacturing:** "Analyze inventory for Widget-A production line"
🛒 **Retail:** "What's the demand forecast for our bestsellers?"
📦 **Logistics:** "How can we reduce shipping costs by 15%?"
⚠️ **Risk Management:** "What if our main supplier has issues?"

**What area interests you most? Let's dive in! 🎯**"""
        
        return {
            "message_type": "structured_guidance",
            "formatted_message": guidance_text,
            "is_structured": True
        }
    
    def format_conversational_response(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Format analysis results into conversational responses"""
        
        if not analysis_result or "final_analysis" not in analysis_result:
            return {
                "message_type": "error",
                "message": "I encountered an issue with the analysis. Could you try again or rephrase your request?"
            }
        
        final_analysis = analysis_result["final_analysis"]
        
        if final_analysis.get("conversation_type") == "complete_analysis":
            return self._format_complete_analysis(final_analysis)
        
        # Fallback formatting
        return {
            "message_type": "analysis_complete",
            "summary": f"Analysis complete for {final_analysis.get('product_id', 'your product')}",
            "key_points": [
                "✅ Inventory analysis completed",
                "📈 Demand forecasting finished", 
                "🎯 Strategic recommendations ready"
            ],
            "follow_up_questions": [
                "What specific area interests you most?",
                "Should I analyze another product?",
                "How can I help you implement these findings?"
            ],
            "raw_data": analysis_result
        }
    
    def _format_complete_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Format complete analysis into structured conversational format"""
        conversation_flow = analysis.get("conversation_flow", {})
        
        # Build structured text response
        structured_message = ""
        
        # Header
        product_id = analysis.get("product_id", "your product")
        structured_message += f"🎯 **Complete Supply Chain Analysis: {product_id}**\n\n"
        
        # Inventory Section
        if "inventory_insights" in conversation_flow:
            inventory = conversation_flow["inventory_insights"]
            structured_message += "📦 **INVENTORY ANALYSIS**\n"
            structured_message += "─" * 30 + "\n"
            
            if inventory.get("key_findings"):
                for finding in inventory["key_findings"]:
                    structured_message += f"• {finding}\n"
                structured_message += "\n"
            
            if inventory.get("recommendations"):
                structured_message += "💡 **Key Recommendations:**\n"
                for rec in inventory["recommendations"][:3]:
                    structured_message += f"  → {rec}\n"
                structured_message += "\n"
        
        # Demand Forecast Section
        if "demand_predictions" in conversation_flow:
            demand = conversation_flow["demand_predictions"]
            structured_message += "📈 **DEMAND FORECAST**\n"
            structured_message += "─" * 30 + "\n"
            
            if demand.get("key_predictions"):
                for prediction in demand["key_predictions"]:
                    structured_message += f"• {prediction}\n"
                structured_message += "\n"
            
            if demand.get("risk_alerts"):
                structured_message += "⚠️ **Risk Alerts:**\n"
                for risk in demand["risk_alerts"][:2]:
                    structured_message += f"  → {risk}\n"
                structured_message += "\n"
        
        # Strategic Recommendations Section
        if "strategic_recommendations" in conversation_flow:
            strategy = conversation_flow["strategic_recommendations"]
            structured_message += "🎯 **STRATEGIC RECOMMENDATIONS**\n"
            structured_message += "─" * 30 + "\n"
            
            if strategy.get("priority_actions"):
                for action in strategy["priority_actions"]:
                    structured_message += f"• {action}\n"
                structured_message += "\n"
            
            if strategy.get("immediate_actions"):
                structured_message += "🚀 **Immediate Actions (Next 30 days):**\n"
                for action in strategy["immediate_actions"][:3]:
                    structured_message += f"  1. {action}\n"
                structured_message += "\n"
        
        # Footer with confidence and next steps
        confidence = analysis.get("execution_summary", {}).get("confidence_score", 0.85)
        structured_message += f"📊 **Analysis Confidence:** {int(confidence * 100)}%\n\n"
        
        # Follow-up options
        follow_ups = analysis.get("suggested_follow_ups", [])
        if follow_ups:
            structured_message += "🤔 **What would you like to explore next?**\n"
            for i, follow_up in enumerate(follow_ups[:3], 1):
                structured_message += f"  {i}. {follow_up}\n"
        
        return {
            "message_type": "structured_analysis",
            "formatted_message": structured_message,
            "is_structured": True,
            "confidence_score": confidence
        }

# Global conversation handler
conversation_handler = ConversationHandler()