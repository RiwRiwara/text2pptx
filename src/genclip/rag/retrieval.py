"""
Document retrieval system for RAG
"""
import logging
from typing import List, Dict, Any, Optional
from .vector_store import VectorStore
from .embeddings import EmbeddingService
from ..ai.exceptions import RAGError

logger = logging.getLogger(__name__)


class RetrievalSystem:
    """Document retrieval system using vector similarity"""
    
    def __init__(self):
        """Initialize retrieval system"""
        self.vector_store = VectorStore()
        self.embedding_service = EmbeddingService()
    
    async def retrieve_relevant_docs(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.7,
        filters: str = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for query"""
        try:
            # Generate query embedding
            query_embeddings = await self.embedding_service.generate_embeddings([query])
            query_vector = query_embeddings[0]
            
            # Search vector store
            results = await self.vector_store.search_similar(
                query_vector=query_vector,
                top_k=top_k,
                filters=filters
            )
            
            # Filter by similarity threshold
            filtered_results = [
                doc for doc in results 
                if doc.get("score", 0) >= similarity_threshold
            ]
            
            logger.info(f"Retrieved {len(filtered_results)} relevant documents for query: {query}")
            return filtered_results
            
        except Exception as e:
            logger.error(f"Document retrieval failed: {e}")
            return []
    
    async def hybrid_retrieve(
        self,
        query: str,
        top_k: int = 5,
        text_weight: float = 0.5,
        vector_weight: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Retrieve using hybrid text + vector search"""
        try:
            # Generate query embedding
            query_embeddings = await self.embedding_service.generate_embeddings([query])
            query_vector = query_embeddings[0]
            
            # Perform hybrid search
            results = await self.vector_store.hybrid_search(
                query_text=query,
                query_vector=query_vector,
                top_k=top_k
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Hybrid retrieval failed: {e}")
            return []
    
    async def add_documents_to_knowledge_base(
        self,
        documents: List[Dict[str, Any]]
    ) -> bool:
        """Add documents to knowledge base with embeddings"""
        try:
            # Generate embeddings for documents
            embedded_docs = await self.embedding_service.embed_documents(documents)
            
            # Add to vector store
            success = await self.vector_store.add_documents(embedded_docs)
            
            if success:
                logger.info(f"Successfully added {len(documents)} documents to knowledge base")
            else:
                logger.warning("Some documents failed to be added to knowledge base")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to add documents to knowledge base: {e}")
            raise RAGError(f"Knowledge base update failed: {e}")
    
    def format_context_for_prompt(self, documents: List[Dict[str, Any]]) -> str:
        """Format retrieved documents for use in prompts"""
        if not documents:
            return ""
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            title = doc.get("title", f"Document {i}")
            content = doc.get("content", "")
            source = doc.get("source", "Unknown")
            
            # Truncate content if too long
            if len(content) > 500:
                content = content[:500] + "..."
            
            context_parts.append(f"**{title}** (Source: {source})\n{content}")
        
        return "\n\n".join(context_parts)
