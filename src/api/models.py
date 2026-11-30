"""
Pydantic models for request/response validation
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from fastapi import UploadFile


# Decode models
class DecodeRequest(BaseModel):
    observation: str = Field(..., description="Text observation or description of the bioacoustic signal")
    csv_path: Optional[str] = Field(None, description="Optional path to CSV file with pattern data")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "observation": "Un delfín silbando con patrones repetitivos de 3-5 segundos",
                "csv_path": None
            }]
        }
    }


class DecodeResponse(BaseModel):
    species: str = Field(..., description="Detected species")
    patterns: List[Dict[str, Any]] = Field(..., description="Identified bioacoustic patterns")
    confidence: int = Field(..., description="Confidence score 0-100")
    mode: str = Field(..., description="Detection mode: llm, demo, or retrieval")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "species": "Tursiops truncatus",
                "patterns": [
                    {
                        "señal": "Silbido de firma",
                        "significado": "Identificación individual",
                        "confidence": 85
                    }
                ],
                "confidence": 85,
                "mode": "demo"
            }]
        }
    }


# Translate models
class TranslateRequest(BaseModel):
    observation: str = Field(..., description="Bioacoustic pattern or signal to translate")
    species: Optional[str] = Field(None, description="Source species (auto-detected if not provided)")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "observation": "Silbido de alta frecuencia con modulación ascendente",
                "species": "Tursiops truncatus"
            }]
        }
    }


class TranslateResponse(BaseModel):
    translation: str = Field(..., description="Human-readable translation")
    confidence: int = Field(..., description="Translation confidence 0-100")
    evidence: str = Field(..., description="Supporting evidence for translation")
    disclaimer: str = Field(..., description="Important context and limitations")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "translation": "Señal de identificación individual - el delfín se está presentando",
                "confidence": 85,
                "evidence": "Patrón coincide con silbidos de firma documentados en T. truncatus",
                "disclaimer": "Esta interpretación es especulativa basada en patrones conocidos"
            }]
        }
    }


# Search models
class SearchRequest(BaseModel):
    query: str = Field(..., description="Search query text")
    n_results: int = Field(5, description="Number of results to return", ge=1, le=50)
    filters: Optional[Dict[str, Any]] = Field(None, description="Metadata filters (familia, especie)")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "query": "dolphin echolocation clicks",
                "n_results": 5,
                "filters": {"familia": "Delphinidae"}
            }]
        }
    }


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]] = Field(..., description="Search results with patterns and metadata")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "results": [
                    {
                        "especie": "Tursiops truncatus",
                        "señal": "Clicks de ecolocalización",
                        "significado": "Navegación y caza",
                        "distance": 0.23
                    }
                ]
            }]
        }
    }


# Analyze models
class AnalyzeResponse(BaseModel):
    features: Dict[str, Any] = Field(..., description="Extracted audio features (MFCC, spectral)")
    metrics: Dict[str, Any] = Field(..., description="Audio metrics (duration, sample_rate, etc)")
    spectrogram_data: Dict[str, Any] = Field(..., description="Spectrogram data (times, freqs, spec_db)")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "features": {
                    "mfcc_mean": [1.2, -0.5, 3.4],
                    "spectral_centroid": 2500.5,
                    "zero_crossing_rate": 0.15
                },
                "metrics": {
                    "duration": 3.5,
                    "sample_rate": 44100,
                    "channels": 1
                },
                "spectrogram_data": {
                    "times": [0.0, 0.1, 0.2],
                    "freqs": [0, 100, 200],
                    "spec_db": [[10, 20], [15, 25]]
                }
            }]
        }
    }


# Compare models
class CompareRequest(BaseModel):
    species_list: List[str] = Field(..., description="List of 2-4 species to compare", min_length=2, max_length=4)
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "species_list": ["Tursiops truncatus", "Orcinus orca"]
            }]
        }
    }


class CompareResponse(BaseModel):
    comparison: Dict[str, Any] = Field(..., description="Comparison summary and insights")
    similarity_matrix: List[List[float]] = Field(..., description="NxN similarity matrix between species")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "comparison": {
                    "summary": "Both species use echolocation but with different frequency ranges",
                    "differences": ["T. truncatus: 40-130 kHz", "O. orca: 15-80 kHz"]
                },
                "similarity_matrix": [[1.0, 0.65], [0.65, 1.0]]
            }]
        }
    }


# Interspecies router models
class InterspeciesRequest(BaseModel):
    source_species: str = Field(..., description="Source species")
    target_species: str = Field(..., description="Target species")
    message: str = Field(..., description="Message to transpose")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "source_species": "Tursiops truncatus",
                "target_species": "Orcinus orca",
                "message": "Alerta de peligro - depredador cercano"
            }]
        }
    }


class InterspeciesResponse(BaseModel):
    transposed_message: str = Field(..., description="Message adapted for target species")
    intelligibility: float = Field(..., description="Theoretical intelligibility score 0-1")
    adapted_audio: Optional[str] = Field(None, description="URL or path to synthesized audio (if available)")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "transposed_message": "Señal de alarma transpuesta de delfín a orca: pulsos de 20-60 kHz con modulación descendente rápida",
                "intelligibility": 0.72,
                "adapted_audio": None
            }]
        }
    }
