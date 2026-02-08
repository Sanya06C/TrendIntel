from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from chatbot.analysis.service import featherless_service
from chatbot.analysis.data_loader import get_campaign_data, get_unique_brands
import random
from datetime import datetime

router = APIRouter()

class AnalysisRequest(BaseModel):
    company_name: str

class AnalysisResponse(BaseModel):
    explanation: str
    status: str

@router.get("/available-brands")
def available_brands():
    """Returns list of brands for frontend dropdowns"""
    brands = get_unique_brands()
    # Map name to ID for frontend compatibility
    return {"brands": [{"id": b, "name": b} for b in brands]}

@router.post("/analyze-brand/{brand_id}")
async def analyze_brand(brand_id: str):
    """
    Hybrid Endpoint: 
    1. Calls Featherless AI for real text insights.
    2. Generates structured mock data for charts/graphs (since LLM returns text).
    """
    company_name = brand_id  # ID is the name in this simple implementation
    
    # 1. Load Data
    campaign_data = get_campaign_data(company_name)
    
    # 2. Run Real AI Analysis
    ai_result = {"explanation": "Analysis unavailable.", "status": "failed"}
    if campaign_data:
        try:
            ai_result = featherless_service.generate_detailed_analysis(company_name, campaign_data)
        except Exception as e:
            ai_result["explanation"] = f"AI Error: {str(e)}"

    # 3. Generate Structured Data (Mock/Simulation for UI)
    decline_prob = random.uniform(0.4, 0.9)
    health_score = 100 - (decline_prob * 100) + random.randint(-5, 5)
    
    return {
        "brand_name": company_name,
        "campaign_name": f"Global Campaign {datetime.now().year}",
        "collapse_eta_days": f"{random.randint(14, 45)} Days",
        "decline_probability": decline_prob,
        "decline_score": decline_prob * 100,
        "health_score": max(0, min(100, health_score)),
        "lifecycle_stage": "Decline" if decline_prob > 0.6 else "Plateau",
        "explainable_insights": ai_result["explanation"],
        "executive_summary": "Trend ranking analysis ready.",
        "decline_drivers": {
            "engagement": "High Decay" if random.random() > 0.5 else "Stable",
            "sentiment": "Negative Shift" if random.random() > 0.5 else "Neutral",
            "influencer": "Disengaging" if random.random() > 0.5 else "Active",
            "saturation": "Saturated" if random.random() > 0.5 else "Growing"
        },
        "graph_data": {
            "engagement_trend": [random.random() for _ in range(10)],
            "sentiment_trend": [random.uniform(-1, 1) for _ in range(10)],
            "influencer_trend": [random.random() for _ in range(10)]
        }
    }

@router.post("/forecast/run")
async def run_forecast(brand_id: str = None, periods: int = 5):
    """Mock forecast endpoint for React frontend"""
    # Simply return mock data so the forecast button works
    last_val = 1500000
    return {
        "brand": brand_id or "Unknown",
        "metrics": {
            "trend_direction": "downward",
            "last_actual_value": last_val,
            "forecast_start_value": last_val * 0.9,
            "std_error": 50000
        },
        "historical": {
            "time": ["2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"],
            "values": [2000000, 1800000, 1600000, 1500000]
        },
        "forecast": {
            "time": ["2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4", "2026-Q1"],
            "values": [1400000, 1300000, 1200000, 1100000, 1000000],
            "lower_bound": [1350000, 1200000, 1100000, 1000000, 900000],
            "upper_bound": [1450000, 1400000, 1300000, 1200000, 1100000]
        }
    }
