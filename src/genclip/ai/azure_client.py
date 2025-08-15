"""
Azure AI Foundry client integration
"""
import logging
from typing import Dict, Any, List, Optional
from openai import AzureOpenAI
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential

from .config import AIConfig
from .exceptions import AIServiceError, ConfigurationError

logger = logging.getLogger(__name__)


class AzureAIClient:
    """Azure AI Foundry client for OpenAI and Cognitive Search"""
    
    def __init__(self):
        """Initialize Azure AI client"""
        self.config = AIConfig()
        self._validate_config()
        
        # Initialize OpenAI client
        if self.config.azure_openai_endpoint and self.config.azure_openai_key:
            self.openai_client = AzureOpenAI(
                azure_endpoint=self.config.azure_openai_endpoint,
                api_key=self.config.azure_openai_key,
                api_version="2024-02-01"
            )
        else:
            self.openai_client = None
            logger.warning("Azure OpenAI not configured")
        
        # Initialize Azure Search client
        if self.config.azure_search_endpoint and self.config.azure_search_key:
            credential = AzureKeyCredential(self.config.azure_search_key)
            self.search_client = SearchClient(
                endpoint=self.config.azure_search_endpoint,
                index_name=self.config.azure_search_index,
                credential=credential
            )
        else:
            self.search_client = None
            logger.warning("Azure Cognitive Search not configured")
    
    def test_connection(self) -> Dict[str, bool]:
        """Test connections to Azure services"""
        results = {
            "openai": False,
            "search": False
        }
        
        # Test OpenAI connection
        if self.openai_client:
            try:
                # Simple test completion
                response = self.openai_client.chat.completions.create(
                    model=self.config.azure_openai_deployment,
                    messages=[{"role": "user", "content": "Hello"}],
                    max_tokens=5
                )
                results["openai"] = True
                logger.info("Azure OpenAI connection successful")
            except Exception as e:
                logger.error(f"Azure OpenAI connection failed: {e}")
        
        # Test Search connection
        if self.search_client:
            try:
                # Simple search test
                search_results = self.search_client.search(
                    search_text="test",
                    top=1
                )
                # Try to get first result to verify connection
                next(search_results, None)
                results["search"] = True
                logger.info("Azure Search connection successful")
            except Exception as e:
                logger.error(f"Azure Search connection failed: {e}")
        
        return results
    
    async def generate_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = None,
        temperature: float = None,
        max_tokens: int = None
    ) -> str:
        """Generate text completion using Azure OpenAI"""
        try:
            model = model or self.config.GPT4_DEPLOYMENT
            temperature = temperature or self.config.TEMPERATURE
            max_tokens = max_tokens or self.config.MAX_TOKENS
            
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=self.config.TOP_P
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI completion error: {e}")
            raise AIServiceError(f"Failed to generate completion: {e}")
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for text using Azure OpenAI"""
        try:
            response = self.openai_client.embeddings.create(
                model=self.config.EMBEDDING_DEPLOYMENT,
                input=texts
            )
            
            return [embedding.embedding for embedding in response.data]
            
        except Exception as e:
            logger.error(f"Embedding generation error: {e}")
            raise AIServiceError(f"Failed to generate embeddings: {e}")
    
    async def search_knowledge_base(
        self, 
        query: str, 
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """Search knowledge base using vector similarity"""
        if not self.search_client:
            logger.warning("Search client not available")
            return []
        
        try:
            top_k = top_k or self.config.RAG_MAX_RESULTS
            
            # Generate query embedding
            query_embedding = await self.generate_embeddings([query])
            
            # Perform vector search
            results = self.search_client.search(
                search_text=query,
                vector_queries=[{
                    "vector": query_embedding[0],
                    "k_nearest_neighbors": top_k,
                    "fields": "content_vector"
                }],
                select=["content", "title", "source", "metadata"],
                top=top_k
            )
            
            # Filter by similarity threshold
            filtered_results = []
            for result in results:
                if result.get("@search.score", 0) >= self.config.RAG_SIMILARITY_THRESHOLD:
                    filtered_results.append({
                        "content": result.get("content", ""),
                        "title": result.get("title", ""),
                        "source": result.get("source", ""),
                        "metadata": result.get("metadata", {}),
                        "score": result.get("@search.score", 0)
                    })
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Knowledge base search error: {e}")
            return []
    
    def test_connection(self) -> Dict[str, bool]:
        """Test connections to Azure services"""
        results = {
            "openai": False,
            "search": False
        }
        
        # Test OpenAI
        try:
            response = self.openai_client.chat.completions.create(
                model=self.config.GPT35_DEPLOYMENT,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            results["openai"] = bool(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"OpenAI connection test failed: {e}")
        
        # Test Search
        if self.search_client:
            try:
                # Simple search test
                search_results = list(self.search_client.search("test", top=1))
                results["search"] = True
            except Exception as e:
                logger.error(f"Search connection test failed: {e}")
        
        return results
