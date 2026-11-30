"""Unit tests for AudioAnalyzer class."""

import pytest
import numpy as np
from scipy.io import wavfile
import tempfile
import os

from src.audio.analyzer import AudioAnalyzer


@pytest.fixture
def analyzer():
    """Provide an AudioAnalyzer instance."""
    return AudioAnalyzer()


@pytest.fixture
def test_audio_dir():
    """Get the absolute path to test audio fixtures."""
    return os.path.join(os.path.dirname(__file__), "..", "fixtures", "audio")


@pytest.fixture
def sine_wave_path(test_audio_dir):
    """Path to sine wave test fixture."""
    return os.path.join(test_audio_dir, "sine_wave_440hz.wav")


@pytest.fixture
def dolphin_whistle_path(test_audio_dir):
    """Path to dolphin whistle test fixture."""
    return os.path.join(test_audio_dir, "dolphin_whistle_mock.wav")


@pytest.fixture
def silent_audio_path(test_audio_dir):
    """Path to silent audio test fixture."""
    return os.path.join(test_audio_dir, "silent.wav")


@pytest.fixture
def synthetic_audio():
    """Generate synthetic audio array for testing."""
    sr = 22050
    duration = 1.0
    t = np.linspace(0, duration, int(sr * duration))
    # Simple sine wave at 440 Hz
    audio = np.sin(2 * np.pi * 440 * t)
    return audio, sr


def test_load_audio_wav(analyzer, sine_wave_path):
    """Test loading a valid WAV file."""
    audio, sr = analyzer.load_audio(sine_wave_path)
    
    assert isinstance(audio, np.ndarray)
    assert isinstance(sr, int)
    assert sr == 22050
    assert len(audio) > 0


def test_load_audio_invalid_format(analyzer):
    """Test loading an invalid file format raises error."""
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
        f.write(b"This is not an audio file")
        temp_path = f.name
    
    try:
        with pytest.raises(RuntimeError, match="Failed to load audio file"):
            analyzer.load_audio(temp_path)
    finally:
        os.unlink(temp_path)


def test_extract_features_shape(analyzer, synthetic_audio):
    """Test that MFCC has correct shape (13 coefficients)."""
    audio, sr = synthetic_audio
    features = analyzer.extract_features(audio, sr)
    
    assert 'mfcc' in features
    mfcc = features['mfcc']
    assert mfcc.shape[0] == 13, f"Expected 13 MFCC coefficients, got {mfcc.shape[0]}"
    assert mfcc.shape[1] > 0, "MFCC should have time frames"


def test_extract_features_contains_expected_keys(analyzer, synthetic_audio):
    """Test that all expected feature keys are present."""
    audio, sr = synthetic_audio
    features = analyzer.extract_features(audio, sr)
    
    expected_keys = [
        'mfcc',
        'spectral_centroid',
        'spectral_rolloff',
        'zero_crossing_rate',
        'chroma_stft',
        'mel_spectrogram'
    ]
    
    for key in expected_keys:
        assert key in features, f"Missing feature: {key}"
        assert features[key] is not None
        assert isinstance(features[key], np.ndarray)


def test_generate_mel_spectrogram_shape(analyzer, synthetic_audio):
    """Test mel spectrogram generation returns correct tuple structure."""
    audio, sr = synthetic_audio
    times, frequencies, spectrogram_db = analyzer.generate_mel_spectrogram(
        audio, sr, n_mels=128
    )
    
    assert isinstance(times, np.ndarray)
    assert isinstance(frequencies, np.ndarray)
    assert isinstance(spectrogram_db, np.ndarray)
    
    assert len(frequencies) == 128, "Should have 128 mel bands"
    assert spectrogram_db.shape[0] == 128, "Spectrogram should have 128 frequency bins"


def test_mel_spectrogram_time_frequency_axes(analyzer, synthetic_audio):
    """Test that time and frequency axes have sensible values."""
    audio, sr = synthetic_audio
    times, frequencies, spectrogram_db = analyzer.generate_mel_spectrogram(
        audio, sr
    )
    
    # Time should be monotonically increasing
    assert np.all(np.diff(times) > 0), "Time axis should be increasing"
    
    # Frequencies should be non-negative and increasing (mel scale starts at 0)
    assert np.all(frequencies >= 0), "Frequencies should be non-negative"
    assert np.all(np.diff(frequencies) > 0), "Frequency axis should be increasing"
    
    # Spectrogram should be in dB (negative values expected)
    assert np.min(spectrogram_db) < 0, "dB values should include negatives"


def test_analyzer_with_short_audio(analyzer):
    """Test analyzer with very short audio duration."""
    # Generate 0.1 second of audio
    sr = 22050
    duration = 0.1
    t = np.linspace(0, duration, int(sr * duration))
    audio = np.sin(2 * np.pi * 440 * t)
    
    features = analyzer.extract_features(audio, sr)
    
    assert 'mfcc' in features
    assert features['mfcc'].shape[0] == 13
    # Short audio should still produce some time frames
    assert features['mfcc'].shape[1] > 0


def test_analyzer_with_silent_audio(analyzer, silent_audio_path):
    """Test analyzer with silent audio (all zeros)."""
    audio, sr = analyzer.load_audio(silent_audio_path)
    features = analyzer.extract_features(audio, sr)
    
    # Should still extract features, even if they're low/zero magnitude
    assert 'mfcc' in features
    assert features['mfcc'].shape[0] == 13
    
    # Zero crossing rate for silent audio should be very low
    assert np.mean(features['zero_crossing_rate']) < 0.01
