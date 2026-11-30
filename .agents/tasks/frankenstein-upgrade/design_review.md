# Design Review: Frankenstein-Lingua Hackathon Upgrade

**Review Date:** 2024-11-30  
**Reviewer:** Kiro Design Review Agent  
**Version Reviewed:** 2.0.0 Hackathon Edition  
**Documents Reviewed:**
- `docs/design/design_overview.md`
- `docs/design/technical_specs.md`
- `docs/design/api_specification.md`
- `docs/design/database_schema.md`
- `docs/design/implementation_plan.md`

---

## Verdict: CHANGES_REQUESTED

**Summary:** The design is comprehensive and covers all 10 required areas, but contains **9 HIGH severity issues** and **8 MEDIUM severity issues** that must be resolved before implementation. Issues include unverified assumptions, ambiguous specifications, missing error handling details, and feasibility gaps.

**Total Findings:**
- HIGH: 9
- MEDIUM: 8
- NIT: 6

---

## HIGH Severity Findings

### 1. Ambiguous LLM Fallback Behavior
**Location:** `technical_specs.md` - Section 2.1 LLM Selector

**Problem:** The design states "Fallback a demo" when all providers fail, but doesn't specify:
- What happens mid-workflow if provider fails after DecoderAgent but before TranslatorAgent?
- Does the entire workflow restart in demo mode, or only the failing agent?
- How is state preserved during provider switches?

**Fix Required:**
```python
# Add to llm_selector.py specification:
class LLMSelector:
    def select(self, task: str, modality: str = "text") -> LLM:
        """
        Returns LLM or raises ProviderUnavailableError if all fail.
        
        Caller responsibility:
        - Catch ProviderUnavailableError
        - Decide to either: fail request with 503, or switch to DemoProvider
        - StateGraph should catch at workflow level and use DemoProvider for all remaining nodes
        """
```

**Specific Rule:** When a provider fails during workflow execution, the StateGraph must catch the exception and set `state["llm_mode"] = "demo"` for all subsequent agents in that execution. Add this to `SpeciesState` TypedDict.

---

### 2. Unverified Audio Feature Dimensions
**Location:** `technical_specs.md` - Section 3.1, `database_schema.md` - Embedding section

**Problem:** The design claims audio features can be combined into a 384-dimensional embedding by extracting 42 values and padding. This is stated as fact but not verified:
- MFCC means: 20 values (OK if n_mfcc=20)
- Spectral features: 8 values (need to verify which 8)
- Chroma means: 12 values (OK, 12 pitch classes)
- Other: 2 values
- **Total: 42, then pad to 384**

**Unverified Assumption:** Padding with zeros to 384 dimensions will produce meaningful embeddings comparable to text embeddings from SentenceTransformers.

**Fix Required:**
1. Either use a **trained projection layer** to map 42-dim audio features to 384-dim semantic space, OR
2. Use **hybrid embeddings** as described (alpha * text_emb + (1-alpha) * audio_emb) where audio_emb is normalized 42-dim padded to 384.

**Concrete Specification:**
```python
def generate_audio_embedding(audio_features: Dict) -> np.ndarray:
    """
    Returns 384-dim embedding.
    
    Method: Extract 42 features, L2-normalize, pad with zeros.
    
    WARNING: Zero-padded embeddings may not be semantically comparable
    to text embeddings. Use hybrid mode (0.7 * text + 0.3 * audio) 
    for vocalizations collection.
    """
    # ... extract 42 features ...
    feature_vector = np.array(features, dtype=np.float32)
    feature_vector = feature_vector / (np.linalg.norm(feature_vector) + 1e-8)
    
    embedding = np.zeros(384, dtype=np.float32)
    embedding[:42] = feature_vector
    
    return embedding
```

---

### 3. Missing Audio Upload Size Limit Enforcement
**Location:** `api_specification.md` - POST /api/v1/decode, `technical_specs.md` - AudioValidator

**Problem:** API spec says "Audio file exceeds 10MB" returns 413, but doesn't specify:
- Is this check done before or after base64 decoding?
- Base64 encoding increases size by ~33%. Is the limit on encoded or decoded size?
- FastAPI's default request body limit is 10MB. Does this need configuration?

**Fix Required:**

**Rule:** The 10MB limit applies to the **decoded audio file** size, not the base64-encoded request body size. 

```python
# In FastAPI main.py:
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware

class AudioSizeLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Allow up to 15MB request body (10MB audio + 33% base64 overhead + margin)
        if request.url.path.startswith("/api/v1/decode") or request.url.path.startswith("/api/v1/analyze"):
            # FastAPI config: app = FastAPI(max_request_size=15*1024*1024)
            pass
        return await call_next(request)

# In audio validator, check decoded size:
def validate(self, audio_bytes: bytes) -> Tuple[bool, Optional[str]]:
    if len(audio_bytes) > 10 * 1024 * 1024:
        return False, "Decoded audio exceeds 10MB limit"
```

**Add to API spec:** "The 10MB limit applies to decoded audio. Base64-encoded requests may be up to 15MB."

---

### 4. Undefined Pattern Matching Algorithm
**Location:** `technical_specs.md` - Section 1.2 DecoderAgent

**Problem:** `pattern_matcher.search(detected_species, observation)` is called but never defined. The design doesn't specify:
- Is this a simple keyword match against `patrones.json`?
- Is this a semantic search using ChromaDB patterns collection?
- What is the `score` field returned by patterns?

**Fix Required:**

Define `PatternMatcher` class specification:

```python
class PatternMatcher:
    """
    Matches observations against known bioacoustic patterns.
    
    Strategy: 
    1. Load patterns from patrones.json (demo mode) OR query ChromaDB (production)
    2. For each pattern of matching species, calculate keyword overlap score
    3. Return top 3 patterns sorted by score
    """
    
    def __init__(self, rag_engine: Optional[RAGEngine] = None):
        self.rag = rag_engine
        if not rag_engine:
            # Demo mode: load from JSON
            self.patterns = self._load_json_patterns()
    
    def search(self, species: str, observation: str) -> List[Dict]:
        """
        Returns list of matching patterns with scores.
        
        Returns:
            [
                {
                    'id': 3,
                    'species': 'cachalote',
                    'signal': '...',
                    'meaning': '...',
                    'score': 0.85  # 0-1, keyword overlap score
                }
            ]
        """
        if self.rag:
            # Production: semantic search
            results = self.rag.retrieve(
                query=observation,
                collection_name='patterns',
                top_k=3,
                filter_dict={'species': species}
            )
            return [
                {**r['metadata'], 'score': r['relevance_score']}
                for r in results
            ]
        else:
            # Demo: keyword matching
            # ... implementation ...
```

---

### 5. Unspecified ChromaDB Failure Handling
**Location:** `database_schema.md`, `technical_specs.md` - RAG Engine

**Problem:** Design says "Fallback to JSON patterns" if ChromaDB unavailable, but doesn't specify:
- How does the system detect ChromaDB is down? (Connection error? Timeout?)
- Does it check at startup or at query time?
- If ChromaDB fails mid-request, does the entire request fail or fallback?
- Is there retry logic?

**Fix Required:**

```python
class RAGEngine:
    def __init__(self, chroma_client: chromadb.Client, embedder: SentenceTransformer):
        self.client = chroma_client
        self.embedder = embedder
        self.fallback_patterns = self._load_json_fallback()  # Always load JSON as backup
        
    def retrieve(self, query: str, collection_name: str = "patterns", top_k: int = 3, filter_dict: Optional[Dict] = None) -> List[Dict]:
        """
        Retrieves documents with automatic fallback.
        
        Behavior:
        - Try ChromaDB query with 5-second timeout
        - On ConnectionError or TimeoutError: log warning, return JSON fallback
        - On other exceptions: raise (let caller handle)
        """
        try:
            query_embedding = self.embedder.encode(query).tolist()
            collection = self.collections[collection_name]
            
            # ChromaDB query with timeout (needs implementation at client level)
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filter_dict
            )
            return self._format_results(results)
            
        except (ConnectionError, TimeoutError, chromadb.errors.ChromaError) as e:
            logger.warning(f"ChromaDB unavailable: {e}. Using JSON fallback.")
            return self._search_json_fallback(query, collection_name, filter_dict, top_k)
        except Exception as e:
            logger.error(f"Unexpected error in RAG retrieve: {e}")
            raise
```

**Add to design:** Explicit ChromaDB connection check at API startup (`/ready` endpoint should verify ChromaDB connectivity).

---

### 6. Missing Concurrent Request Handling Specification
**Location:** `technical_specs.md` - FastAPI section, `implementation_plan.md` - Performance

**Problem:** Design mentions "10 req/s per instance" but doesn't specify:
- Are LangGraph workflows thread-safe?
- Can multiple StateGraph executions run concurrently?
- ChromaDB client thread-safety?
- Is there a request queue or connection pool?

**Fix Required:**

**Concurrency Model Specification:**

```python
# FastAPI app configuration
from fastapi import FastAPI
import uvicorn

app = FastAPI()

# Uvicorn workers: 
# - Single worker for development (1 process, async event loop handles concurrency)
# - Multiple workers for production (4 processes, each with async event loop)

# Thread-safety notes:
# 1. LangGraph StateGraph: Each execution is independent. Safe for concurrent invocations.
# 2. ChromaDB PersistentClient: Thread-safe for reads, NOT for concurrent writes.
#    - Solution: Use single client instance, queries are thread-safe.
# 3. SentenceTransformer: NOT thread-safe.
#    - Solution: Use ThreadLocal or one instance per worker process.

# Implementation:
from threading import local

_thread_local = local()

def get_embedder():
    if not hasattr(_thread_local, 'embedder'):
        _thread_local.embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return _thread_local.embedder

# Run with: uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

**Add to implementation_plan.md Performance section:** "FastAPI runs with uvicorn in async mode. Use 4 workers for production. SentenceTransformer instances are per-worker (not shared)."

---

### 7. Ambiguous Rate Limiting Scope
**Location:** `api_specification.md` - Rate Limiting section

**Problem:** Rate limits show different values for anonymous vs authenticated users, but:
- How are anonymous users identified? (IP address assumed but not stated)
- What happens with proxies/NAT where many users share one IP?
- Is rate limiting per-endpoint or aggregate?
- If user hits limit on `/decode`, can they still use `/search`?

**Fix Required:**

**Rate Limiting Specification:**

```python
# Rate limits are PER ENDPOINT, identified by:
# - Anonymous: source IP address (from X-Forwarded-For header if behind proxy, else request.client.host)
# - Authenticated: JWT sub claim (user ID)

# Configuration:
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Endpoints decorated individually:
@app.post("/api/v1/decode")
@limiter.limit("10/minute")  # Anonymous users
async def decode_endpoint(...):
    # Authenticated users get higher limit checked in middleware
    pass

# Middleware checks JWT and raises limit:
async def check_authenticated_rate_limit(request: Request, call_next):
    if request.headers.get("Authorization"):
        # Verify JWT, extract user_id
        # Check Redis: user:{user_id}:endpoint:{path}:count
        # Allow 50/minute for /decode if authenticated
        pass
    return await call_next(request)
```

**Rule:** Rate limits are per-endpoint, per-identifier (IP or user_id). Hitting limit on `/decode` does NOT block `/search`. Add this clarification to API spec.

---

### 8. Undefined Error Response Format for 422 Errors
**Location:** `api_specification.md` - Error Codes

**Problem:** API spec shows 422 for "Audio file corrupted" but Pydantic validation also returns 422. How to distinguish?

**Fix Required:**

**Error Response Specification:**

```json
// 422 from Pydantic (validation error):
{
  "success": false,
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": {
      "errors": [
        {
          "loc": ["body", "audio_format"],
          "msg": "field required",
          "type": "value_error.missing"
        }
      ]
    }
  },
  "metadata": { ... }
}

// 422 from audio processing (custom):
{
  "success": false,
  "error": {
    "code": "audio_corrupted",
    "message": "Audio file cannot be decoded",
    "details": {
      "provided_format": "wav",
      "librosa_error": "File is not a valid WAV file"
    }
  },
  "metadata": { ... }
}
```

**Rule:** Use `error.code` to distinguish. Pydantic errors always have `code: "validation_error"`. Add custom exception handlers in FastAPI for audio processing errors.

---

### 9. Missing WebSocket Implementation Details
**Location:** `api_specification.md` - WebSocket Support

**Problem:** WebSocket endpoint is documented but no implementation details in technical specs. Questions:
- How does StateGraph send progress updates during execution?
- Does LangGraph support streaming/progress callbacks?
- Is this a separate endpoint or does it use the same agents?

**Fix Required:**

**WebSocket Implementation Specification:**

```python
# LangGraph does NOT natively support streaming progress updates during node execution.
# 
# Solution: Use callbacks and in-memory queue
#
# In src/agents/state_graph.py:

from queue import Queue
from fastapi import WebSocket

class ProgressTracker:
    def __init__(self, websocket: WebSocket):
        self.ws = websocket
        self.progress_queue = Queue()
    
    async def on_node_start(self, node_name: str):
        await self.ws.send_json({
            "type": "progress",
            "step": node_name,
            "percent": self._calculate_percent(node_name)
        })
    
    def _calculate_percent(self, node_name: str) -> int:
        progress_map = {
            "decoder": 10,
            "audio_processor": 40,
            "translator": 70,
            "analysis": 90
        }
        return progress_map.get(node_name, 0)

# In src/api/main.py:
@app.websocket("/ws/analyze")
async def websocket_analyze(websocket: WebSocket):
    await websocket.accept()
    
    try:
        data = await websocket.receive_json()
        
        # Create progress tracker
        tracker = ProgressTracker(websocket)
        
        # Execute workflow with callbacks
        # NOTE: This requires custom StateGraph instrumentation
        # LangGraph doesn't support this out-of-box
        
        result = await execute_with_progress(data, tracker)
        
        await websocket.send_json({
            "type": "complete",
            "result": result
        })
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
    finally:
        await websocket.close()
```

**Decision Required:** Either:
1. Remove WebSocket from API spec (simplify to HTTP polling), OR
2. Implement custom progress tracking with callbacks (adds complexity)

**Recommendation:** Remove WebSocket from v2.0, add to post-hackathon roadmap. HTTP is sufficient for hackathon demo.

---

## MEDIUM Severity Findings

### 10. Vague Audio Format Support
**Location:** `technical_specs.md` - Audio Processing, `api_specification.md`

**Problem:** Design says "WAV, MP3, FLAC, OGG" supported but:
- librosa can load many formats via audioread/soundfile backends
- Some formats may require ffmpeg installed
- No specification of which codec variants are supported (e.g., MP3 VBR vs CBR)

**Fix:** Add to technical specs:

```python
# Audio format support depends on backend libraries:
# - WAV: Native support via scipy/soundfile (all PCM variants)
# - MP3: Requires audioread + ffmpeg or mpg123
# - FLAC: Native support via soundfile
# - OGG: Requires audioread + ffmpeg or oggdec
#
# Dockerfile must include: RUN apt-get install -y ffmpeg libsndfile1
```

---

### 11. Unspecified JWT Token Generation Endpoint Implementation
**Location:** `api_specification.md` - POST /api/v1/auth/token

**Problem:** Endpoint is documented but:
- No user database schema
- No password hashing specification
- No JWT secret key management
- Is this even needed for hackathon?

**Fix:** Either:
1. Remove JWT auth from v2.0 (use anonymous with rate limiting only), OR
2. Add full specification:

```python
# User model (SQLite or in-memory dict for hackathon)
users_db = {
    "demo@example.com": {
        "hashed_password": bcrypt_hash("demo123"),
        "user_id": "user_001"
    }
}

# JWT generation:
import jwt
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("JWT_SECRET_KEY")  # Must be set in .env
ALGORITHM = "HS256"

def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(days=1)
    to_encode = {"sub": user_id, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

**Recommendation:** Defer JWT auth to post-hackathon. Use API keys in headers for authenticated tier (simpler).

---

### 12. Missing Embedding Model Download/Caching Strategy
**Location:** `database_schema.md` - Embedding Model

**Problem:** `sentence-transformers/all-MiniLM-L6-v2` is ~90MB. Design doesn't specify:
- Is model downloaded on first use? (slow first request)
- Is model cached in Docker image?
- What if download fails at runtime?

**Fix:**

```dockerfile
# In Dockerfile.api:
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
# This downloads model at build time (cached in /root/.cache/huggingface or /root/.cache/torch)

# Ensure cache is in a layer that persists:
ENV TRANSFORMERS_CACHE=/app/.cache
RUN mkdir -p /app/.cache && python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', cache_folder='/app/.cache')"
```

**Add to implementation_plan:** "Pre-download embedding model in Docker build to avoid cold start latency."

---

### 13. Unclear Demo Mode Trigger Logic
**Location:** `design_overview.md` - ADR-003, `technical_specs.md`

**Problem:** Multiple statements about when demo mode activates:
- "If llm_provider == demo"
- "When API keys missing"
- "Fallback if API falla"

**Fix:** Clarify exact logic:

```python
# Demo mode is activated when:
# 1. User explicitly sets LLM_PROVIDER=demo in .env, OR
# 2. No API keys are present (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY all unset), OR
# 3. All API providers fail during a request (fallback)

# In src/models/llm_selector.py:
def __init__(self):
    provider = os.getenv("LLM_PROVIDER", "auto")
    
    if provider == "demo":
        self.force_demo = True
    elif provider == "auto":
        # Check if any API key is available
        has_keys = any([
            os.getenv("OPENAI_API_KEY"),
            os.getenv("ANTHROPIC_API_KEY"),
            os.getenv("GOOGLE_API_KEY")
        ])
        self.force_demo = not has_keys
    else:
        self.force_demo = False
```

---

### 14. Missing Docker Volume Persistence Configuration
**Location:** `implementation_plan.md` - Docker Containerization

**Problem:** docker-compose.yml mentioned but not specified. ChromaDB needs persistent volume. Where is data stored?

**Fix:**

```yaml
# docker-compose.yml:
version: '3.8'

services:
  chromadb:
    image: chromadb/chroma:latest
    volumes:
      - chroma-data:/chroma/chroma  # Named volume for persistence
    ports:
      - "8001:8000"
    environment:
      - IS_PERSISTENT=TRUE
      - ANONYMIZED_TELEMETRY=FALSE
  
  api:
    build:
      context: .
      dockerfile: docker/Dockerfile.api
    volumes:
      - ./chroma_data:/app/chroma_data  # Map local chroma_data to container
    depends_on:
      - chromadb
    environment:
      - CHROMA_HOST=chromadb
      - CHROMA_PORT=8000
    ports:
      - "8000:8000"
  
  streamlit:
    build:
      context: .
      dockerfile: docker/Dockerfile.streamlit
    depends_on:
      - api
    environment:
      - API_URL=http://api:8000
    ports:
      - "8501:8501"

volumes:
  chroma-data:
    driver: local
```

**Add to implementation plan:** Specify volumes and ChromaDB client connection configuration.

---

### 15. Unverified librosa Performance Claims
**Location:** `technical_specs.md` - Audio Processing, `implementation_plan.md` - Performance

**Problem:** Design claims "<30s processing" for 10MB files, but:
- No benchmarks provided
- librosa STFT can be slow on long files
- Depends on CPU/cores

**Fix:** Add qualification:

"Performance target: <30s for 10MB audio on 4-core CPU. Actual time depends on:
- Audio duration (10MB WAV ≈ 60s at 44.1kHz stereo)
- CPU speed
- If running in Docker with resource limits

If performance is insufficient:
- Use librosa with numba JIT compilation (default)
- Reduce STFT window size
- Downsample to 22050 Hz (already specified)
- Use multiprocessing for batch processing"

---

### 16. Missing Test Data Management
**Location:** `implementation_plan.md` - Testing Strategy

**Problem:** Tests need sample audio files, but no specification of:
- Where are test audio files stored? (`tests/fixtures/`?)
- Are they checked into git? (Increase repo size)
- Are they synthetic or real recordings?

**Fix:**

```
# Test data structure:
tests/
  fixtures/
    audio/
      dolphin_whistle.wav       # 100KB synthetic whistle
      spermwhale_coda.wav       # 50KB synthetic coda pattern
      elephant_rumble.flac      # 80KB synthetic infrasound
    expected_results/
      dolphin_whistle_expected.json
      
# .gitattributes:
tests/fixtures/audio/*.wav filter=lfs
tests/fixtures/audio/*.flac filter=lfs

# Or generate synthetic audio in tests:
def generate_test_whistle():
    duration = 1.0
    sample_rate = 22050
    frequency = 14500  # Hz, dolphin range
    t = np.linspace(0, duration, int(sample_rate * duration))
    audio = 0.5 * np.sin(2 * np.pi * frequency * t)
    return audio, sample_rate
```

**Recommendation:** Generate synthetic test audio programmatically to avoid binary files in git.

---

### 17. Vague "Complexity Score" Calculation
**Location:** `api_specification.md` - Response examples show `complexity_score: 94`

**Problem:** No specification of how complexity is calculated. Is it:
- Shannon entropy?
- Spectral complexity?
- Pattern diversity?
- Arbitrary 0-100 scale?

**Fix:** Define explicitly:

```python
def calculate_complexity_score(audio_features: Dict) -> int:
    """
    Complexity score (0-100) based on:
    - 40%: Shannon entropy (normalized to 0-1)
    - 30%: Spectral contrast variance (higher = more complex)
    - 30%: Number of distinct patterns detected
    
    Returns integer 0-100.
    """
    entropy = audio_features['entropy_shannon']  # 0-5 typical
    entropy_norm = min(entropy / 5.0, 1.0)
    
    contrast_variance = np.std(audio_features['spectral']['contrast_mean'])
    contrast_norm = min(contrast_variance / 10.0, 1.0)
    
    num_patterns = len(audio_features.get('patterns_detected', []))
    pattern_norm = min(num_patterns / 3.0, 1.0)
    
    score = int(100 * (0.4 * entropy_norm + 0.3 * contrast_norm + 0.3 * pattern_norm))
    return score
```

---

## NIT Severity Findings

### 18. Inconsistent Species Name Casing
**Location:** Multiple files

**Problem:** Sometimes "Delfín Mular", sometimes "delfín mular", sometimes "Tursiops truncatus"

**Fix:** Standardize:
- Common name: lowercase "delfín mular" (Spanish)
- Scientific name: proper case "Tursiops truncatus"
- Display name: title case "Delfín Mular" (UI only)

---

### 19. Missing API Versioning Strategy
**Location:** `api_specification.md` - Base URL shows `/api/v1/`

**Problem:** What happens when v2 is needed? How are breaking changes handled?

**Fix:** Add to design:
"API versioning strategy: URL-based (`/api/v1/`, `/api/v2/`). v1 maintained for 6 months after v2 release. Breaking changes require new version."

---

### 20. Vague "Bio-Cybernetic Lab Aesthetic"
**Location:** `design_overview.md`, `implementation_plan.md`

**Problem:** No specification of what this means. Colors? Fonts? Layout?

**Fix:** Add visual design spec:
```
Bio-Cybernetic Lab Aesthetic:
- Color scheme: Dark background (#0a0e27), neon accents (cyan #00d9ff, green #00ff88)
- Typography: Monospace for code/data, sans-serif for body
- Icons: Scientific/technical (beaker, waveform, brain)
- Layout: Terminal-inspired with padding
- Animations: Subtle pulse effects on active elements
```

---

### 21. Undocumented .env Variables
**Location:** Multiple files reference environment variables

**Problem:** No centralized list of all required .env variables

**Fix:** Create `.env.example`:
```bash
# LLM Providers (at least one required for production mode)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...

# LLM Selection
LLM_PROVIDER=auto  # auto, openai, anthropic, google, demo

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8001

# JWT (optional)
JWT_SECRET_KEY=your-secret-key-here

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Streamlit
STREAMLIT_SERVER_PORT=8501
API_URL=http://localhost:8000
```

---

### 22. Missing Logging Level Configuration
**Location:** `implementation_plan.md` - Logging

**Problem:** No specification of log levels for different environments

**Fix:**
```python
# src/utils/logger.py
import os

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")  # DEBUG, INFO, WARNING, ERROR

# Development: LOG_LEVEL=DEBUG
# Production: LOG_LEVEL=INFO
# Troubleshooting: LOG_LEVEL=DEBUG
```

---

### 23. No Mention of CORS Configuration for Production
**Location:** `technical_specs.md` - FastAPI

**Problem:** `allow_origins=["*"]` with note "En producción: especificar origins" but no guidance

**Fix:**
```python
# Production CORS:
origins = os.getenv("CORS_ORIGINS", "http://localhost:8501").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # ["https://frankenstein-lingua.com", "http://localhost:8501"]
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

---

## Verified Assumptions

The following claims in the design documents were verified against the existing codebase:

✅ **patrones.json exists with 20 patterns** - Verified in `data/patrones.json` (file contains 20 curated patterns)

✅ **Existing agent uses LangChain** - Verified in `agent/frankenstein_agent.py` (uses `langchain_openai.ChatOpenAI` and `langchain_mistralai.ChatMistralAI`)

✅ **Demo mode already implemented** - Verified in `agent/frankenstein_agent.py` (has `demo_mode` flag and `_generar_respuesta_demo()` method)

✅ **LangGraph already in requirements** - Verified in `requirements.txt` (`langgraph>=0.0.20`)

✅ **Streamlit is current frontend** - Verified by presence of `app.py` and `streamlit>=1.49.0` in requirements

✅ **Tool-based architecture exists** - Verified in `agent/tools.py` (has `buscar_patrones` and `evaluar_sensores` functions)

✅ **Multi-provider LLM support** - Verified in `agent/frankenstein_agent.py` (supports OpenAI, Mistral, and demo)

---

## Unverified or Wrong Assumptions

❌ **"Existing helper handles audio synthesis"** (design_overview.md) - WRONG. Current codebase has NO audio processing. The existing system only uses text-based patterns. The design claims to preserve existing audio synthesis but no such code exists in `agent/` directory.

**Fix Required:** Remove claims about "maintaining audio synthesis" from design. Audio processing is a NEW feature, not a migration.

❌ **"librosa dependencies in requirements"** - WRONG. Current `requirements.txt` does NOT include librosa, soundfile, or any audio processing libraries. This is a new dependency.

**Fix Required:** Add to implementation_plan Phase 1: "Install librosa, soundfile, and system dependencies (ffmpeg)"

❌ **"Existing aesthetic"** - UNVERIFIED. No CSS or styling files found in provided codebase. Cannot verify what the "Bio-Cybernetic Lab aesthetic" looks like.

**Fix Required:** Remove assumption about preserving aesthetic. Add task to Phase 5: "Design and implement Bio-Cybernetic Lab visual theme."

❌ **"API returns X"** (various locations reference ChromaDB returning specific schemas) - UNVERIFIED. ChromaDB is not yet implemented, so API return formats are assumptions, not verified behavior.

**Fix Required:** Clarify in design that ChromaDB integration is NEW and all schemas are proposed, not existing.

---

## Missing Critical Specifications

The following areas are referenced but not fully specified:

1. **Clustering Algorithms** - DBSCAN and HDBSCAN mentioned but no parameter specifications (eps, min_samples, min_cluster_size)

2. **Visualization Dimensionality Reduction** - t-SNE and UMAP mentioned but no parameters (n_components, perplexity, n_neighbors)

3. **Health Check Implementation** - `/health` and `/ready` documented but no implementation details (what checks are performed, timeout values, retry logic)

4. **Request ID Generation** - Mentioned in logging but no specification (UUID4? Timestamp-based? Format?)

5. **Caching Strategy** - Mentioned but no specifics (Redis? In-memory? TTL values? Cache keys format?)

6. **Backup and Restore Procedures** - ChromaDB backup mentioned but no automation, scheduling, or restore testing procedures

7. **Monitoring Alerts Thresholds** - Metrics listed but no specific alert thresholds (what is acceptable error rate? latency? disk usage?)

8. **Security Audit** - Listed in deployment checklist but no specification of what to audit

---

## Scope Concerns

The following features may be **out of scope** for a 5-week hackathon project by 1-3 developers:

⚠️ **WebSocket Support** - Complex feature with limited hackathon value. Recommend removal.

⚠️ **Multiple LLM Providers** - Testing 3 providers (OpenAI, Anthropic, Google) adds complexity. Recommend: OpenAI + demo mode only for v2.0.

⚠️ **JWT Authentication** - Full auth system is overkill for hackathon. Recommend: Anonymous with IP-based rate limiting only.

⚠️ **Clustering Visualizations** - DBSCAN/HDBSCAN + t-SNE/UMAP is advanced ML. May not be demo-ready in 5 weeks.

⚠️ **Inter-species Router** (`POST /api/v1/router/interspecies`) - Very complex feature with unclear implementation. Defer to post-hackathon.

---

## Recommendations for Implementation Priority

**Must Have (Core Demo):**
1. LangGraph with 4 agents (Decoder, AudioProcessor, Translator, Analysis)
2. Real audio processing with librosa (WAV support minimum)
3. ChromaDB with patterns collection (ingest from patrones.json)
4. FastAPI with /decode, /translate, /search endpoints
5. Enhanced Streamlit with audio upload
6. Docker deployment
7. Demo mode preserved

**Should Have (Competitive Edge):**
1. RAG retrieval working
2. Basic embeddings and similarity search
3. One additional LLM provider (Anthropic or Google)
4. Plotly visualizations (spectrograms)
5. >70% test coverage

**Nice to Have (Time Permitting):**
1. /compare endpoint
2. t-SNE/UMAP clustering visualization
3. JWT authentication
4. CI/CD pipeline
5. >80% test coverage

**Defer (Post-Hackathon):**
1. WebSocket support
2. Inter-species router
3. Advanced clustering (HDBSCAN)
4. Mobile responsiveness
5. Redis caching
6. Prometheus metrics

---

## Final Assessment

**Strengths:**
- Comprehensive coverage of all 10 required areas
- Clear architecture with separation of concerns
- Good documentation structure
- Realistic about maintaining demo mode
- Phased implementation plan

**Weaknesses:**
- Too many unverified assumptions about existing code
- Several ambiguous specifications that will cause implementation confusion
- Missing error handling specifications
- Overly ambitious scope for 5-week timeline
- Some feasibility gaps (WebSocket with LangGraph, audio embedding dimensionality)

**Verdict:** CHANGES_REQUESTED - The design is fundamentally sound but needs resolution of 9 HIGH severity issues before implementation can begin safely. The MEDIUM issues can be addressed during implementation with clarifications in code comments.

---

**Reviewed by:** Kiro Design Review Agent  
**Date:** 2024-11-30  
**Next Action:** Designer should address HIGH severity findings and resubmit for review.
