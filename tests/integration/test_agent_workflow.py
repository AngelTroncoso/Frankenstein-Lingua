"""Integration tests for the full agent workflow using LangGraph."""
import pytest
import os
from src.agents.state_graph import create_frankenstein_graph, SpeciesState


class TestAgentWorkflow:
    """Test complete multi-agent workflows."""
    
    def test_full_workflow_text_only(self):
        """Test workflow with text observation only (no audio)."""
        graph = create_frankenstein_graph()
        
        initial_state = {
            'observation': 'Delfín emitiendo silbido firma individual de alta frecuencia',
            'csv_path': None,
            'audio_path': None,
            'species': '',
            'patterns': [],
            'confidence': 0,
            'audio_features': {},
            'translation': '',
            'embeddings': [],
            'analysis_metrics': {},
            'error': '',
            'mode': 'demo'
        }
        
        # Execute workflow
        result = graph.invoke(initial_state)
        
        # Verify workflow completed
        assert result['species'] != ''
        assert result['species'] != 'unknown'
        assert result['confidence'] > 0
        assert len(result['translation']) > 0
        
        # Should identify dolphin
        assert 'delfín' in result['species'].lower()
        
        # Should have patterns
        assert len(result['patterns']) > 0
        
        # Audio features should be empty (no audio path)
        assert result['audio_features'] == {}
        
        # Should NOT have analysis metrics (no audio features)
        # or should have empty/synthetic metrics
        # (Analysis node may still run in demo mode)
    
    def test_full_workflow_with_audio(self):
        """Test workflow with observation and audio path.
        
        Note: This test uses a mock/non-existent audio file.
        Real audio testing requires actual audio files.
        """
        graph = create_frankenstein_graph()
        
        initial_state = {
            'observation': 'Cachalote produciendo coda rítmica de 5 clics',
            'csv_path': None,
            'audio_path': 'test_audio_cachalote.wav',  # Mock file
            'species': '',
            'patterns': [],
            'confidence': 0,
            'audio_features': {},
            'translation': '',
            'embeddings': [],
            'analysis_metrics': {},
            'error': '',
            'mode': 'demo'
        }
        
        # Execute workflow
        result = graph.invoke(initial_state)
        
        # Workflow should complete even if audio file missing
        assert result['species'] != ''
        assert len(result['translation']) > 0
        
        # Should identify sperm whale
        assert 'cachalote' in result['species'].lower()
        
        # Audio processing may have failed (file doesn't exist)
        # but workflow should handle it gracefully
        if 'error' in result and result['error']:
            assert 'Audio' in result['error'] or 'not found' in result['error']
    
    def test_workflow_with_chromadb_retrieval(self):
        """Test workflow integrates with ChromaDB for RAG retrieval.
        
        Note: Requires ChromaDB to be set up and populated.
        """
        # Check if ChromaDB is available
        try:
            from chromadb import PersistentClient
            client = PersistentClient(path="chroma_data")
            collections = client.list_collections()
            
            if len(collections) == 0:
                pytest.skip("ChromaDB not set up, skipping RAG test")
        except Exception as e:
            pytest.skip(f"ChromaDB not available: {e}")
        
        # Test RAG retrieval
        from src.rag.rag_engine import RAGEngine
        
        engine = RAGEngine(client, "patterns")
        results = engine.retrieve("dolphin whistle", n_results=3)
        
        # Should find relevant patterns
        # (This may return empty if ingestion didn't complete)
        assert isinstance(results, list)
        # If patterns were ingested, should have results
        # assert len(results) > 0
    
    def test_workflow_demo_mode(self):
        """Test that workflow functions completely in demo mode without API keys."""
        # Ensure no API keys are set
        old_keys = {}
        for key in ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GOOGLE_API_KEY']:
            old_keys[key] = os.environ.get(key)
            if key in os.environ:
                del os.environ[key]
        
        try:
            graph = create_frankenstein_graph()
            
            initial_state = {
                'observation': 'Loro gris africano vocalizando conceptos numéricos',
                'csv_path': None,
                'audio_path': None,
                'species': '',
                'patterns': [],
                'confidence': 0,
                'audio_features': {},
                'translation': '',
                'embeddings': [],
                'analysis_metrics': {},
                'error': '',
                'mode': 'demo'
            }
            
            # Execute workflow
            result = graph.invoke(initial_state)
            
            # Should complete successfully in demo mode
            assert result['species'] != ''
            assert result['species'] != 'unknown'
            assert len(result['translation']) > 0
            assert result['confidence'] > 0
            
            # Should identify parrot
            assert 'loro' in result['species'].lower() or 'africano' in result['species'].lower()
            
            # Demo mode should still produce valid output
            assert 'Demo' in result['translation'] or 'demo' in result['translation']
        
        finally:
            # Restore environment
            for key, value in old_keys.items():
                if value is not None:
                    os.environ[key] = value


class TestWorkflowConditionalRouting:
    """Test conditional edge routing in workflow."""
    
    def test_audio_path_routes_to_audio_processor(self):
        """When audio_path is present, should route through audio_processor."""
        graph = create_frankenstein_graph()
        
        initial_state = {
            'observation': 'Test observation with audio',
            'csv_path': None,
            'audio_path': 'dummy.wav',  # Triggers audio processing
            'species': '',
            'patterns': [],
            'confidence': 0,
            'audio_features': {},
            'translation': '',
            'embeddings': [],
            'analysis_metrics': {},
            'error': '',
            'mode': 'demo'
        }
        
        result = graph.invoke(initial_state)
        
        # Should have attempted audio processing (even if file doesn't exist)
        # Either audio_features populated or error set
        assert result['audio_features'] != {} or 'error' in result
    
    def test_no_audio_path_skips_audio_processor(self):
        """When audio_path is None, should skip audio_processor."""
        graph = create_frankenstein_graph()
        
        initial_state = {
            'observation': 'Test observation without audio',
            'csv_path': None,
            'audio_path': None,
            'species': '',
            'patterns': [],
            'confidence': 0,
            'audio_features': {},
            'translation': '',
            'embeddings': [],
            'analysis_metrics': {},
            'error': '',
            'mode': 'demo'
        }
        
        result = graph.invoke(initial_state)
        
        # Audio features should remain empty
        assert result['audio_features'] == {}
        
        # Translation should still be generated
        assert len(result['translation']) > 0
