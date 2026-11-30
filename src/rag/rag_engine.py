"""
RAG Engine for semantic search and document retrieval using ChromaDB.
"""
import logging
from typing import List, Dict, Any, Optional
import chromadb

logger = logging.getLogger(__name__)


class RAGEngine:
    """
    Retrieval-Augmented Generation engine using ChromaDB.
    
    Provides semantic search capabilities for bioacoustic patterns,
    species profiles, and scientific literature.
    """
    
    def __init__(self, chroma_client: chromadb.PersistentClient, collection_name: str):
        """
        Initialize RAG engine with a specific collection.
        
        Args:
            chroma_client: ChromaDB client instance
            collection_name: Name of the collection to query
        """
        self.client = chroma_client
        self.collection_name = collection_name
        
        try:
            self.collection = self.client.get_collection(collection_name)
            logger.info(f"RAGEngine initialized with collection: {collection_name}")
        except Exception as e:
            logger.error(f"Failed to get collection {collection_name}: {e}")
            raise
    
    def retrieve(
        self,
        query: str,
        n_results: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve semantically similar documents.
        
        Uses cosine similarity on embeddings for semantic search.
        
        Args:
            query: Search query text
            n_results: Number of results to return (default 5)
            metadata_filter: Optional metadata filter (e.g., {'especie': 'delfín'})
        
        Returns:
            List of matching documents with metadata and distances
        """
        if not query or not query.strip():
            logger.warning("RAGEngine: Empty query provided")
            return []
        
        try:
            # Build query parameters
            query_params = {
                'query_texts': [query],
                'n_results': n_results
            }
            
            # Add metadata filter if provided
            if metadata_filter:
                query_params['where'] = metadata_filter
            
            # Execute query
            results = self.collection.query(**query_params)
            
            # Format results
            formatted_results = []
            
            if results and results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    result = {
                        'id': results['ids'][0][i],
                        'document': results['documents'][0][i] if results['documents'] else None,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else None
                    }
                    formatted_results.append(result)
            
            logger.info(f"RAGEngine: Retrieved {len(formatted_results)} results for query: '{query[:50]}...'")
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"RAGEngine: Retrieval error: {e}")
            return []
    
    def add_document(
        self,
        text: str,
        metadata: Dict[str, Any],
        doc_id: Optional[str] = None
    ) -> bool:
        """
        Add a new document to the collection.
        
        Args:
            text: Document text to embed and store
            metadata: Document metadata
            doc_id: Optional custom document ID (auto-generated if not provided)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Generate ID if not provided
            if not doc_id:
                import uuid
                doc_id = f"doc_{uuid.uuid4().hex[:8]}"
            
            # Add to collection
            self.collection.add(
                documents=[text],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            logger.info(f"RAGEngine: Added document {doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"RAGEngine: Error adding document: {e}")
            return False
    
    def search_by_species(self, species_name: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for documents related to a specific species.
        
        Convenience method that filters by species metadata.
        
        Args:
            species_name: Name of the species (e.g., 'delfín', 'cachalote')
            n_results: Number of results to return
        
        Returns:
            List of matching documents
        """
        logger.info(f"RAGEngine: Searching for species: {species_name}")
        
        # Try exact metadata match first
        try:
            results = self.collection.get(
                where={'especie': species_name},
                limit=n_results
            )
            
            if results and results['ids']:
                formatted_results = []
                for i in range(len(results['ids'])):
                    result = {
                        'id': results['ids'][i],
                        'document': results['documents'][i] if results['documents'] else None,
                        'metadata': results['metadatas'][i] if results['metadatas'] else {}
                    }
                    formatted_results.append(result)
                
                logger.info(f"RAGEngine: Found {len(formatted_results)} documents for species {species_name}")
                return formatted_results
        except Exception as e:
            logger.warning(f"RAGEngine: Metadata search failed, trying semantic search: {e}")
        
        # Fallback to semantic search
        return self.retrieve(
            query=species_name,
            n_results=n_results,
            metadata_filter={'especie': species_name}
        )
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.
        
        Returns:
            Dictionary with collection stats
        """
        try:
            count = self.collection.count()
            metadata = self.collection.metadata
            
            return {
                'name': self.collection_name,
                'count': count,
                'metadata': metadata
            }
        except Exception as e:
            logger.error(f"RAGEngine: Error getting stats: {e}")
            return {
                'name': self.collection_name,
                'count': 0,
                'error': str(e)
            }
