"""
Custom exceptions for AI services
"""


class AIServiceError(Exception):
    """Base exception for AI service errors"""
    pass


class ConfigurationError(AIServiceError):
    """Configuration-related errors"""
    pass


class PromptError(AIServiceError):
    """Prompt generation or processing errors"""
    pass


class SchemaValidationError(AIServiceError):
    """JSON schema validation errors"""
    pass


class RAGError(AIServiceError):
    """RAG system errors"""
    pass
