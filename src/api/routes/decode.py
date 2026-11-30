"""
Decode endpoint - bioacoustic pattern decoding
"""
import os
import tempfile
from typing import Optional
from fastapi import APIRouter, Request, HTTPException, status, UploadFile, File, Form
from fastapi.responses import JSONResponse

from src.api.models import DecodeRequest, DecodeResponse
from src.api.middleware.rate_limit import limiter

router = APIRouter()

# Maximum file size: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/decode", response_model=DecodeResponse)
@limiter.limit("50/minute")
async def decode_signal(
    request: Request,
    observation: str = Form(..., description="Text observation or description"),
    csv_path: Optional[str] = Form(None, description="Optional CSV path"),
    audio_file: Optional[UploadFile] = File(None, description="Optional audio file (WAV/MP3/FLAC, max 10MB)")
) -> DecodeResponse:
    """
    Decode bioacoustic signals from observation text and/or audio file
    
    Returns species identification, detected patterns, and confidence score
    """
    # Validate audio file if provided
    audio_path = None
    if audio_file:
        # Check file size
        content = await audio_file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Audio file too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB"
            )
        
        # Check file format
        allowed_extensions = ['.wav', '.mp3', '.flac']
        file_ext = os.path.splitext(audio_file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid audio format. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(content)
            audio_path = tmp.name
    
    try:
        # TODO: Integrate with decoder_agent.decode() from FEAT-001
        # For now, return demo response
        demo_response = DecodeResponse(
            species="Tursiops truncatus",
            patterns=[
                {
                    "señal": "Silbido de firma",
                    "significado": "Identificación individual",
                    "frecuencia": "8-15 kHz",
                    "confidence": 85
                }
            ],
            confidence=85,
            mode="demo"
        )
        
        return demo_response
        
    finally:
        # Clean up temporary file
        if audio_path and os.path.exists(audio_path):
            try:
                os.unlink(audio_path)
            except Exception:
                pass
