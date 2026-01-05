from pydantic_settings import BaseSettings
from typing import Dict
import json


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Groq Configuration
    GROQ_API_KEY: str
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./dqs_final.db"
    
    # Application Settings
    APP_NAME: str = "Visa Data Quality Scoring System"
    DEBUG: bool = True
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    
    # File Upload Limits
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_EXTENSIONS: str = "csv"
    
    # Scoring Configuration
    DEFAULT_SCORING_WEIGHTS: str = '{"coverage_readiness":0.15,"rule_compliance":0.15,"financial_correctness":0.20,"system_alignment":0.15,"processing_freshness":0.15,"duplicate_control":0.10,"relationship_integrity":0.10}'
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    @property
    def allowed_extensions_list(self) -> list[str]:
        """Parse allowed extensions from comma-separated string"""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",")]
    
    @property
    def scoring_weights_dict(self) -> Dict[str, float]:
        """Parse scoring weights from JSON string"""
        return json.loads(self.DEFAULT_SCORING_WEIGHTS)


# Global settings instance
settings = Settings()
