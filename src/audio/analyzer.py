"""Audio feature extraction using librosa for bioacoustic analysis."""

import numpy as np
import librosa
from typing import Dict, Tuple, Any


class AudioAnalyzer:
    """Analyzes audio files and extracts bioacoustic features."""

    def load_audio(self, file_path: str, sr: int = 22050) -> Tuple[np.ndarray, int]:
        """
        Load audio file supporting WAV/MP3/FLAC/OGG formats.

        Args:
            file_path: Path to audio file
            sr: Target sample rate (default 22050 Hz)

        Returns:
            Tuple of (audio_array, sample_rate)

        Raises:
            RuntimeError: If file cannot be loaded
        """
        try:
            audio, sample_rate = librosa.load(file_path, sr=sr)
            return audio, sample_rate
        except Exception as e:
            raise RuntimeError(f"Failed to load audio file: {str(e)}")

    def extract_features(self, audio: np.ndarray, sr: int = 22050) -> Dict[str, Any]:
        """
        Extract comprehensive audio features for bioacoustic analysis.

        Args:
            audio: Audio time series array
            sr: Sample rate

        Returns:
            Dictionary containing:
                - mfcc: Mel-frequency cepstral coefficients (13 x time_frames)
                - spectral_centroid: Spectral centroid over time
                - spectral_rolloff: Spectral rolloff frequency over time
                - zero_crossing_rate: Zero-crossing rate over time
                - chroma_stft: Chromagram from short-time Fourier transform
                - mel_spectrogram: Mel-scaled spectrogram
        """
        features = {}

        # MFCC - 13 coefficients
        features["mfcc"] = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)

        # Spectral features
        features["spectral_centroid"] = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]

        features["spectral_rolloff"] = librosa.feature.spectral_rolloff(y=audio, sr=sr)[0]

        features["zero_crossing_rate"] = librosa.feature.zero_crossing_rate(audio)[0]

        # Chroma features
        features["chroma_stft"] = librosa.feature.chroma_stft(y=audio, sr=sr)

        # Mel spectrogram
        features["mel_spectrogram"] = librosa.feature.melspectrogram(y=audio, sr=sr)

        return features

    def generate_mel_spectrogram(
        self, audio: np.ndarray, sr: int = 22050, n_mels: int = 128
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Generate mel-scaled spectrogram for visualization.

        Args:
            audio: Audio time series array
            sr: Sample rate
            n_mels: Number of mel bands

        Returns:
            Tuple of (times, frequencies, spectrogram_db):
                - times: Time axis values
                - frequencies: Frequency axis values (mel scale)
                - spectrogram_db: Power spectrogram in dB
        """
        # Compute mel spectrogram
        mel_spec = librosa.feature.melspectrogram(y=audio, sr=sr, n_mels=n_mels)

        # Convert to dB scale
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)

        # Generate time and frequency axes
        times = librosa.frames_to_time(np.arange(mel_spec.shape[1]), sr=sr)

        frequencies = librosa.mel_frequencies(n_mels=n_mels)

        return times, frequencies, mel_spec_db
