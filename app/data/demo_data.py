# app/data/demo_data.py - Demo Data for AI Agent

"""
Demo data for supply chain AI agent
This file contains sample data for demonstration purposes
"""

# Sample inventory analysis results
SAMPLE_INVENTORY_ANALYSIS = {
    "current_stock_analysis": {
        "stock_level": 450,
        "turnover_rate": 8.2,
        "days_of_supply": 45,
        "status": "healthy"
    },
    "safety_stock_recommendation": {
        "recommended_level": 75,
        "current_level": 60,
        "adjustment_needed": "increase"
    },
    "optimization_opportunities": [
        "Implement ABC analysis for better categorization",
        "Consider just-in-time delivery for fast-moving items",
        "Review reorder points based on seasonal patterns"
    ],
    "cost_analysis": {
        "holding_cost_annual": 12500,
        "stockout_risk": "low",
        "potential_savings": 2300
    }
}

# Sample demand forecast results
SAMPLE_DEMAND_FORECAST = {
    "forecast_periods": {
        "next_week": {"demand": 125, "confidence": 0.87},
        "next_month": {"demand": 520, "confidence": 0.78},
        "next_quarter": {"demand": 1650, "confidence": 0.65}
    },
    "trend_analysis": {
        "direction": "increasing",
        "strength": "moderate", 
        "seasonality_detected": True
    },
    "risk_factors": [
        "Seasonal peak approaching in Q2",
        "New competitor product launch expected",
        "Economic uncertainty in target market"
    ],
    "recommendations": [
        "Increase safety stock by 15% for seasonal peak",
        "Monitor competitor pricing and adjust accordingly",
        "Consider promotional activities to drive demand"
    ],
    "model_insights": {
        "forecast_method": "AI-enhanced time series analysis",
        "data_quality": "good",
        "last_updated": "2024-04-02"
    }
}

# Sample supply recommendations
SAMPLE_SUPPLY_RECOMMENDATIONS = {
    "supply_strategy": {
        "recommended_suppliers": ["Tier 1 automotive suppliers", "Regional distributors", "Direct manufacturer"],
        "sourcing_approach": "dual-sourcing",
        "lead_time_optimization": "Implement vendor-managed inventory for key components",
        "quality_assurance": "ISO 9001 certification required, incoming inspection protocols"
    },
    "risk_assessment": {
        "risk_level": "medium",
        "identified_risks": [
            "Single supplier dependency for critical components",
            "Seasonal demand volatility", 
            "Transportation disruptions",
            "Currency fluctuation exposure"
        ],
        "mitigation_strategies": [
            "Diversify supplier base across geographic regions",
            "Implement dynamic safety stock calculations",
            "Establish alternative transportation routes",
            "Consider currency hedging for international suppliers"
        ],
        "contingency_plans": [
            "Emergency supplier qualification process",
            "Expedited shipping agreements",
            "Alternative product substitution matrix"
        ]
    },
    "cost_optimization": {
        "potential_savings": 125000,
        "optimization_areas": [
            "Bulk purchasing agreements",
            "Inventory carrying cost reduction",
            "Transportation consolidation",
            "Supplier payment term negotiation"
        ],
        "investment_required": 25000,
        "roi_timeline": "6-8 months"
    },
    "operational_recommendations": {
        "process_improvements": [
            "Implement automated reorder point calculations",
            "Establish supplier performance scorecards", 
            "Create demand sensing capabilities",
            "Optimize warehouse layout for faster picking"
        ],
        "technology_upgrades": [
            "ERP integration with supplier portals",
            "Predictive analytics for demand planning",
            "IoT sensors for real-time inventory tracking",
            "Blockchain for supply chain transparency"
        ],
        "performance_kpis": [
            "Inventory turnover ratio",
            "Fill rate percentage", 
            "Supplier on-time delivery",
            "Total supply chain cost",
            "Cash-to-cash cycle time"
        ]
    },
    "action_plan": {
        "immediate_actions": [
            "Increase safety stock by 15% for seasonal preparation",
            "Contact backup suppliers for pricing",
            "Review current supplier contracts for optimization opportunities"
        ],
        "short_term_goals": [
            "Implement dual-sourcing for critical components",
            "Negotiate improved payment terms with key suppliers",
            "Deploy predictive analytics for demand forecasting"
        ],
        "long_term_strategy": [
            "Build strategic supplier partnerships",
            "Implement end-to-end supply chain visibility",
            "Develop sustainable and resilient supply network"
        ]
    },
    "executive_summary": {
        "overall_assessment": "Supply chain shows good fundamentals with opportunities for optimization",
        "priority_focus": "Risk mitigation and cost optimization",
        "expected_impact": "15-20% improvement in supply chain efficiency"
    }
}

# Sample products for demo
SAMPLE_PRODUCTS = [
    {
        "product_id": "SKU-ELEC-001",
        "name": "Industrial Sensor Module",
        "category": "Electronics",
        "current_stock": 450,
        "annual_demand": 5200
    },
    {
        "product_id": "SKU-MECH-002", 
        "name": "Precision Bearing Assembly",
        "category": "Mechanical",
        "current_stock": 180,
        "annual_demand": 2400
    },
    {
        "product_id": "SKU-SOFT-003",
        "name": "Control Software License",
        "category": "Software", 
        "current_stock": 25,
        "annual_demand": 150
    }
]

# System capabilities
AI_CAPABILITIES = {
    "inventory_analysis": "Real-time stock optimization with AI insights",
    "demand_forecasting": "Predictive analysis using advanced ML models",
    "supply_optimization": "Strategic sourcing recommendations", 
    "risk_assessment": "Proactive risk identification and mitigation"
}

# Technology stack information
TECHNOLOGY_STACK = {
    "ai_engine": "Google Gemini Pro",
    "orchestration": "LangGraph",
    "observability": "LangSmith",
    "backend": "FastAPI",
    "deployment": "Google Cloud Run",
    "database": "Cloud SQL PostgreSQL"
}

# Mock system metrics
MOCK_SYSTEM_METRICS = {
    "system": {
        "service_name": "Supply Chain AI Agent",
        "version": "2.0.0",
        "uptime_hours": 24,
        "environment": "production"
    },
    "performance": {
        "total_executions": 1247,
        "successful_executions": 1198,
        "failed_executions": 49,
        "success_rate_percent": 96.1,
        "avg_execution_time_ms": 2340,
        "p95_execution_time_ms": 4200
    },
    "ai_model": {
        "model_name": "gemini-pro",
        "provider": "Google AI",
        "confidence_avg": 0.87,
        "tokens_processed": 1250000,
        "cost_usd": 45.67
    },
    "infrastructure": {
        "platform": "Google Cloud Run",
        "region": "us-central1",
        "auto_scaling": True,
        "current_instances": 3,
        "memory_usage_percent": 68,
        "cpu_usage_percent": 42
    }
}