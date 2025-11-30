"""
TravelBuddy AI - Configuration Settings
Manages API keys and application settings
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Gemini API Configuration
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    
    # Optional API Keys
    amadeus_api_key: Optional[str] = Field(None, env="AMADEUS_API_KEY")
    amadeus_api_secret: Optional[str] = Field(None, env="AMADEUS_API_SECRET")
    booking_api_key: Optional[str] = Field(None, env="BOOKING_API_KEY")
    openweather_api_key: Optional[str] = Field(None, env="OPENWEATHER_API_KEY")
    
    # Application Settings
    app_name: str = "TravelBuddy AI"
    debug_mode: bool = False
    
    # Database Settings
    db_path: Path = Path("data/travelbuddy.db")
    
    # Agent Settings
    max_search_results: int = 10
    default_temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
