"""
Embedding service for RAG system
"""
import logging
from typing import List, Dict, Any
import numpy as np

from ..ai.azure_client import AzureAIClient
from ..ai.exceptions import RAGError

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Generate and manage embeddings for documents"""
    
    def __init__(self):
        """Initialize embedding service"""
        self.ai_client = AzureAIClient()
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for list of texts"""
        try:
            return await self.ai_client.generate_embeddings(texts)
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise RAGError(f"Failed to generate embeddings: {e}")
    
    async def embed_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add embeddings to documents"""
        try:
            # Extract text content from documents
            texts = [doc.get("content", "") for doc in documents]
            
            # Generate embeddings
            embeddings = await self.generate_embeddings(texts)
            
            # Add embeddings to documents
            embedded_docs = []
            for doc, embedding in zip(documents, embeddings):
                embedded_doc = doc.copy()
                embedded_doc["content_vector"] = embedding
                embedded_docs.append(embedded_doc)
            
            return embedded_docs
            
        except Exception as e:
            logger.error(f"Document embedding failed: {e}")
            raise RAGError(f"Failed to embed documents: {e}")
    
    def calculate_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            # Convert to numpy arrays
            a = np.array(vec1)
            b = np.array(vec2)
            
            # Calculate cosine similarity
            dot_product = np.dot(a, b)
            norm_a = np.linalg.norm(a)
            norm_b = np.linalg.norm(b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            
            return dot_product / (norm_a * norm_b)
            
        except Exception as e:
            logger.error(f"Similarity calculation failed: {e}")
            return 0.0
