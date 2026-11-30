# Frankenstein-Lingua: API REST Specification

**Version:** 2.0.0  
**Base URL:** `http://localhost:8000` (development) | `https://api.frankenstein-lingua.com` (production)  
**Protocol:** HTTPS (production), HTTP (development)  
**Documentation:** `/docs` (Swagger UI), `/redoc` (ReDoc)

---

## Table of Contents

1. [Authentication](#authentication)
2. [Rate Limiting](#rate-limiting)
3. [Common Response Formats](#common-response-formats)
4. [Endpoints](#endpoints)
5. [Error Codes](#error-codes)
6. [WebSocket Support](#websocket-support)
7. [SDK Examples](#sdk-examples)

---

## Authentication

### JWT Bearer Token (Optional)

The API supports optional JWT authentication for enhanced rate limits and usage tracking.

**Anonymous users:** 10 requests/minute per IP  
**Authenticated users:** 100 requests/minute per token

#### Obtain Token

```http
POST /api/v1/auth/token
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "secure_password"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

#### Use Token

```http
GET /api/v1/species/delfin
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## Rate Limiting

Rate limits are enforced per endpoint and per user/IP:

| Endpoint | Anonymous | Authenticated |
|----------|-----------|---------------|
| `/decode` | 10/min | 50/min |
| `/translate` | 20/min | 100/min |
| `/analyze` | 5/min | 25/min |
| `/search` | 30/min | 150/min |
| `/compare` | 3/min | 15/min |
| `/species/*` | 50/min | 200/min |

**Rate limit headers:**

```http
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1699564800
```

**429 Too Many Requests Response:**

```json
{
  "error": "rate_limit_exceeded",
  "message": "Rate limit exceeded. Try again in 45 seconds.",
  "retry_after": 45
}
```

---

## Common Response Formats

### Success Response

```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "request_id": "req_1a2b3c4d",
    "timestamp": "2024-11-30T10:30:00Z",
    "processing_time_ms": 1250
  }
}
```

### Error Response

```json
{
  "success": false,
  "error": {
    "code": "invalid_audio_format",
    "message": "Audio format not supported. Supported: WAV, MP3, FLAC, OGG",
    "details": {
      "provided_format": "aac",
      "supported_formats": ["wav", "mp3", "flac", "ogg"]
    }
  },
  "metadata": {
    "request_id": "req_1a2b3c4d",
    "timestamp": "2024-11-30T10:30:00Z"
  }
}
```

---

## Endpoints

### 1. POST /api/v1/decode

Decode audio and/or textual observation to identify species and interpret bioacoustic signal.

**Request:**

```http
POST /api/v1/decode
Content-Type: application/json
Authorization: Bearer <token>  # Optional

{
  "observation": "Un cachalote emite una serie de clics rítmicos en patrón 1+1+3",
  "audio_base64": "UklGRiQAAABXQVZFZm10IBAA...",  # Optional
  "audio_format": "wav",  # Required if audio_base64 provided
  "metadata": {  # Optional
    "location": "Océano Pacífico",
    "date": "2024-05-15",
    "observer": "Researcher A"
  }
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "species": "cachalote",
    "scientific_name": "Physeter macrocephalus",
    "family": "cetáceos",
    "confidence": 92.5,
    "translation": "Interpretación bioacústica: El cachalote está emitiendo una coda rítmica...",
    "audio_features": {
      "mfcc": {
        "mean": [1.23, -0.45, ...],
        "std": [0.12, 0.08, ...]
      },
      "spectral": {
        "centroid_mean": 12000.5,
        "rolloff_mean": 18500.2
      },
      "patterns_detected": [
        {
          "type": "coda_pattern",
          "num_clicks": 5,
          "intervals": [0.4, 0.5, 0.2, 0.2],
          "confidence": 0.85
        }
      ]
    },
    "analysis_metrics": {
      "entropy_shannon": 3.84,
      "complexity_score": 94,
      "frequency_peak": "12.0 kHz",
      "frequency_range": "500-24000 Hz"
    },
    "patterns_matched": [
      {
        "id": 3,
        "species": "cachalote",
        "signal": "coda rítmica de clics con combinatoria temporal",
        "meaning": "codificación sintáctica compleja...",
        "confidence_base": 90,
        "source": "Project CETI; Sharma et al., Nature Communications 2024"
      }
    ],
    "disclaimer": "⚠️ DISCLAIMER CIENTÍFICO: Este sistema es un modelo educativo..."
  },
  "metadata": {
    "request_id": "req_abc123",
    "timestamp": "2024-11-30T10:30:00Z",
    "processing_time_ms": 2340,
    "agents_executed": ["decoder", "audio_processor", "translator", "analysis"]
  }
}
```

**Error Responses:**

- `400 Bad Request`: Invalid input (missing observation, invalid audio format)
- `413 Payload Too Large`: Audio file exceeds 10MB
- `422 Unprocessable Entity`: Audio file corrupted or invalid
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error during processing

---

### 2. POST /api/v1/translate

Translate textual observation only (no audio processing).

**Request:**

```http
POST /api/v1/translate
Content-Type: application/json

{
  "observation": "Un delfín mular reproduce su silbido firma individual",
  "csv_data": "data:text/csv;base64,dGltZXN0YW1w...",  # Optional sensor data
  "include_scientific_context": true  # Optional, default: true
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "species": "delfín mular",
    "scientific_name": "Tursiops truncatus",
    "family": "cetáceos",
    "confidence": 88.0,
    "translation": "El delfín está emitiendo su firma acústica individual...",
    "patterns_matched": [
      {
        "id": 1,
        "species": "delfín",
        "signal": "silbido firma individual de modulación estereofónica",
        "meaning": "identidad acústica personal (nombre propio)...",
        "confidence_base": 92,
        "source": "Janik & Sayigh, 2013; King & Janik, 2013"
      }
    ],
    "scientific_context": [
      "Janik & Sayigh (2013): Signature whistles in bottlenose dolphins...",
      "King & Janik (2013): Learned vocal labels for identity..."
    ]
  },
  "metadata": { ... }
}
```

---

### 3. POST /api/v1/analyze

Deep analysis with embeddings and comparison capabilities.

**Request:**

```http
POST /api/v1/analyze
Content-Type: application/json

{
  "audio_base64": "UklGRiQAAABXQVZFZm10IBAA...",
  "audio_format": "wav",
  "compare_with_species": ["delfín", "cachalote"],  # Optional
  "generate_visualization": true,  # Optional, default: false
  "clustering_method": "hdbscan"  # Optional: "dbscan" or "hdbscan"
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "species": "delfín mular",
    "audio_features": { ... },
    "embeddings": {
      "vector": [0.123, -0.456, ...],  # 384-dim
      "dimension": 384,
      "model": "sentence-transformers/all-MiniLM-L6-v2"
    },
    "similar_vocalizations": [
      {
        "id": "vocalization_042",
        "species": "delfín mular",
        "type": "silbido firma",
        "similarity_score": 0.89,
        "source": "recording_2023_08_20.wav"
      },
      {
        "id": "vocalization_017",
        "species": "delfín manchado",
        "type": "silbido",
        "similarity_score": 0.76,
        "source": "recording_2023_06_15.wav"
      }
    ],
    "species_comparison": [
      {
        "species": "delfín",
        "avg_similarity": 0.82,
        "interpretation": "Alta convergencia comunicativa"
      },
      {
        "species": "cachalote",
        "avg_similarity": 0.45,
        "interpretation": "Baja similitud"
      }
    ],
    "visualization_data": {
      "method": "umap",
      "coordinates_2d": [
        {"x": 2.34, "y": -1.56, "species": "delfín", "id": "vocalization_042"},
        {"x": 2.12, "y": -1.48, "species": "delfín", "id": "current"},
        ...
      ],
      "cluster_labels": [0, 0, 1, 1, 2, ...]
    }
  },
  "metadata": { ... }
}
```

---

### 4. GET /api/v1/search

Semantic search in knowledge base (patterns, papers, vocalizations).

**Request:**

```http
GET /api/v1/search?query=cachalote+coda&collection=patterns&top_k=5&species_filter=cachalote
```

**Query Parameters:**

- `query` (required): Search query string
- `collection` (optional): `patterns`, `papers`, `vocalizations`, `species_profiles`. Default: `patterns`
- `top_k` (optional): Number of results (1-20). Default: 5
- `species_filter` (optional): Filter by species name

**Response:**

```json
{
  "success": true,
  "data": {
    "query": "cachalote coda",
    "collection": "patterns",
    "total_found": 5,
    "results": [
      {
        "id": "pattern_003",
        "content": "Coda rítmica de clics con patrón 1+1+3 y modulación de tempo",
        "metadata": {
          "species": "cachalote",
          "family": "cetáceos",
          "pattern_type": "coda rítmica",
          "confidence_base": 90,
          "source_paper": "Sharma et al., Nature Communications 2024"
        },
        "relevance_score": 0.94,
        "distance": 0.06
      },
      {
        "id": "pattern_004",
        "content": "Coda de identidad de clan vocal...",
        "metadata": { ... },
        "relevance_score": 0.87,
        "distance": 0.13
      }
    ]
  },
  "metadata": { ... }
}
```

---

### 5. GET /api/v1/species/{name}

Get detailed species profile.

**Request:**

```http
GET /api/v1/species/delfin
```

**Response:**

```json
{
  "success": true,
  "data": {
    "species": "delfín mular",
    "scientific_name": "Tursiops truncatus",
    "family": "cetáceos",
    "communication_types": [
      "silbido firma",
      "clics de ecolocalización",
      "burst pulses"
    ],
    "frequency_range": "4000-22000 Hz",
    "acoustic_profile": {
      "wave_type": "sinusoidal_fm",
      "frequency_peak_khz": 14.5,
      "channel": "Bioacústica marina subacuática (ultrasonido / FM)"
    },
    "description": "El delfín mular utiliza silbidos firma individuales...",
    "scientific_papers": [
      {
        "title": "Signature whistles in bottlenose dolphins",
        "authors": "Janik & Sayigh",
        "year": 2013,
        "journal": "Animal Behaviour"
      }
    ],
    "patterns_count": 2,
    "vocalizations_count": 45
  },
  "metadata": { ... }
}
```

**404 Response:**

```json
{
  "success": false,
  "error": {
    "code": "species_not_found",
    "message": "Species 'dragon' not found in database",
    "details": {
      "available_species": ["delfín", "cachalote", "elefante", ...]
    }
  },
  "metadata": { ... }
}
```

---

### 6. POST /api/v1/compare

Compare multiple vocalizations across species.

**Request:**

```http
POST /api/v1/compare
Content-Type: application/json

{
  "vocalizations": [
    {
      "species": "delfín",
      "audio_base64": "UklGRiQAAABXQVZFZm10...",
      "audio_format": "wav"
    },
    {
      "species": "cachalote",
      "observation": "Coda rítmica 1+1+3 ante miembros de su clan"
    },
    {
      "species": "elefante",
      "audio_base64": "UklGRiQAAABXQVZFZm10...",
      "audio_format": "wav"
    }
  ],
  "comparison_metrics": ["frequency", "complexity", "similarity"],
  "generate_synthesis": true  # Modo Frankenstein
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "num_vocalizations": 3,
    "species_involved": ["delfín", "cachalote", "elefante"],
    "individual_analyses": [
      {
        "index": 0,
        "species": "delfín",
        "confidence": 91.0,
        "features": { ... }
      },
      {
        "index": 1,
        "species": "cachalote",
        "confidence": 88.0,
        "features": { ... }
      },
      {
        "index": 2,
        "species": "elefante",
        "confidence": 85.0,
        "features": { ... }
      }
    ],
    "pairwise_similarities": [
      {"pair": ["delfín", "cachalote"], "similarity": 0.52},
      {"pair": ["delfín", "elefante"], "similarity": 0.38},
      {"pair": ["cachalote", "elefante"], "similarity": 0.41}
    ],
    "comparison_matrix": {
      "frequency_overlap": {
        "delfín_cachalote": 0.65,
        "delfín_elefante": 0.12,
        "cachalote_elefante": 0.18
      },
      "complexity_scores": {
        "delfín": 89,
        "cachalote": 94,
        "elefante": 86
      }
    },
    "frankenstein_synthesis": {
      "translation": "⚡ SÍNTESIS INTER-ESPECIES FRANKENSTEIN ⚡\n\nIntegrando señales de 3 especies...",
      "universal_patterns": [
        "Identidad individual (firmas acústicas)",
        "Combinatoria sintáctica",
        "Transmisión social de significado"
      ],
      "convergent_features": [
        "Modularidad en la estructura de llamadas",
        "Referencia a identidad/contexto"
      ]
    }
  },
  "metadata": { ... }
}
```

---

### 7. POST /api/v1/router/interspecies

Inter-species communication router (Animal A → Animal B).

**Request:**

```http
POST /api/v1/router/interspecies
Content-Type: application/json

{
  "source_species": "cachalote",
  "source_signal": "Coda rítmica 1+1+3 advirtiendo presencia de orcas",
  "target_species": "delfín"
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "source_species": "Cachalote",
    "source_signal": "Coda rítmica 1+1+3 advirtiendo presencia de orcas",
    "target_species": "Delfín",
    "semantic_invariants": {
      "intention": "Alerta temprana de amenaza y activación de repliegue defensivo",
      "valence": "Alta urgencia / Evitación",
      "urgency": "Crítica (Prioridad 1)"
    },
    "transposed_signal": "Silbido firma estereofónico ascendente con tren de ráfagas pulsadas (14 kHz)...",
    "receptor_channel": "Bioacústica marina subacuática (ultrasonido / FM)",
    "biological_mechanism": "Modulación de frecuencias ultrasónicas en sacos nasales...",
    "intelligibility_estimate": 89,
    "audio_synthesis_data": {
      "wave_type": "dolphin",
      "frequency_hz": 14500
    }
  },
  "metadata": { ... }
}
```

---

### 8. GET /health

Health check endpoint.

**Request:**

```http
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-11-30T10:30:00Z",
  "uptime_seconds": 86400
}
```

---

### 9. GET /ready

Readiness check with dependency status.

**Request:**

```http
GET /ready
```

**Response:**

```json
{
  "ready": true,
  "checks": {
    "api": "ok",
    "chromadb": "ok",
    "llm": "ok"
  },
  "timestamp": "2024-11-30T10:30:00Z"
}
```

**503 Service Unavailable (not ready):**

```json
{
  "ready": false,
  "checks": {
    "api": "ok",
    "chromadb": "error",
    "llm": "demo"
  },
  "timestamp": "2024-11-30T10:30:00Z"
}
```

---

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `invalid_audio_format` | 400 | Audio format not supported |
| `missing_required_field` | 400 | Required field missing in request |
| `invalid_species_name` | 400 | Species name not recognized |
| `audio_too_large` | 413 | Audio exceeds 10MB limit |
| `audio_corrupted` | 422 | Audio file cannot be decoded |
| `rate_limit_exceeded` | 429 | Too many requests |
| `unauthorized` | 401 | Invalid or missing authentication token |
| `forbidden` | 403 | User lacks permission for resource |
| `not_found` | 404 | Resource not found |
| `internal_server_error` | 500 | Unexpected server error |
| `service_unavailable` | 503 | Service temporarily unavailable |
| `llm_provider_error` | 502 | LLM provider returned error |
| `chromadb_connection_error` | 503 | Cannot connect to ChromaDB |

---

## WebSocket Support

### Real-time Analysis Stream

For long-running analysis tasks, use WebSocket connection to receive progress updates.

**Connect:**

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/analyze');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data);
};

// Send analysis request
ws.send(JSON.stringify({
  "type": "analyze",
  "audio_base64": "...",
  "audio_format": "wav"
}));
```

**Progress Messages:**

```json
{"type": "progress", "step": "audio_loading", "percent": 10}
{"type": "progress", "step": "feature_extraction", "percent": 40}
{"type": "progress", "step": "pattern_matching", "percent": 70}
{"type": "progress", "step": "translation", "percent": 90}
{"type": "complete", "result": { ... }}
```

---

## SDK Examples

### Python

```python
import requests
import base64

API_URL = "http://localhost:8000/api/v1"

# Decode audio
with open("dolphin_whistle.wav", "rb") as f:
    audio_data = f.read()

response = requests.post(
    f"{API_URL}/decode",
    json={
        "observation": "Delfín emitiendo silbido",
        "audio_base64": base64.b64encode(audio_data).decode(),
        "audio_format": "wav"
    }
)

result = response.json()
print(f"Species: {result['data']['species']}")
print(f"Confidence: {result['data']['confidence']}%")
```

### JavaScript (Node.js)

```javascript
const axios = require('axios');
const fs = require('fs');

const API_URL = 'http://localhost:8000/api/v1';

async function decodeAudio(audioPath, observation) {
  const audioBuffer = fs.readFileSync(audioPath);
  const audioBase64 = audioBuffer.toString('base64');
  
  const response = await axios.post(`${API_URL}/decode`, {
    observation: observation,
    audio_base64: audioBase64,
    audio_format: 'wav'
  });
  
  return response.data;
}

decodeAudio('dolphin_whistle.wav', 'Delfín emitiendo silbido')
  .then(result => {
    console.log('Species:', result.data.species);
    console.log('Confidence:', result.data.confidence);
  });
```

### cURL

```bash
# Search patterns
curl -X GET "http://localhost:8000/api/v1/search?query=cachalote+coda&top_k=3" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Decode observation
curl -X POST "http://localhost:8000/api/v1/translate" \
  -H "Content-Type: application/json" \
  -d '{
    "observation": "Un elefante emite un rumble infrasónico"
  }'
```

---

## OpenAPI Specification

The complete OpenAPI 3.0 specification is available at `/docs` (Swagger UI) and can be downloaded as JSON:

```bash
curl http://localhost:8000/openapi.json > frankenstein-lingua-openapi.json
```

---

## Best Practices

1. **Audio Upload**: Always encode audio in base64. Compress large files before upload.
2. **Rate Limiting**: Use authentication for higher limits in production.
3. **Error Handling**: Always check `success` field and handle errors gracefully.
4. **Caching**: Cache species profiles and pattern searches when possible.
5. **Timeouts**: Set appropriate timeouts (30s for /decode, 60s for /analyze).
6. **Request IDs**: Store `request_id` from metadata for support/debugging.

---

## Support

- **Documentation**: https://docs.frankenstein-lingua.com
- **GitHub Issues**: https://github.com/AngelTroncoso/Frankenstein-Lingua/issues
- **Email**: support@frankenstein-lingua.com

---

**Version History:**
- v2.0.0 (2024-11): Full REST API with LangGraph agents
- v1.0.0 (2024-08): Initial Streamlit-only version
