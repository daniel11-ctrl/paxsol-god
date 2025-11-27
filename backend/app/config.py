from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database - Supabase PostgreSQL with Session Pooler
    DATABASE_URL: str = "postgresql://postgres.euiccmfhphgvabaehxgd:ZeFEX7NrYV0i1Ve8@aws-1-eu-west-1.pooler.supabase.com:5432/postgres"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Binance API
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_API_SECRET: Optional[str] = None
    SANDBOX: bool = False  # Sandbox mode for testing
    
    # App
    APP_NAME: str = "Crypto Signals API"
    DEBUG: bool = True
    
    # Models
    MODEL_DIR: Path = Path("./models")
    TRADE_MODEL_PATH: Path = Path("./models/trade_success_xgb.json")
    TRADE_MODEL_METADATA_PATH: Path = Path("./models/trade_success_xgb.meta.json")
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields from .env


settings = Settings()

