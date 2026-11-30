"""
Audio Processor Agent: Extracts and validates audio features.
"""
import logging
import os
import numpy as np
from typing import Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


def process_audio(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process audio file and extract bioacoustic features.
    
    Args:
        state: Current SpeciesState with audio_path
    
    Returns:
        Updated state with audio_features and adjusted confidence
    """
    logger.info("AudioProcessorAgent: Starting audio processing")
    
    audio_path = state.get('audio_path')
    confidence = state.get('confidence', 60)
    
    if not audio_path:
        logger.warning("AudioProcessorAgent: No audio path provided, skipping")
        return {
            **state,
            'audio_features': {}
        }
    
    # Check if file exists
    if not os.path.exists(audio_path):
        logger.error(f"AudioProcessorAgent: Audio file not found: {audio_path}")
        return {
            **state,
            'audio_features': {},
            'error': f'Audio file not found: {audio_path}'
        }
    
    try:
        # Validate audio file
        is_valid, validation_msg = validate_audio_file(audio_path)
        if not is_valid:
            logger.warning(f"AudioProcessorAgent: Audio validation failed: {validation_msg}")
            return {
                **state,
                'audio_features': {},
                'error': validation_msg
            }
        
        # Load and extract features
        from src.audio.analyzer import AudioAnalyzer
        analyzer = AudioAnalyzer()
        
        audio, sr = analyzer.load_audio(audio_path)
        features = analyzer.extract_features(audio, sr)
        
        # Calculate additional metrics for state
        duration_s = len(audio) / sr
        
        # Calculate SNR (Signal-to-Noise Ratio) estimate
        snr_db = _estimate_snr(audio)
        
        # Calculate dominant frequency
        spectral_centroid_mean = float(np.mean(features['spectral_centroid']))
        
        # Build audio features dict for state
        audio_features = {
            'duration_s': duration_s,
            'sample_rate': sr,
            'snr_db': snr_db,
            'spectral_centroid_hz': spectral_centroid_mean,
            'mfcc_shape': features['mfcc'].shape,
            'has_mel_spectrogram': True
        }
        
        # Adjust confidence based on audio quality
        if snr_db > 20:
            confidence = min(100, confidence + 10)
            logger.info("AudioProcessorAgent: High SNR, confidence +10")
        elif snr_db < 10:
            confidence = max(0, confidence - 5)
            logger.info("AudioProcessorAgent: Low SNR, confidence -5")
        
        logger.info(f"AudioProcessorAgent: Extracted features, SNR: {snr_db:.1f} dB, duration: {duration_s:.2f}s")
        
        return {
            **state,
            'audio_features': audio_features,
            'confidence': confidence
        }
        
    except Exception as e:
        logger.error(f"AudioProcessorAgent: Error processing audio: {e}")
        return {
            **state,
            'audio_features': {},
            'error': f'Audio processing error: {str(e)}'
        }


def validate_audio_file(file_path: str) -> tuple[bool, str]:
    """
    Validate audio file format and basic properties.
    
    Args:
        file_path: Path to audio file
    
    Returns:
        Tuple of (is_valid, message)
    """
    path = Path(file_path)
    
    # Check existence
    if not path.exists():
        return False, "File does not exist"
    
    # Check extension
    valid_extensions = {'.wav', '.mp3', '.flac', '.ogg', '.m4a'}
    if path.suffix.lower() not in valid_extensions:
        return False, f"Unsupported format. Supported: {', '.join(valid_extensions)}"
    
    # Check file size (not too small, not too large)
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb < 0.001:
        return False, "File too small (< 1 KB)"
    if size_mb > 100:
        return False, "File too large (> 100 MB)"
    
    return True, "Valid"


def _estimate_snr(audio: np.ndarray) -> float:
    """
    Estimate Signal-to-Noise Ratio in dB.
    
    Uses a simple heuristic: compares peak energy to background noise floor.
    
    Args:
        audio: Audio time series
    
    Returns:
        SNR estimate in dB
    """
    # Calculate RMS energy in windows
    window_size = 1024
    num_windows = len(audio) // window_size
    
    if num_windows < 2:
        # Too short, return default
        return 15.0
    
    rms_values = []
    for i in range(num_windows):
        window = audio[i * window_size:(i + 1) * window_size]
        rms = np.sqrt(np.mean(window ** 2))
        rms_values.append(rms)
    
    rms_values = np.array(rms_values)
    
    # Assume noise floor is the bottom 20th percentile
    noise_floor = np.percentile(rms_values, 20)
    
    # Signal is the top 80th percentile
    signal_level = np.percentile(rms_values, 80)
    
    # Avoid log of zero
    if noise_floor < 1e-10:
        noise_floor = 1e-10
    
    # Calculate SNR in dB
    snr_db = 20 * np.log10(signal_level / noise_floor)
    
    # Clamp to reasonable range
    snr_db = max(0, min(60, snr_db))
    
    return float(snr_db)
