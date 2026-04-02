# app/database/init.py

from sqlalchemy import create_engine
from app.database.models import Base
from app.database.connection import db_manager
import logging

logger = logging.getLogger(__name__)

def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=db_manager.engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise

def init_database():
    """Initialize database with default data"""
    create_tables()
    
    # Add any default configuration here
    from app.database.connection import get_db
    from app.database.models import SystemConfiguration
    
    db = next(get_db())
    try:
        # Check if default config exists
        config = db.query(SystemConfiguration).filter(
            SystemConfiguration.key == "agent_config"
        ).first()
        
        if not config:
            default_config = SystemConfiguration(
                key="agent_config",
                value={
                    "max_retries": 3,
                    "timeout_seconds": 300,
                    "default_forecast_days": 30
                },
                description="Default agent configuration"
            )
            db.add(default_config)
            db.commit()
            logger.info("Default configuration added")
        
    except Exception as e:
        logger.error(f"Failed to initialize default data: {e}")
        db.rollback()
    finally:
        db.close()