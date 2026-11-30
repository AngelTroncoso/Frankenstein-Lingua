"""Generate synthetic audio fixtures for testing."""

import numpy as np
from scipy.io import wavfile
from scipy import signal
import os

# Create fixtures directory if it doesn't exist
os.makedirs('audio', exist_ok=True)

SAMPLE_RATE = 22050


def generate_sine_wave():
    """Generate a 1-second 440Hz sine wave (A4 note)."""
    duration = 1.0
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    frequency = 440  # A4 note
    audio = np.sin(2 * np.pi * frequency * t)
    # Convert to int16
    audio_int16 = np.int16(audio * 32767)
    wavfile.write('audio/sine_wave_440hz.wav', SAMPLE_RATE, audio_int16)
    print("✓ Created sine_wave_440hz.wav")


def generate_dolphin_whistle():
    """Generate a 2-second synthetic FM sweep (8-15 kHz dolphin whistle)."""
    duration = 2.0
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    # Frequency modulation sweep from 8kHz to 15kHz
    f_start = 8000
    f_end = 15000
    # Instantaneous frequency changes linearly
    chirp = signal.chirp(t, f_start, duration, f_end, method='linear')
    # Apply envelope to make it more natural
    envelope = np.exp(-0.5 * ((t - duration/2) / (duration/4))**2)
    audio = chirp * envelope * 0.5
    audio_int16 = np.int16(audio * 32767)
    wavfile.write('audio/dolphin_whistle_mock.wav', SAMPLE_RATE, audio_int16)
    print("✓ Created dolphin_whistle_mock.wav")


def generate_short_clip():
    """Generate a very short 0.05s clip for testing minimum duration."""
    duration = 0.05
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    frequency = 1000
    audio = np.sin(2 * np.pi * frequency * t)
    audio_int16 = np.int16(audio * 32767)
    wavfile.write('audio/short_clip.wav', SAMPLE_RATE, audio_int16)
    print("✓ Created short_clip.wav")


def generate_silent():
    """Generate a 1-second silent audio (all zeros)."""
    duration = 1.0
    audio = np.zeros(int(SAMPLE_RATE * duration))
    audio_int16 = np.int16(audio)
    wavfile.write('audio/silent.wav', SAMPLE_RATE, audio_int16)
    print("✓ Created silent.wav")


if __name__ == "__main__":
    print("Generating audio test fixtures...")
    generate_sine_wave()
    generate_dolphin_whistle()
    generate_short_clip()
    generate_silent()
    print("\nAll fixtures generated successfully in tests/fixtures/audio/")
