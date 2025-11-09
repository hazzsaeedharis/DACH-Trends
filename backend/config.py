"""
Configuration module for DACH Trends Dashboard
Loads environment variables and provides centralized config access
"""
import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Project Info
    PROJECT_NAME: str = "DACH Trends Dashboard"
    VERSION: str = "1.0.0"
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    AWS_REGION: str = os.getenv("AWS_REGION", "eu-central-1")
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "cosmos-internal-data-lake")
    USE_S3: bool = os.getenv("USE_S3", "false").lower() == "true"
    
    # Groq API
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    
    # Twitter API
    TWITTER_API_KEY: str = os.getenv("TWITTER_API_KEY", "")
    TWITTER_API_SECRET: str = os.getenv("TWITTER_API_SECRET", "")
    TWITTER_BEARER_TOKEN: str = os.getenv("TWITTER_BEARER_TOKEN", "")
    TWITTER_ACCESS_TOKEN: str = os.getenv("TWITTER_ACCESS_TOKEN", "")
    TWITTER_ACCESS_TOKEN_SECRET: str = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
    
    # Reddit API
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USERNAME: str = os.getenv("REDDIT_USERNAME", "")
    REDDIT_PASSWORD: str = os.getenv("REDDIT_PASSWORD", "")
    
    # ScraperAPI (for advanced web scraping with IP rotation)
    SCRAPERAPI_KEY: str = os.getenv("SCRAPERAPI_KEY", "")
    
    # DACH Region Settings
    DACH_COUNTRIES: List[str] = ["DE", "AT", "CH"]  # Germany, Austria, Switzerland
    DACH_LANGUAGES: List[str] = ["de", "de-DE", "de-AT", "de-CH"]
    
    # Application Settings
    DATA_DIR: Path = Path(os.getenv("DATA_DIR", "data"))
    DATABASE_PATH: Path = Path(os.getenv("DATABASE_PATH", "data/cosmos.db"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Scheduler Settings
    COLLECTION_TIME: str = os.getenv("COLLECTION_TIME", "03:00")
    TIMEZONE: str = os.getenv("TIMEZONE", "Europe/Berlin")
    
    # API Settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS_ORIGINS string into list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # Collection Settings
    MAX_TRENDS_PER_SOURCE: int = 50
    TWITTER_MAX_TWEETS: int = 100
    REDDIT_MAX_POSTS: int = 100
    
    class Config:
        case_sensitive = True
        env_file = ".env"

# Create global settings instance
settings = Settings()

# Ensure data directory exists
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

def is_aws_configured() -> bool:
    """Check if AWS credentials are properly configured"""
    return bool(
        settings.AWS_ACCESS_KEY_ID and 
        settings.AWS_SECRET_ACCESS_KEY and 
        settings.USE_S3
    )

def is_groq_configured() -> bool:
    """Check if Groq API is configured"""
    return bool(settings.GROQ_API_KEY)

def is_twitter_configured() -> bool:
    """Check if Twitter API is configured"""
    return bool(
        settings.TWITTER_BEARER_TOKEN or 
        (settings.TWITTER_API_KEY and settings.TWITTER_API_SECRET)
    )

def is_reddit_configured() -> bool:
    """Check if Reddit API is configured"""
    return bool(
        settings.REDDIT_CLIENT_ID and 
        settings.REDDIT_CLIENT_SECRET and
        settings.REDDIT_USERNAME and
        settings.REDDIT_PASSWORD
    )

def is_scraperapi_configured() -> bool:
    """Check if ScraperAPI is configured"""
    return bool(settings.SCRAPERAPI_KEY and settings.SCRAPERAPI_KEY != "")

