"""
AI service configuration
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AIConfig:
    """Configuration for AI services"""
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    
    # Model Deployments
    GPT4_DEPLOYMENT = os.getenv("AZURE_OPENAI_GPT4_DEPLOYMENT", "gpt-4")
    GPT35_DEPLOYMENT = os.getenv("AZURE_OPENAI_GPT35_DEPLOYMENT", "gpt-35-turbo")
    EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")
    
    # Azure Cognitive Search
    SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    SEARCH_API_KEY = os.getenv("AZURE_SEARCH_API_KEY", "")
    SEARCH_INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME", "genclip-knowledge-base")
    
    # Azure Computer Vision
    CV_ENDPOINT = os.getenv("AZURE_COMPUTER_VISION_ENDPOINT", "")
    CV_API_KEY = os.getenv("AZURE_COMPUTER_VISION_API_KEY", "")
    
    # AI Parameters
    MAX_TOKENS = int(os.getenv("AI_MAX_TOKENS", "4000"))
    TEMPERATURE = float(os.getenv("AI_TEMPERATURE", "0.7"))
    TOP_P = float(os.getenv("AI_TOP_P", "0.9"))
    
    # RAG Parameters
    RAG_MAX_RESULTS = int(os.getenv("RAG_MAX_RESULTS", "5"))
    RAG_SIMILARITY_THRESHOLD = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.7"))
    
    # Development Settings
    DEBUG_AI = os.getenv("DEBUG_AI", "false").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    CACHE_AI_RESPONSES = os.getenv("CACHE_AI_RESPONSES", "true").lower() == "true"
    
    @classmethod
    def validate_config(cls) -> Dict[str, bool]:
        """Validate configuration and return status"""
        return {
            "azure_openai": bool(cls.AZURE_OPENAI_ENDPOINT and cls.AZURE_OPENAI_API_KEY),
            "azure_search": bool(cls.SEARCH_ENDPOINT and cls.SEARCH_API_KEY),
            "computer_vision": bool(cls.CV_ENDPOINT and cls.CV_API_KEY),
        }
    
    @classmethod
    def get_openai_config(cls) -> Dict[str, Any]:
        """Get OpenAI client configuration"""
        return {
            "azure_endpoint": cls.AZURE_OPENAI_ENDPOINT,
            "api_key": cls.AZURE_OPENAI_API_KEY,
            "api_version": cls.AZURE_OPENAI_API_VERSION,
        }
