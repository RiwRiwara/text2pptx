"""
Vector database interface for RAG system
"""
import logging
from typing import Dict, Any, List, Optional
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential

from ..ai.config import AIConfig
from ..ai.exceptions import RAGError

logger = logging.getLogger(__name__)


class VectorStore:
    """Azure Cognitive Search vector store"""
    
    def __init__(self):
        """Initialize vector store"""
        self.config = AIConfig()
        
        if not self.config.SEARCH_ENDPOINT or not self.config.SEARCH_API_KEY:
            logger.warning("Azure Search not configured")
            self.search_client = None
            self.index_client = None
            return
        
        credential = AzureKeyCredential(self.config.SEARCH_API_KEY)
        
        self.search_client = SearchClient(
            endpoint=self.config.SEARCH_ENDPOINT,
            index_name=self.config.SEARCH_INDEX_NAME,
            credential=credential
        )
        
        self.index_client = SearchIndexClient(
            endpoint=self.config.SEARCH_ENDPOINT,
            credential=credential
        )
    
    async def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """Add documents to vector store"""
        if not self.search_client:
            logger.warning("Search client not available")
            return False
        
        try:
            # Upload documents
            result = self.search_client.upload_documents(documents)
            
            success_count = sum(1 for r in result if r.succeeded)
            logger.info(f"Successfully indexed {success_count}/{len(documents)} documents")
            
            return success_count == len(documents)
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise RAGError(f"Document indexing failed: {e}")
    
    async def search_similar(
        self, 
        query_vector: List[float], 
        top_k: int = 5,
        filters: str = None
    ) -> List[Dict[str, Any]]:
        """Search for similar documents using vector similarity"""
        if not self.search_client:
            return []
        
        try:
            vector_query = VectorizedQuery(
                vector=query_vector,
                k_nearest_neighbors=top_k,
                fields="content_vector"
            )
            
            results = self.search_client.search(
                search_text=None,
                vector_queries=[vector_query],
                select=["id", "content", "title", "source", "metadata"],
                filter=filters,
                top=top_k
            )
            
            documents = []
            for result in results:
                documents.append({
                    "id": result.get("id"),
                    "content": result.get("content", ""),
                    "title": result.get("title", ""),
                    "source": result.get("source", ""),
                    "metadata": result.get("metadata", {}),
                    "score": result.get("@search.score", 0)
                })
            
            return documents
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    async def hybrid_search(
        self,
        query_text: str,
        query_vector: List[float],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Perform hybrid search (text + vector)"""
        if not self.search_client:
            return []
        
        try:
            vector_query = VectorizedQuery(
                vector=query_vector,
                k_nearest_neighbors=top_k,
                fields="content_vector"
            )
            
            results = self.search_client.search(
                search_text=query_text,
                vector_queries=[vector_query],
                select=["id", "content", "title", "source", "metadata"],
                top=top_k
            )
            
            documents = []
            for result in results:
                documents.append({
                    "id": result.get("id"),
                    "content": result.get("content", ""),
                    "title": result.get("title", ""),
                    "source": result.get("source", ""),
                    "metadata": result.get("metadata", {}),
                    "score": result.get("@search.score", 0)
                })
            
            return documents
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            return []
    
    def create_index_schema(self) -> Dict[str, Any]:
        """Create search index schema for documents"""
        return {
            "name": self.config.SEARCH_INDEX_NAME,
            "fields": [
                {
                    "name": "id",
                    "type": "Edm.String",
                    "key": True,
                    "searchable": False,
                    "filterable": True
                },
                {
                    "name": "content",
                    "type": "Edm.String",
                    "searchable": True,
                    "filterable": False
                },
                {
                    "name": "title",
                    "type": "Edm.String", 
                    "searchable": True,
                    "filterable": True
                },
                {
                    "name": "source",
                    "type": "Edm.String",
                    "searchable": False,
                    "filterable": True
                },
                {
                    "name": "metadata",
                    "type": "Edm.ComplexType",
                    "fields": [
                        {"name": "category", "type": "Edm.String", "filterable": True},
                        {"name": "tags", "type": "Collection(Edm.String)", "filterable": True},
                        {"name": "created_date", "type": "Edm.DateTimeOffset", "filterable": True}
                    ]
                },
                {
                    "name": "content_vector",
                    "type": "Collection(Edm.Single)",
                    "searchable": True,
                    "dimensions": 1536,
                    "vectorSearchProfile": "default-vector-profile"
                }
            ],
            "vectorSearch": {
                "profiles": [
                    {
                        "name": "default-vector-profile",
                        "algorithm": "default-algorithm"
                    }
                ],
                "algorithms": [
                    {
                        "name": "default-algorithm",
                        "kind": "hnsw"
                    }
                ]
            }
        }
