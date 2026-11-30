"""Unit tests for RAG Engine."""
import pytest
from unittest.mock import Mock, MagicMock
from src.rag.rag_engine import RAGEngine


class TestRAGEngine:
    """Test RAG Engine retrieval and document management."""
    
    @pytest.fixture
    def mock_client(self):
        """Create a mock ChromaDB client."""
        client = Mock()
        collection = Mock()
        collection.name = "test_collection"
        collection.count.return_value = 10
        client.get_collection.return_value = collection
        return client
    
    @pytest.fixture
    def mock_collection(self, mock_client):
        """Get the mock collection."""
        return mock_client.get_collection("test_collection")
    
    @pytest.fixture
    def rag_engine(self, mock_client):
        """Create RAGEngine with mock client."""
        return RAGEngine(mock_client, "test_collection")
    
    def test_rag_engine_initialization(self, mock_client):
        """RAG engine should initialize with collection."""
        engine = RAGEngine(mock_client, "test_collection")
        
        assert engine.collection_name == "test_collection"
        assert engine.collection is not None
        mock_client.get_collection.assert_called_once_with("test_collection")
    
    def test_retrieve_similar_patterns(self, rag_engine, mock_collection):
        """RAG should retrieve semantically similar patterns."""
        # Mock query response
        mock_collection.query.return_value = {
            'ids': [['pattern_1', 'pattern_2']],
            'documents': [['Dolphin whistle pattern', 'Dolphin click train']],
            'metadatas': [[
                {'especie': 'delfín', 'familia': 'cetáceos'},
                {'especie': 'delfín', 'familia': 'cetáceos'}
            ]],
            'distances': [[0.2, 0.4]]
        }
        
        results = rag_engine.retrieve("dolphin whistle", n_results=2)
        
        assert len(results) == 2
        assert results[0]['id'] == 'pattern_1'
        assert 'Dolphin whistle' in results[0]['document']
        assert results[0]['metadata']['especie'] == 'delfín'
        assert results[0]['distance'] == 0.2
        
        mock_collection.query.assert_called_once()
    
    def test_search_by_species(self, rag_engine, mock_collection):
        """RAG should filter search by species."""
        # Mock get response for species-specific search
        mock_collection.get.return_value = {
            'ids': ['pattern_3', 'pattern_4'],
            'documents': ['Cachalote coda', 'Cachalote identity'],
            'metadatas': [
                {'especie': 'cachalote', 'familia': 'cetáceos'},
                {'especie': 'cachalote', 'familia': 'cetáceos'}
            ]
        }
        
        results = rag_engine.search_by_species("cachalote", n_results=5)
        
        assert len(results) == 2
        assert results[0]['metadata']['especie'] == 'cachalote'
        
        mock_collection.get.assert_called_once()
    
    def test_add_document(self, rag_engine, mock_collection):
        """RAG should add new documents to collection."""
        text = "New bioacoustic pattern discovered"
        metadata = {
            'especie': 'orca',
            'familia': 'cetáceos',
            'confianza_base': 85
        }
        
        success = rag_engine.add_document(text, metadata, doc_id="new_pattern_1")
        
        assert success is True
        mock_collection.add.assert_called_once()
        
        call_args = mock_collection.add.call_args
        assert call_args[1]['documents'] == [text]
        assert call_args[1]['metadatas'] == [metadata]
        assert call_args[1]['ids'] == ["new_pattern_1"]
    
    def test_metadata_filtering(self, rag_engine, mock_collection):
        """RAG should support metadata filtering in queries."""
        mock_collection.query.return_value = {
            'ids': [['pattern_5']],
            'documents': [['Cetacean vocalization']],
            'metadatas': [[{'familia': 'cetáceos'}]],
            'distances': [[0.3]]
        }
        
        results = rag_engine.retrieve(
            "whale sound",
            n_results=5,
            metadata_filter={'familia': 'cetáceos'}
        )
        
        assert len(results) == 1
        assert results[0]['metadata']['familia'] == 'cetáceos'
        
        # Verify metadata filter was passed
        call_args = mock_collection.query.call_args
        assert 'where' in call_args[1]
        assert call_args[1]['where'] == {'familia': 'cetáceos'}
    
    def test_empty_query_returns_nothing(self, rag_engine):
        """RAG should return empty list for empty query."""
        results = rag_engine.retrieve("", n_results=5)
        
        assert results == []
        
        results = rag_engine.retrieve("   ", n_results=5)
        
        assert results == []
    
    def test_collection_stats(self, rag_engine, mock_collection):
        """RAG should provide collection statistics."""
        mock_collection.count.return_value = 42
        mock_collection.metadata = {'description': 'Test collection'}
        
        stats = rag_engine.get_collection_stats()
        
        assert stats['name'] == 'test_collection'
        assert stats['count'] == 42
        assert 'metadata' in stats
        assert stats['metadata']['description'] == 'Test collection'
    
    def test_error_handling_in_retrieve(self, rag_engine, mock_collection):
        """RAG should handle errors gracefully during retrieval."""
        mock_collection.query.side_effect = Exception("Database error")
        
        results = rag_engine.retrieve("test query", n_results=5)
        
        # Should return empty list instead of raising
        assert results == []
    
    def test_error_handling_in_add_document(self, rag_engine, mock_collection):
        """RAG should handle errors gracefully when adding documents."""
        mock_collection.add.side_effect = Exception("Insert failed")
        
        success = rag_engine.add_document("text", {'meta': 'data'})
        
        # Should return False instead of raising
        assert success is False
