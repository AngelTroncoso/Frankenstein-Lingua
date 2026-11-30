"""Unit tests for individual agents."""
import pytest
from src.agents.decoder_agent import decode
from src.agents.translator_agent import translate
from src.agents.audio_processor_agent import process_audio, validate_audio_file
from src.agents.analysis_agent import analyze


class TestDecoderAgent:
    """Test decoder agent species identification."""
    
    def test_decoder_identifies_dolphin(self):
        """Decoder should identify dolphin from observation."""
        state = {
            'observation': 'Delfín emitiendo un silbido firma individual',
            'mode': 'demo'
        }
        
        result = decode(state)
        
        assert result['species'] == 'delfín'
        assert len(result['patterns']) > 0
        assert result['confidence'] > 0
    
    def test_decoder_identifies_cachalote(self):
        """Decoder should identify sperm whale from observation."""
        state = {
            'observation': 'Cachalote produciendo coda rítmica de clics',
            'mode': 'demo'
        }
        
        result = decode(state)
        
        assert result['species'] == 'cachalote'
        assert len(result['patterns']) > 0
        assert result['confidence'] > 70
    
    def test_decoder_identifies_bonobo(self):
        """Decoder should identify bonobo from observation."""
        state = {
            'observation': 'Bonobo vocalizando con secuencia de peeps modulados',
            'mode': 'demo'
        }
        
        result = decode(state)
        
        assert result['species'] == 'bonobo'
        assert result['confidence'] > 0
    
    def test_decoder_handles_empty_observation(self):
        """Decoder should handle empty observation gracefully."""
        state = {
            'observation': '',
            'mode': 'demo'
        }
        
        result = decode(state)
        
        assert result['species'] == 'unknown'
        assert 'error' in result
        assert result['confidence'] == 0
    
    def test_decoder_defaults_to_animal(self):
        """Decoder should default to 'animal' for unrecognized species."""
        state = {
            'observation': 'Unknown animal making sounds',
            'mode': 'demo'
        }
        
        result = decode(state)
        
        assert result['species'] == 'animal'


class TestTranslatorAgent:
    """Test translator agent."""
    
    def test_translator_generates_text(self):
        """Translator should generate human-readable text."""
        state = {
            'species': 'delfín',
            'patterns': [{
                'especie': 'delfín',
                'familia': 'cetáceos',
                'señal': 'silbido firma',
                'significado': 'identidad personal',
                'confianza_base': 92,
                'fuente': 'Janik & Sayigh, 2013'
            }],
            'observation': 'Delfín emitiendo silbido',
            'mode': 'demo',
            'audio_features': {}
        }
        
        result = translate(state)
        
        assert 'translation' in result
        assert len(result['translation']) > 50
        assert 'delfín' in result['translation'].lower() or 'dolphin' in result['translation'].lower()
    
    def test_translator_includes_audio_features(self):
        """Translator should include audio analysis when available."""
        state = {
            'species': 'cachalote',
            'patterns': [],
            'observation': 'Cachalote coda',
            'mode': 'demo',
            'audio_features': {
                'snr_db': 22.5,
                'duration_s': 3.2
            }
        }
        
        result = translate(state)
        
        assert 'translation' in result
        # Should mention audio features
        translation = result['translation']
        assert '22.5' in translation or 'snr' in translation.lower() or 'audio' in translation.lower()
    
    def test_translator_handles_no_patterns(self):
        """Translator should handle missing patterns."""
        state = {
            'species': 'unknown',
            'patterns': [],
            'observation': 'Mystery animal',
            'mode': 'demo',
            'audio_features': {}
        }
        
        result = translate(state)
        
        assert 'translation' in result
        assert len(result['translation']) > 0


class TestAudioProcessorAgent:
    """Test audio processor agent."""
    
    def test_audio_processor_skips_when_no_audio(self):
        """Audio processor should skip when no audio path provided."""
        state = {
            'audio_path': None,
            'confidence': 60
        }
        
        result = process_audio(state)
        
        assert result['audio_features'] == {}
        assert result['confidence'] == 60
    
    def test_audio_processor_handles_missing_file(self):
        """Audio processor should handle missing file gracefully."""
        state = {
            'audio_path': 'nonexistent_file.wav',
            'confidence': 60
        }
        
        result = process_audio(state)
        
        assert result['audio_features'] == {}
        assert 'error' in result
    
    def test_validate_audio_file_format(self):
        """Validation should check file format."""
        # Test checks format when file doesn't exist
        # Validation checks existence first, so unsupported formats also return "File does not exist"
        is_valid, msg = validate_audio_file('test.wav')
        assert not is_valid  # File doesn't exist
        assert 'does not exist' in msg
        
        # Create a temporary file with wrong extension to test format check
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            temp_path = f.name
        
        try:
            is_valid, msg = validate_audio_file(temp_path)
            assert not is_valid
            assert 'Unsupported format' in msg
        finally:
            import os
            os.unlink(temp_path)
    
    def test_audio_processor_adjusts_confidence_on_high_snr(self):
        """Audio processor should increase confidence for high SNR.
        
        This test is conceptual since we need a real audio file.
        """
        # Would need real audio file to test SNR adjustment
        # Tested in integration tests with actual audio
        pass


class TestAnalysisAgent:
    """Test analysis agent."""
    
    def test_analysis_agent_calculates_metrics(self):
        """Analysis agent should calculate bioacoustic metrics."""
        state = {
            'audio_features': {
                'duration_s': 2.5,
                'snr_db': 18.0,
                'spectral_centroid_hz': 8200
            },
            'translation': 'Dolphin signature whistle',
            'mode': 'demo'
        }
        
        result = analyze(state)
        
        assert 'analysis_metrics' in result
        metrics = result['analysis_metrics']
        
        assert 'shannon_entropy' in metrics
        assert 'frequency_peak_khz' in metrics
        assert 'complexity_index' in metrics
        assert metrics['frequency_peak_khz'] > 0
    
    def test_analysis_agent_generates_synthetic_metrics_in_demo(self):
        """Analysis agent should generate synthetic metrics in demo mode."""
        state = {
            'audio_features': {},
            'translation': 'Test translation',
            'mode': 'demo'
        }
        
        result = analyze(state)
        
        assert 'analysis_metrics' in result
        metrics = result['analysis_metrics']
        
        # Should have synthetic metrics
        assert 'shannon_entropy' in metrics
        assert 'complexity_index' in metrics
    
    def test_agents_handle_errors_gracefully(self):
        """All agents should handle malformed state gracefully."""
        # Decoder with minimal state
        decoder_result = decode({})
        assert 'species' in decoder_result
        
        # Translator with minimal state
        translator_result = translate({})
        assert 'translation' in translator_result
        
        # Audio processor with minimal state
        audio_result = process_audio({})
        assert 'audio_features' in audio_result
        
        # Analysis with minimal state
        analysis_result = analyze({})
        assert 'analysis_metrics' in analysis_result
