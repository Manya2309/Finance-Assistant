import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Ensure .env is loaded even if the working directory is not the backend folder
_backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_env_path = os.path.join(_backend_dir, '.env')
if os.path.exists(_env_path):
    load_dotenv(_env_path)

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI-Powered Personal Finance Assistant"
    
    # Google AI Configuration
    GOOGLE_API_KEY: Optional[str] = None
    GOOGLE_PROJECT_ID: Optional[str] = None
    GOOGLE_GEMINI_MODEL: str = "gemini-1.5-flash-002"

    # Data source selection: 'mcp' or 'dummy'
    DATA_SOURCE: str = "dummy"
    # Default to bundled test data inside backend folder
    DUMMY_DATA_DIR: str = "test_data_dir"
    
    # Fi MCP Server Configuration
    FI_MCP_SERVER_URL: str = "http://localhost:8080/mcp/stream"
    
    # Database Configuration - MySQL
    DATABASE_URL: Optional[str] = None
    MYSQL_SERVER: str = "localhost"
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "password"
    MYSQL_DB: str = "fi_finance_assistant"
    MYSQL_PORT: int = 3306
    
    # Security Configuration
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8080"]
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
