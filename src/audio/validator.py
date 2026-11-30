"""Audio file validation for bioacoustic uploads."""

import os
import mimetypes
from typing import Tuple
import soundfile as sf


def validate_audio_file(
    file_path: str, max_size_mb: float = 10, min_duration_s: float = 0.1, max_duration_s: float = 60
) -> Tuple[bool, str]:
    """
    Validate audio file format, size, and duration constraints.

    Args:
        file_path: Path to audio file
        max_size_mb: Maximum file size in megabytes (default 10MB)
        min_duration_s: Minimum duration in seconds (default 0.1s)
        max_duration_s: Maximum duration in seconds (default 60s)

    Returns:
        Tuple of (valid: bool, error_message: str)
        If valid, error_message is empty string
    """
    # Check if file exists
    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}"

    # Check file format using mimetypes
    mime_type, _ = mimetypes.guess_type(file_path)
    valid_formats = [
        "audio/wav",
        "audio/x-wav",
        "audio/mpeg",
        "audio/mp3",
        "audio/flac",
        "audio/ogg",
        "audio/x-flac",
    ]

    # Also check by extension as backup
    valid_extensions = [".wav", ".mp3", ".flac", ".ogg"]
    file_extension = os.path.splitext(file_path)[1].lower()

    if mime_type not in valid_formats and file_extension not in valid_extensions:
        return False, (
            f"Invalid audio format. Supported formats: "
            f"WAV, MP3, FLAC, OGG. Got: {mime_type or file_extension}"
        )

    # Check file size
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > max_size_mb:
        return False, (f"File size {file_size_mb:.2f}MB exceeds " f"maximum {max_size_mb}MB")

    # Check duration using soundfile
    try:
        info = sf.info(file_path)
        duration = info.duration

        if duration < min_duration_s:
            return False, (f"Audio duration {duration:.2f}s is below " f"minimum {min_duration_s}s")

        if duration > max_duration_s:
            return False, (f"Audio duration {duration:.2f}s exceeds " f"maximum {max_duration_s}s")

    except Exception as e:
        return False, f"Failed to read audio file metadata: {str(e)}"

    return True, ""
