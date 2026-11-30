"""Unit tests for audio file validator."""

import pytest
import tempfile
import os
from scipy.io import wavfile
import numpy as np
from unittest.mock import patch

from src.audio.validator import validate_audio_file


@pytest.fixture
def test_audio_dir():
    """Get the absolute path to test audio fixtures."""
    return os.path.join(os.path.dirname(__file__), "..", "fixtures", "audio")


@pytest.fixture
def valid_wav_path(test_audio_dir):
    """Path to a valid WAV file."""
    return os.path.join(test_audio_dir, "sine_wave_440hz.wav")


@pytest.fixture
def valid_short_wav(test_audio_dir):
    """Path to a valid short WAV file."""
    return os.path.join(test_audio_dir, "dolphin_whistle_mock.wav")


@pytest.fixture
def too_short_wav(test_audio_dir):
    """Path to a WAV file that's too short."""
    return os.path.join(test_audio_dir, "short_clip.wav")


def test_validate_wav_success(valid_wav_path):
    """Test validation of a valid WAV file."""
    valid, error = validate_audio_file(valid_wav_path)
    
    assert valid is True
    assert error == ""


def test_validate_mp3_success():
    """Test validation accepts MP3 format (by extension check)."""
    # Create a temporary file with .mp3 extension
    # We'll create a valid WAV but name it .mp3 for extension testing
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
        # Write a minimal valid audio file
        sr = 22050
        duration = 1.0
        t = np.linspace(0, duration, int(sr * duration))
        audio = np.sin(2 * np.pi * 440 * t)
        audio_int16 = np.int16(audio * 32767)
        
        # Save as WAV format but with .mp3 extension for testing
        wavfile.write(f.name, sr, audio_int16)
        temp_path = f.name
    
    try:
        # Should pass format check due to .mp3 extension
        # Note: This tests the extension fallback in validator
        valid, error = validate_audio_file(temp_path)
        # May fail on duration check if soundfile can't read it,
        # but should pass format check
        assert "Invalid audio format" not in error
    finally:
        os.unlink(temp_path)


def test_validate_invalid_format_fails():
    """Test that invalid file format is rejected."""
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
        f.write(b"This is not an audio file")
        temp_path = f.name
    
    try:
        valid, error = validate_audio_file(temp_path)
        assert valid is False
        assert "Invalid audio format" in error
    finally:
        os.unlink(temp_path)


def test_validate_oversized_file_fails(valid_wav_path):
    """Test that oversized file is rejected (mock file size)."""
    # Mock os.path.getsize to return a size larger than limit
    max_size_mb = 1  # Set a small limit
    large_size_bytes = int((max_size_mb + 1) * 1024 * 1024)
    
    with patch('os.path.getsize', return_value=large_size_bytes):
        valid, error = validate_audio_file(valid_wav_path, max_size_mb=max_size_mb)
        
        assert valid is False
        assert "exceeds maximum" in error
        assert str(max_size_mb) in error


def test_validate_too_short_duration_fails(too_short_wav):
    """Test that audio shorter than minimum duration is rejected."""
    min_duration = 0.1  # 100ms minimum
    
    valid, error = validate_audio_file(
        too_short_wav,
        min_duration_s=min_duration
    )
    
    assert valid is False
    assert "below minimum" in error


def test_validate_too_long_duration_fails(valid_wav_path):
    """Test that audio longer than maximum duration is rejected."""
    max_duration = 0.5  # Set a very short maximum (0.5 seconds)
    
    valid, error = validate_audio_file(
        valid_wav_path,
        max_duration_s=max_duration
    )
    
    assert valid is False
    assert "exceeds maximum" in error


def test_validate_nonexistent_file_fails():
    """Test that non-existent file is rejected."""
    valid, error = validate_audio_file("/nonexistent/path/to/file.wav")
    
    assert valid is False
    assert "File not found" in error
