"""
Translate endpoint - translate bioacoustic patterns to human language
"""
from fastapi import APIRouter, Request
from src.api.models import TranslateRequest, TranslateResponse
from src.api.middleware.rate_limit import limiter

router = APIRouter()


@router.post("/translate", response_model=TranslateResponse)
@limiter.limit("30/minute")
async def translate_signal(
    request: Request,
    translate_request: TranslateRequest
) -> TranslateResponse:
    """
    Translate bioacoustic pattern to human-readable interpretation
    
    Uses LLM-powered translation with RAG context retrieval
    Returns translation with confidence, evidence, and disclaimers
    """
    # TODO: Integrate with translator_agent.translate() from FEAT-001
    # For now, return demo response
    
    observation = translate_request.observation
    species = translate_request.species or "Unknown"
    
    demo_response = TranslateResponse(
        translation=f"Interpretación de señal de {species}: Patrón comunicativo de alta intensidad, posiblemente señal social o de alerta",
        confidence=75,
        evidence="Basado en patrones documentados en literatura científica de bioacústica marina",
        disclaimer="Esta traducción es una interpretación especulativa. La comunicación animal es compleja y puede tener múltiples significados contextuales."
    )
    
    return demo_response
