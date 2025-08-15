"""
Configuration settings for web application
"""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # App settings
    secret_key: str = "your-secret-key-change-in-production"
    debug: bool = True
    
    # Database
    database_url: str = "postgresql+asyncpg://genclip:genclip_password@localhost:5432/genclip"
    redis_url: str = "redis://localhost:6379/0"
    
    # Vector Database
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    
    # File Storage
    upload_dir: str = "uploads"
    output_dir: str = "output"
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    
    # MinIO (optional)
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "genclip"
    minio_secret_key: str = "genclip_minio_password"
    minio_bucket: str = "genclip-files"
    
    # Azure AI
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_deployment: str = "gpt-4"
    azure_search_endpoint: str = ""
    azure_search_api_key: str = ""
    azure_search_index: str = "presentations"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
