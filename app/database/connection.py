# app/database/connection.py

import os
import logging
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from google.cloud.sql.connector import Connector
import pg8000

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self.connector = None
        self._setup_database()
    
    def _setup_database(self):
        """Setup database connection for GCP Cloud SQL"""
        database_url = os.getenv('DATABASE_URL')
        
        if not database_url:
            raise ValueError("DATABASE_URL environment variable not set")
        
        # For Cloud SQL, use the connector
        if '/cloudsql/' in database_url:
            self._setup_cloud_sql_connection()
        else:
            # For local development
            self.engine = create_engine(database_url)
        
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def _setup_cloud_sql_connection(self):
        """Setup Cloud SQL connection using Cloud SQL Connector"""
        try:
            # Parse connection details from DATABASE_URL
            # Format: postgresql://user:password@/database?host=/cloudsql/project:region:instance
            import urllib.parse as urlparse
            
            parsed = urlparse.urlparse(os.getenv('DATABASE_URL'))
            
            # Extract project:region:instance from host parameter
            query_params = urlparse.parse_qs(parsed.query)
            cloudsql_connection = query_params['host'][0].replace('/cloudsql/', '')
            
            project_id, region, instance = cloudsql_connection.split(':')
            
            self.connector = Connector()
            
            def getconn():
                conn = self.connector.connect(
                    f"{project_id}:{region}:{instance}",
                    "pg8000",
                    user=parsed.username,
                    password=parsed.password,
                    db=parsed.path.lstrip('/'),
                )
                return conn
            
            self.engine = create_engine(
                "postgresql+pg8000://",
                creator=getconn,
            )
            
        except Exception as e:
            logger.error(f"Failed to setup Cloud SQL connection: {e}")
            raise
    
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    def health_check(self) -> bool:
        """Check database connectivity"""
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    def close(self):
        """Close database connections"""
        if self.connector:
            self.connector.close()

# Global database manager instance
db_manager = DatabaseManager()

def get_db() -> Session:
    """Dependency to get database session"""
    db = db_manager.get_session()
    try:
        yield db
    finally:
        db.close()