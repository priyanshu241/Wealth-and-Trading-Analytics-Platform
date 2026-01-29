# backend/app/config.py
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Wealth Analytics Platform"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/wealth_platform"
    
    # Kotak Securities API
    KOTAK_API_KEY: Optional[str] = None
    KOTAK_API_SECRET: Optional[str] = None
    KOTAK_ACCESS_TOKEN: Optional[str] = None
    KOTAK_USER_ID: Optional[str] = None
    KOTAK_CONSUMER_KEY: Optional[str] = None
    KOTAK_CONSUMER_SECRET: Optional[str] = None
    
    # External APIs
    DEMO_MODE: bool = True  # Set to False when using real API
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    # Redis (for caching - optional)
    REDIS_URL: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()