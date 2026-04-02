# app/database/models.py

from sqlalchemy import Column, Integer, String, DateTime, JSON, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class AgentExecution(Base):
    """Model to store agent execution results"""
    __tablename__ = "agent_executions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String, nullable=False, index=True)
    execution_id = Column(String, nullable=False, index=True)
    
    # Input data
    input_data = Column(JSON, nullable=True)
    
    # Agent state and results
    state_data = Column(JSON, nullable=True)
    final_result = Column(JSON, nullable=True)
    
    # Execution metadata
    status = Column(String, default="pending")  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    
    # Timing information
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ProductInventory(Base):
    """Model to store product inventory data"""
    __tablename__ = "product_inventory"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String, nullable=False, index=True, unique=True)
    
    # Inventory data
    current_stock = Column(Integer, default=0)
    reserved_stock = Column(Integer, default=0)
    available_stock = Column(Integer, default=0)
    
    # Forecasting data
    forecast_data = Column(JSON, nullable=True)
    demand_forecast = Column(JSON, nullable=True)
    supply_forecast = Column(JSON, nullable=True)
    
    # Review and analysis
    last_review_date = Column(DateTime(timezone=True), nullable=True)
    review_notes = Column(Text, nullable=True)
    risk_assessment = Column(JSON, nullable=True)
    
    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class SystemConfiguration(Base):
    """Model to store system configuration"""
    __tablename__ = "system_configuration"
    
    key = Column(String, primary_key=True)
    value = Column(JSON, nullable=False)
    description = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())