"""
Analysis Agent: Calculates bioacoustic metrics and generates embeddings.
"""
import logging
import numpy as np
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def analyze(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze audio features and generate bioacoustic metrics.
    
    Args:
        state: Current SpeciesState with audio_features
    
    Returns:
        Updated state with analysis_metrics and embeddings
    """
    logger.info("AnalysisAgent: Starting bioacoustic analysis")
    
    audio_features = state.get('audio_features', {})
    translation = state.get('translation', '')
    mode = state.get('mode', 'demo')
    
    # Calculate bioacoustic metrics
    metrics = {}
    
    if audio_features:
        # Shannon entropy from audio features
        duration = audio_features.get('duration_s', 0)
        snr = audio_features.get('snr_db', 0)
        spectral_centroid = audio_features.get('spectral_centroid_hz', 0)
        
        # Calculate Shannon entropy estimate (simplified)
        shannon_entropy = _calculate_shannon_entropy(audio_features)
        
        # Frequency peak in kHz
        frequency_peak_khz = spectral_centroid / 1000.0
        
        # Complexity index (heuristic based on SNR and entropy)
        complexity_index = _calculate_complexity_index(snr, shannon_entropy, duration)
        
        metrics = {
            'shannon_entropy': shannon_entropy,
            'frequency_peak_khz': frequency_peak_khz,
            'complexity_index': complexity_index,
            'duration_s': duration,
            'snr_db': snr
        }
        
        logger.info(f"AnalysisAgent: Metrics - entropy: {shannon_entropy:.2f}, "
                   f"complexity: {complexity_index:.2f}, peak freq: {frequency_peak_khz:.2f} kHz")
    else:
        # No audio features, generate synthetic metrics for demo
        if mode == 'demo':
            metrics = _generate_synthetic_metrics()
            logger.info("AnalysisAgent: Generated synthetic metrics (demo mode)")
        else:
            logger.warning("AnalysisAgent: No audio features available")
    
    # Generate text embeddings (placeholder for now)
    embeddings = _generate_embeddings(translation, mode)
    
    return {
        **state,
        'analysis_metrics': metrics,
        'embeddings': embeddings
    }


def _calculate_shannon_entropy(audio_features: Dict[str, Any]) -> float:
    """
    Calculate Shannon entropy estimate from audio features.
    
    Shannon entropy measures the information content/complexity of the signal.
    
    Args:
        audio_features: Audio feature dictionary
    
    Returns:
        Shannon entropy value
    """
    # Use SNR and spectral characteristics as proxy for entropy
    snr = audio_features.get('snr_db', 15)
    duration = audio_features.get('duration_s', 1)
    
    # Simple entropy estimate: higher SNR and longer duration = higher entropy
    # Normalized to 0-10 range
    entropy = (snr / 60.0) * 5 + (min(duration, 10) / 10.0) * 5
    
    return float(entropy)


def _calculate_complexity_index(snr: float, entropy: float, duration: float) -> float:
    """
    Calculate complexity index combining multiple metrics.
    
    Args:
        snr: Signal-to-noise ratio
        entropy: Shannon entropy
        duration: Signal duration
    
    Returns:
        Complexity index (0-100)
    """
    # Weighted combination
    # High SNR, high entropy, moderate duration = high complexity
    snr_component = (snr / 60.0) * 40  # Max 40 points
    entropy_component = (entropy / 10.0) * 40  # Max 40 points
    duration_component = (min(duration, 5) / 5.0) * 20  # Max 20 points
    
    complexity = snr_component + entropy_component + duration_component
    
    return float(min(100, complexity))


def _generate_synthetic_metrics() -> Dict[str, Any]:
    """
    Generate synthetic bioacoustic metrics for demo mode.
    
    Returns:
        Dictionary of synthetic metrics
    """
    return {
        'shannon_entropy': 6.5,
        'frequency_peak_khz': 8.2,
        'complexity_index': 72.5,
        'duration_s': 2.3,
        'snr_db': 18.5
    }


def _generate_embeddings(text: str, mode: str) -> List[float]:
    """
    Generate text embeddings for RAG retrieval.
    
    For now, returns empty list as placeholder. 
    Will be enhanced with actual embedding model in future.
    
    Args:
        text: Text to embed
        mode: Operating mode
    
    Returns:
        List of embedding values (empty for now)
    """
    # Placeholder - in production would use sentence-transformers
    # from sentence_transformers import SentenceTransformer
    # model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    # embeddings = model.encode(text)
    # return embeddings.tolist()
    
    logger.debug("AnalysisAgent: Embedding generation is placeholder (returns empty list)")
    return []
