from pydantic import BaseModel
from typing import List, Dict

class request_model(BaseModel):
    product_id: str
    product_name: str
    current_stock: int
    lead_time_days: int
    order_quantity: int
    historical_demand: List[Dict]
    forecast_demand: float
    inventory_decision: str
    review_status: str
    safety_stock: int
    retry_count: int
    error: str

class response_model(BaseModel):
    product_id: str
    product_name: str
    current_stock: int
    lead_time_days: int
    order_quantity: int
    historical_demand: List[Dict]
    forecast_demand: float
    inventory_decision: str
    review_status: str
    safety_stock: int
    retry_count: int
    error: str
