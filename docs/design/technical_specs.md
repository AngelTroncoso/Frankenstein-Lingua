# Frankenstein-Lingua: Especificaciones Técnicas Detalladas

**Versión:** 2.0.0 Hackathon Edition  
**Fecha:** Noviembre 2024  

---

## Tabla de Contenidos

1. [Multi-Agent Architecture con LangGraph](#1-multi-agent-architecture-con-langgraph)
2. [Advanced Multimodal Models](#2-advanced-multimodal-models)
3. [Real Audio Processing](#3-real-audio-processing)
4. [RAG System con ChromaDB](#4-rag-system-con-chromadb)
5. [FastAPI REST API](#5-fastapi-rest-api)
6. [Embeddings y Sistema de Comparación](#6-embeddings-y-sistema-de-comparación)
7. [Enhanced Streamlit UI](#7-enhanced-streamlit-ui)
8. [DevOps Infrastructure](#8-devops-infrastructure)
9. [Comprehensive Testing](#9-comprehensive-testing)
10. [Documentation](#10-documentation)

---

## 1. Multi-Agent Architecture con LangGraph

### 1.1 Arquitectura del StateGraph

**Archivo:** `src/agents/state_graph.py`

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

class SpeciesState(TypedDict):
    """Estado compartido entre agentes"""
    # Input
    observation: str
    audio_path: Optional[str]
    csv_path: Optional[str]
    images: Optional[List[bytes]]
    
    # Outputs progresivos
    species_detected: Optional[str]
    family: Optional[str]
    confidence: float
    audio_features: Optional[Dict]
    patterns_matched: List[Dict]
    translation: Optional[str]
    analysis_metrics: Optional[Dict]
    embeddings: Optional[np.ndarray]
    
    # Metadata
    agent_history: Annotated[List[str], operator.add]
    errors: Annotated[List[str], operator.add]
```

**Nodos del Grafo:**

1. **DecoderNode**: Primera identificación de especie
   - Input: `observation`, `audio_path`
   - Output: `species_detected`, `family`, `confidence` inicial
   - Lógica: Análisis de keywords + pattern matching + audio preliminar

2. **AudioProcessorNode**: Análisis profundo de audio
   - Input: `audio_path`, `species_detected`
   - Output: `audio_features`, `confidence` actualizada
   - Lógica: librosa features, comparación con templates de especie

3. **TranslatorNode**: Interpretación bioacústica
   - Input: `species_detected`, `audio_features`, `patterns_matched`
   - Output: `translation`
   - Lógica: RAG retrieval + LLM generation con contexto científico

4. **AnalysisNode**: Métricas cuantitativas y comparaciones
   - Input: Todo el estado acumulado
   - Output: `analysis_metrics`, `embeddings`
   - Lógica: Cálculo de Shannon entropy, comparación vectorial, clustering

**Edges Condicionales:**

```python
def should_process_audio(state: SpeciesState) -> str:
    """Decide si procesar audio o ir directo a traducción"""
    if state.get("audio_path") and os.path.exists(state["audio_path"]):
        return "audio_processor"
    return "translator"

def should_analyze(state: SpeciesState) -> str:
    """Decide si hacer análisis profundo"""
    if state["confidence"] > 70:
        return "analysis"
    return END
```

**Construcción del Grafo:**

```python
workflow = StateGraph(SpeciesState)

# Agregar nodos
workflow.add_node("decoder", DecoderAgent())
workflow.add_node("audio_processor", AudioProcessorAgent())
workflow.add_node("translator", TranslatorAgent())
workflow.add_node("analysis", AnalysisAgent())

# Definir edges
workflow.set_entry_point("decoder")
workflow.add_conditional_edges(
    "decoder",
    should_process_audio,
    {
        "audio_processor": "audio_processor",
        "translator": "translator"
    }
)
workflow.add_edge("audio_processor", "translator")
workflow.add_conditional_edges(
    "translator",
    should_analyze,
    {
        "analysis": "analysis",
        END: END
    }
)
workflow.add_edge("analysis", END)

# Compilar
app = workflow.compile()
```

### 1.2 Agentes Especializados

#### DecoderAgent

**Archivo:** `src/agents/decoder_agent.py`

**Responsabilidades:**
- Identificar especie a partir de observación textual
- Extraer keywords bioacústicas (coda, silbido, pant-hoot, rumble)
- Buscar patrones preliminares en base de conocimiento
- Calcular confianza inicial (0-100)

**Implementación:**

```python
class DecoderAgent:
    def __init__(self, pattern_matcher: PatternMatcher):
        self.pattern_matcher = pattern_matcher
        
    def __call__(self, state: SpeciesState) -> SpeciesState:
        observation = state["observation"].lower()
        
        # Keyword extraction
        species_keywords = {
            'delfín': ['delfín', 'silbido', 'firma', 'ultrasónico'],
            'cachalote': ['cachalote', 'coda', 'clic', 'rítmica'],
            'elefante': ['elefante', 'rumble', 'infrasónico', 'infrasound'],
            # ... más especies
        }
        
        detected_species = None
        max_matches = 0
        
        for species, keywords in species_keywords.items():
            matches = sum(1 for kw in keywords if kw in observation)
            if matches > max_matches:
                max_matches = matches
                detected_species = species
        
        # Buscar patrones
        patterns = self.pattern_matcher.search(detected_species, observation)
        
        # Calcular confianza
        confidence = min(max_matches * 25 + patterns[0]['score'] * 50, 95)
        
        return {
            **state,
            "species_detected": detected_species,
            "family": self._get_family(detected_species),
            "confidence": confidence,
            "patterns_matched": patterns,
            "agent_history": ["decoder"]
        }
    
    def _get_family(self, species: str) -> str:
        families = {
            'delfín': 'cetáceos',
            'cachalote': 'cetáceos',
            'bonobo': 'primates',
            # ...
        }
        return families.get(species, 'desconocido')
```

#### AudioProcessorAgent

**Archivo:** `src/agents/audio_processor_agent.py`

**Responsabilidades:**
- Cargar y validar archivos de audio (WAV/MP3/FLAC)
- Extraer features acústicas con librosa
- Detectar segmentos de vocalización
- Comparar con templates conocidos de la especie
- Actualizar confianza basado en análisis acústico

**Implementación:**

```python
class AudioProcessorAgent:
    def __init__(self, audio_analyzer: AudioAnalyzer):
        self.analyzer = audio_analyzer
        
    def __call__(self, state: SpeciesState) -> SpeciesState:
        audio_path = state.get("audio_path")
        if not audio_path:
            return {**state, "agent_history": state["agent_history"] + ["audio_processor_skipped"]}
        
        try:
            # Cargar audio
            y, sr = librosa.load(audio_path, sr=None)
            
            # Extraer features
            features = self.analyzer.extract_features(y, sr)
            
            # Comparar con templates de especie
            species = state["species_detected"]
            similarity = self.analyzer.compare_with_template(features, species)
            
            # Ajustar confianza
            audio_confidence = similarity * 100
            combined_confidence = (state["confidence"] * 0.6 + audio_confidence * 0.4)
            
            return {
                **state,
                "audio_features": features,
                "confidence": min(combined_confidence, 98),
                "agent_history": state["agent_history"] + ["audio_processor"]
            }
        except Exception as e:
            return {
                **state,
                "errors": state.get("errors", []) + [f"Audio processing error: {str(e)}"],
                "agent_history": state["agent_history"] + ["audio_processor_error"]
            }
```

#### TranslatorAgent

**Archivo:** `src/agents/translator_agent.py`

**Responsabilidades:**
- Recuperar contexto científico vía RAG
- Generar interpretación bioacústica con LLM
- Incluir citas científicas relevantes
- Producir disclaimer apropiado

**Implementación:**

```python
class TranslatorAgent:
    def __init__(self, rag_engine: RAGEngine, llm_selector: LLMSelector):
        self.rag = rag_engine
        self.llm_selector = llm_selector
        
    def __call__(self, state: SpeciesState) -> SpeciesState:
        # Recuperar contexto científico
        query = f"{state['species_detected']} {state['observation']}"
        retrieved_docs = self.rag.retrieve(query, top_k=3)
        
        # Construir prompt
        context = "\n".join([doc['content'] for doc in retrieved_docs])
        
        prompt = f"""Como especialista en bioacústica, interpreta esta señal:

Especie: {state['species_detected']} ({state['family']})
Observación: {state['observation']}

Contexto científico:
{context}

Genera una interpretación rigurosa de lo que el animal está comunicando."""

        # Seleccionar y llamar LLM
        llm = self.llm_selector.select(task="translation")
        translation = llm.invoke(prompt)
        
        return {
            **state,
            "translation": translation,
            "agent_history": state["agent_history"] + ["translator"]
        }
```

#### AnalysisAgent

**Archivo:** `src/agents/analysis_agent.py`

**Responsabilidades:**
- Calcular métricas cuantitativas (Shannon entropy, etc.)
- Generar embeddings de vocalización
- Buscar vocalizaciones similares
- Realizar clustering si hay múltiples muestras
- Producir visualizaciones (t-SNE/UMAP)

### 1.3 Persistent Memory y Checkpointing

**Configuración:**

```python
from langgraph.checkpoint.memory import MemorySaver

# Para desarrollo: memoria en RAM
checkpointer = MemorySaver()

# Para producción: persistencia en disco
from langgraph.checkpoint.sqlite import SqliteSaver
checkpointer = SqliteSaver("checkpoints.db")

app = workflow.compile(checkpointer=checkpointer)

# Invocar con thread_id para persistencia
result = app.invoke(
    input_state,
    config={"configurable": {"thread_id": "session_123"}}
)

# Recuperar estado intermedio
snapshot = app.get_state(config={"configurable": {"thread_id": "session_123"}})
```

---

## 2. Advanced Multimodal Models

### 2.1 LLM Selector con Fallback

**Archivo:** `src/models/llm_selector.py`

**Estrategia de Selección:**

```python
class LLMSelector:
    def __init__(self):
        self.providers = {
            "openai": OpenAIProvider(),
            "anthropic": AnthropicProvider(),
            "google": GoogleProvider(),
            "demo": DemoProvider()
        }
        self.circuit_breakers = {}
        
    def select(self, task: str, modality: str = "text") -> LLM:
        """Selecciona el mejor LLM para la tarea"""
        
        # Reglas de selección
        if modality == "vision":
            priority = ["openai", "google", "demo"]  # GPT-4o, Gemini Pro Vision
        elif task == "long_text":
            priority = ["anthropic", "openai", "demo"]  # Claude 3.5, GPT-4o
        else:
            priority = ["openai", "anthropic", "google", "demo"]
        
        # Intentar en orden con circuit breaker
        for provider_name in priority:
            if self._is_available(provider_name):
                try:
                    return self.providers[provider_name].get_llm()
                except Exception as e:
                    self._record_failure(provider_name)
                    logger.warning(f"Provider {provider_name} failed: {e}")
        
        # Fallback a demo
        return self.providers["demo"].get_llm()
    
    def _is_available(self, provider_name: str) -> bool:
        """Verifica si provider está disponible (circuit breaker)"""
        breaker = self.circuit_breakers.get(provider_name)
        if not breaker:
            return True
        
        # Si hay más de 3 fallos en 5 minutos, circuit abierto
        recent_failures = [f for f in breaker if f > time.time() - 300]
        return len(recent_failures) < 3
    
    def _record_failure(self, provider_name: str):
        if provider_name not in self.circuit_breakers:
            self.circuit_breakers[provider_name] = []
        self.circuit_breakers[provider_name].append(time.time())
```

### 2.2 Provider Implementations

**OpenAI Provider:**

```python
class OpenAIProvider:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        
    def get_llm(self) -> LLM:
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")
        
        return ChatOpenAI(
            api_key=self.api_key,
            model="gpt-4o-mini",  # o gpt-4o para multimodal
            temperature=0.7,
            max_retries=3,
            timeout=30
        )
```

**Anthropic Provider:**

```python
class AnthropicProvider:
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        
    def get_llm(self) -> LLM:
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        
        return ChatAnthropic(
            api_key=self.api_key,
            model="claude-3-5-sonnet-20241022",
            temperature=0.7,
            max_tokens=1000,
            timeout=30
        )
```

**Google Provider:**

```python
class GoogleProvider:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        
    def get_llm(self) -> LLM:
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not set")
        
        return ChatGoogleGenerativeAI(
            google_api_key=self.api_key,
            model="gemini-pro-vision",
            temperature=0.7
        )
```

### 2.3 Retry Mechanism

**Implementación con tenacity:**

```python
from tenacity import retry, stop_after_attempt, wait_exponential

class ResilientLLM:
    def __init__(self, llm: LLM):
        self.llm = llm
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def invoke(self, prompt: str) -> str:
        """Invoca LLM con retry automático"""
        try:
            return self.llm.invoke(prompt).content
        except Exception as e:
            logger.error(f"LLM invocation failed: {e}")
            raise
```

---

## 3. Real Audio Processing

### 3.1 Audio Analysis Pipeline

**Archivo:** `src/audio/analyzer.py`

**Clase Principal:**

```python
class AudioAnalyzer:
    SUPPORTED_FORMATS = ['.wav', '.mp3', '.flac', '.ogg']
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    
    def __init__(self):
        self.sample_rate = 22050  # Hz estándar
        
    def extract_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Extrae features completas de audio"""
        
        features = {}
        
        # 1. MFCC (Mel-Frequency Cepstral Coefficients)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        features['mfcc'] = {
            'mean': np.mean(mfccs, axis=1).tolist(),
            'std': np.std(mfccs, axis=1).tolist(),
            'shape': mfccs.shape
        }
        
        # 2. Espectrograma (STFT)
        D = librosa.stft(y)
        S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
        features['spectrogram'] = {
            'shape': S_db.shape,
            'mean_power': float(np.mean(S_db)),
            'max_power': float(np.max(S_db))
        }
        
        # 3. Mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        features['mel_spectrogram'] = {
            'shape': mel_spec_db.shape,
            'mean': float(np.mean(mel_spec_db)),
            'data': mel_spec_db.tolist()  # Para visualización
        }
        
        # 4. Chroma features
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        features['chroma'] = {
            'mean': np.mean(chroma, axis=1).tolist(),
            'std': np.std(chroma, axis=1).tolist()
        }
        
        # 5. Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        spectral_contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        
        features['spectral'] = {
            'centroid_mean': float(np.mean(spectral_centroids)),
            'centroid_std': float(np.std(spectral_centroids)),
            'rolloff_mean': float(np.mean(spectral_rolloff)),
            'contrast_mean': np.mean(spectral_contrast, axis=1).tolist()
        }
        
        # 6. Zero-crossing rate
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        features['zero_crossing_rate'] = {
            'mean': float(np.mean(zcr)),
            'std': float(np.std(zcr))
        }
        
        # 7. Tempo y beats
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        features['rhythm'] = {
            'tempo': float(tempo),
            'num_beats': len(beats)
        }
        
        return features
```

### 3.2 Bioacoustic Pattern Detection

**Archivo:** `src/audio/pattern_detector.py`

```python
class BioacousticPatternDetector:
    def __init__(self):
        self.templates = self._load_templates()
        
    def detect_clicks(self, y: np.ndarray, sr: int) -> List[Dict]:
        """Detecta clics (cachalotes, delfines)"""
        # Onset detection para pulsos
        onset_frames = librosa.onset.onset_detect(
            y=y, sr=sr,
            units='frames',
            hop_length=512,
            backtrack=False
        )
        
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)
        
        # Analizar intervalos entre clics
        if len(onset_times) > 1:
            intervals = np.diff(onset_times)
            
            # Patrón rítmico característico de codas
            if self._is_coda_pattern(intervals):
                return [{
                    'type': 'coda_pattern',
                    'num_clicks': len(onset_times),
                    'intervals': intervals.tolist(),
                    'confidence': 0.85
                }]
        
        return []
    
    def detect_whistles(self, y: np.ndarray, sr: int) -> List[Dict]:
        """Detecta silbidos (delfines)"""
        # Extraer contorno de frecuencia
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        
        # Encontrar contornos continuos
        contours = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                contours.append(pitch)
        
        # Silbidos típicamente >4kHz, duración >0.5s
        if len(contours) > sr * 0.5 / 512:
            mean_freq = np.mean(contours)
            if mean_freq > 4000:
                return [{
                    'type': 'whistle',
                    'mean_frequency': float(mean_freq),
                    'duration': len(contours) * 512 / sr,
                    'confidence': 0.80
                }]
        
        return []
    
    def detect_infrasound(self, y: np.ndarray, sr: int) -> List[Dict]:
        """Detecta infrasonidos (elefantes)"""
        # Filtro pasa-bajo para <100 Hz
        from scipy.signal import butter, filtfilt
        
        nyquist = sr / 2
        low_cutoff = 100 / nyquist
        b, a = butter(4, low_cutoff, btype='low')
        y_filtered = filtfilt(b, a, y)
        
        # Detectar energía en banda baja
        low_energy = np.sum(y_filtered ** 2)
        total_energy = np.sum(y ** 2)
        
        if low_energy / total_energy > 0.6:
            return [{
                'type': 'infrasound',
                'low_freq_energy_ratio': float(low_energy / total_energy),
                'confidence': 0.75
            }]
        
        return []
```

### 3.3 Audio File Validation

**Archivo:** `src/audio/validator.py`

```python
class AudioValidator:
    MAX_SIZE = 10 * 1024 * 1024  # 10 MB
    ALLOWED_FORMATS = ['.wav', '.mp3', '.flac', '.ogg']
    MIN_DURATION = 0.1  # segundos
    MAX_DURATION = 60.0  # segundos
    
    def validate(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """Valida archivo de audio"""
        
        # 1. Verificar existencia
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        # 2. Verificar tamaño
        file_size = os.path.getsize(file_path)
        if file_size > self.MAX_SIZE:
            return False, f"File too large: {file_size} bytes (max {self.MAX_SIZE})"
        
        # 3. Verificar formato
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in self.ALLOWED_FORMATS:
            return False, f"Unsupported format: {ext}"
        
        # 4. Intentar cargar con librosa
        try:
            y, sr = librosa.load(file_path, sr=None, duration=self.MAX_DURATION)
        except Exception as e:
            return False, f"Cannot load audio: {str(e)}"
        
        # 5. Verificar duración
        duration = len(y) / sr
        if duration < self.MIN_DURATION:
            return False, f"Audio too short: {duration}s (min {self.MIN_DURATION})"
        
        return True, None
```

---

## 4. RAG System con ChromaDB

### 4.1 Database Schema

**Colecciones ChromaDB:**

#### Collection: `vocalizations`

```python
{
    "id": "vocalization_001",
    "embedding": [0.123, -0.456, ...],  # 384-dim vector
    "metadata": {
        "species": "delfín mular",
        "family": "cetáceos",
        "type": "silbido firma",
        "frequency_range": "4-22 kHz",
        "duration": 1.2,
        "source": "recording_2023_05_15.wav",
        "timestamp": "2023-05-15T10:30:00Z"
    },
    "document": "Silbido firma individual de delfín mular con modulación ascendente..."
}
```

#### Collection: `patterns`

```python
{
    "id": "pattern_003",
    "embedding": [0.789, -0.234, ...],
    "metadata": {
        "species": "cachalote",
        "family": "cetáceos",
        "pattern_type": "coda rítmica",
        "confidence_base": 90,
        "source_paper": "Sharma et al., Nature Communications 2024"
    },
    "document": "Coda rítmica de clics con patrón 1+1+3 y modulación de tempo..."
}
```

#### Collection: `papers`

```python
{
    "id": "paper_ceti_2024",
    "embedding": [0.345, 0.678, ...],
    "metadata": {
        "title": "Contextual and combinatorial structure in sperm whale vocalisations",
        "authors": "Sharma et al.",
        "journal": "Nature Communications",
        "year": 2024,
        "species": ["cachalote"],
        "topics": ["combinatoria", "sintaxis", "codas"]
    },
    "document": "Abstract: Sperm whales exchange patterns of clicks called codas..."
}
```

#### Collection: `species_profiles`

```python
{
    "id": "species_delfin_mular",
    "embedding": [0.567, -0.890, ...],
    "metadata": {
        "species": "delfín mular",
        "scientific_name": "Tursiops truncatus",
        "family": "cetáceos",
        "communication_types": ["silbido firma", "clics", "burst pulses"],
        "frequency_range": "4000-22000 Hz"
    },
    "document": "El delfín mular utiliza silbidos firma individuales como identificadores..."
}
```

### 4.2 RAG Engine Implementation

**Archivo:** `src/rag/rag_engine.py`

```python
class RAGEngine:
    def __init__(self, chroma_client: chromadb.Client, embedder: SentenceTransformer):
        self.client = chroma_client
        self.embedder = embedder
        
        # Obtener/crear colecciones
        self.collections = {
            'vocalizations': self.client.get_or_create_collection(
                name="vocalizations",
                metadata={"hnsw:space": "cosine"}
            ),
            'patterns': self.client.get_or_create_collection(
                name="patterns",
                metadata={"hnsw:space": "cosine"}
            ),
            'papers': self.client.get_or_create_collection(
                name="papers",
                metadata={"hnsw:space": "cosine"}
            ),
            'species_profiles': self.client.get_or_create_collection(
                name="species_profiles",
                metadata={"hnsw:space": "cosine"}
            )
        }
    
    def retrieve(
        self,
        query: str,
        collection_name: str = "patterns",
        top_k: int = 3,
        filter_dict: Optional[Dict] = None
    ) -> List[Dict]:
        """Recupera documentos relevantes"""
        
        # Generar embedding de query
        query_embedding = self.embedder.encode(query).tolist()
        
        # Buscar en colección
        collection = self.collections[collection_name]
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_dict
        )
        
        # Formatear resultados
        retrieved_docs = []
        for i in range(len(results['ids'][0])):
            retrieved_docs.append({
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i],
                'relevance_score': 1 - results['distances'][0][i]  # cosine similarity
            })
        
        return retrieved_docs
    
    def add_document(
        self,
        collection_name: str,
        document: str,
        metadata: Dict,
        doc_id: Optional[str] = None
    ):
        """Agrega documento a colección"""
        
        # Generar embedding
        embedding = self.embedder.encode(document).tolist()
        
        # Generar ID si no se proporciona
        if not doc_id:
            doc_id = hashlib.md5(document.encode()).hexdigest()
        
        # Agregar a colección
        collection = self.collections[collection_name]
        collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[document],
            metadatas=[metadata]
        )
    
    def search_by_species(self, species: str, top_k: int = 5) -> List[Dict]:
        """Búsqueda específica por especie en todas las colecciones"""
        
        all_results = []
        
        for collection_name in self.collections:
            try:
                results = self.retrieve(
                    query=species,
                    collection_name=collection_name,
                    top_k=top_k,
                    filter_dict={"species": species}
                )
                all_results.extend(results)
            except:
                continue
        
        # Ordenar por relevancia
        all_results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return all_results[:top_k]
```

### 4.3 Data Ingestion Pipeline

**Archivo:** `src/rag/ingest.py`

```python
class DataIngestion:
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        
    def ingest_patterns(self, patterns_json_path: str):
        """Ingesta patrones desde JSON existente"""
        
        with open(patterns_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for pattern in data['patrones']:
            document = f"{pattern['especie']} - {pattern['señal']}: {pattern['significado']}"
            
            metadata = {
                'species': pattern['especie'],
                'family': pattern['familia'],
                'pattern_type': pattern['tipo'],
                'confidence_base': pattern['confianza_base'],
                'source_paper': pattern['fuente']
            }
            
            self.rag.add_document(
                collection_name='patterns',
                document=document,
                metadata=metadata,
                doc_id=f"pattern_{pattern['id']}"
            )
    
    def ingest_papers(self, papers_csv_path: str):
        """Ingesta papers científicos desde CSV"""
        
        df = pd.read_csv(papers_csv_path)
        
        for _, row in df.iterrows():
            document = f"{row['title']}. {row['abstract']}"
            
            metadata = {
                'title': row['title'],
                'authors': row['authors'],
                'journal': row['journal'],
                'year': int(row['year']),
                'species': row['species'].split(','),
                'topics': row['topics'].split(',')
            }
            
            self.rag.add_document(
                collection_name='papers',
                document=document,
                metadata=metadata
            )
```

### 4.4 Embedding Model

**Modelo recomendado:** `sentence-transformers/all-MiniLM-L6-v2`

**Justificación:**
- 384 dimensiones (ligero)
- Buena performance en tareas semánticas
- Fast inference
- Open source

**Alternativas:**
- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (multilingüe)
- `intfloat/e5-small-v2` (mejor performance, más pesado)

---

## 5. FastAPI REST API

### 5.1 API Structure

**Archivo:** `src/api/main.py`

```python
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

app = FastAPI(
    title="Frankenstein-Lingua API",
    description="Bioacoustic Decoding and Inter-Species Communication API",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: especificar origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Dependencias
security = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Validación de JWT (opcional)"""
    if not credentials:
        return None  # Usuario anónimo
    # Validar JWT token
    # ...
    return "authenticated_user"
```

### 5.2 Endpoints Specification

#### POST /api/v1/decode

**Descripción:** Decodifica audio + observación textual

**Request:**

```python
class DecodeRequest(BaseModel):
    observation: Optional[str] = None
    audio_base64: Optional[str] = None
    audio_format: Optional[str] = "wav"
    metadata: Optional[Dict] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "observation": "Un cachalote emite una coda rítmica 1+1+3",
                "audio_base64": "UklGRiQAAABXQVZFZm10IBAA...",
                "audio_format": "wav"
            }
        }

@app.post("/api/v1/decode", response_model=DecodeResponse)
@limiter.limit("10/minute")
async def decode_signal(
    request: Request,
    decode_req: DecodeRequest,
    current_user: Optional[str] = Depends(get_current_user)
):
    """Decodifica señal bioacústica"""
    
    try:
        # Guardar audio temporalmente si se proporciona
        audio_path = None
        if decode_req.audio_base64:
            audio_data = base64.b64decode(decode_req.audio_base64)
            audio_path = save_temp_audio(audio_data, decode_req.audio_format)
        
        # Ejecutar StateGraph
        result = await agent_app.ainvoke({
            "observation": decode_req.observation or "",
            "audio_path": audio_path
        })
        
        # Limpiar archivo temporal
        if audio_path:
            os.remove(audio_path)
        
        return DecodeResponse(
            species=result["species_detected"],
            family=result["family"],
            confidence=result["confidence"],
            translation=result["translation"],
            audio_features=result.get("audio_features"),
            analysis_metrics=result.get("analysis_metrics"),
            patterns_matched=result.get("patterns_matched", [])
        )
        
    except Exception as e:
        logger.error(f"Decode error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

**Response:**

```python
class DecodeResponse(BaseModel):
    species: str
    family: str
    confidence: float
    translation: str
    audio_features: Optional[Dict] = None
    analysis_metrics: Optional[Dict] = None
    patterns_matched: List[Dict] = []
    disclaimer: str = "Este sistema es un modelo educativo..."
```

#### POST /api/v1/translate

**Descripción:** Traducción solo textual (sin audio)

```python
class TranslateRequest(BaseModel):
    observation: str
    csv_data: Optional[str] = None  # CSV en base64
    
@app.post("/api/v1/translate", response_model=TranslateResponse)
@limiter.limit("20/minute")
async def translate_observation(
    request: Request,
    translate_req: TranslateRequest
):
    """Traduce observación textual"""
    # Implementación similar a decode pero sin audio
```

#### POST /api/v1/analyze

**Descripción:** Análisis profundo con embeddings y comparación

```python
class AnalyzeRequest(BaseModel):
    audio_base64: str
    audio_format: str = "wav"
    compare_with_species: Optional[List[str]] = None
    
@app.post("/api/v1/analyze", response_model=AnalysisResponse)
@limiter.limit("5/minute")
async def analyze_audio(
    request: Request,
    analyze_req: AnalyzeRequest
):
    """Análisis completo de audio con comparaciones"""
    # 1. Procesar audio
    # 2. Extraer features
    # 3. Generar embeddings
    # 4. Comparar con especies solicitadas
    # 5. Visualizaciones (t-SNE)
```

#### GET /api/v1/search

**Descripción:** Búsqueda semántica en base de conocimiento

```python
@app.get("/api/v1/search", response_model=SearchResponse)
@limiter.limit("30/minute")
async def search_knowledge(
    request: Request,
    query: str,
    collection: str = "patterns",
    top_k: int = 5,
    species_filter: Optional[str] = None
):
    """Búsqueda semántica en ChromaDB"""
    
    filter_dict = {}
    if species_filter:
        filter_dict["species"] = species_filter
    
    results = rag_engine.retrieve(
        query=query,
        collection_name=collection,
        top_k=top_k,
        filter_dict=filter_dict if filter_dict else None
    )
    
    return SearchResponse(
        query=query,
        results=results,
        total_found=len(results)
    )
```

#### GET /api/v1/species/{name}

**Descripción:** Perfil detallado de especie

```python
@app.get("/api/v1/species/{name}", response_model=SpeciesProfile)
async def get_species_profile(name: str):
    """Obtiene perfil de especie"""
    
    # Buscar en ChromaDB collection species_profiles
    results = rag_engine.retrieve(
        query=name,
        collection_name="species_profiles",
        top_k=1
    )
    
    if not results:
        raise HTTPException(status_code=404, detail="Species not found")
    
    return SpeciesProfile(**results[0]['metadata'])
```

#### POST /api/v1/compare

**Descripción:** Comparar múltiples vocalizaciones

```python
class CompareRequest(BaseModel):
    vocalizations: List[VocalizationInput]
    
class VocalizationInput(BaseModel):
    species: str
    audio_base64: Optional[str] = None
    observation: Optional[str] = None
    
@app.post("/api/v1/compare", response_model=ComparisonResponse)
@limiter.limit("3/minute")
async def compare_vocalizations(
    request: Request,
    compare_req: CompareRequest
):
    """Compara múltiples vocalizaciones inter-especies"""
    # Implementar modo Frankenstein vía API
```

### 5.3 Authentication & Rate Limiting

**JWT Authentication (opcional):**

```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
```

**Rate Limiting Configuration:**

```python
# slowapi configuration
@app.get("/")
@limiter.limit("100/hour")  # 100 requests por hora
async def root(request: Request):
    return {"message": "Frankenstein-Lingua API"}

# Rate limits por endpoint:
# - /decode: 10/minute (procesamiento pesado)
# - /translate: 20/minute (más ligero)
# - /analyze: 5/minute (muy pesado)
# - /search: 30/minute (ligero)
```

### 5.4 Error Handling

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid input", "detail": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "An unexpected error occurred"}
    )
```

### 5.5 Health Checks

```python
@app.get("/health")
async def health_check():
    """Health check básico"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/ready")
async def readiness_check():
    """Readiness check con verificación de dependencias"""
    
    checks = {
        "api": "ok",
        "chromadb": "unknown",
        "llm": "unknown"
    }
    
    # Verificar ChromaDB
    try:
        chroma_client.heartbeat()
        checks["chromadb"] = "ok"
    except:
        checks["chromadb"] = "error"
    
    # Verificar LLM (demo mode siempre ok)
    checks["llm"] = "ok" if os.getenv("OPENAI_API_KEY") or True else "demo"
    
    all_ok = all(v in ["ok", "demo"] for v in checks.values())
    
    return {
        "ready": all_ok,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }
```

---

## 6. Embeddings y Sistema de Comparación

### 6.1 Embedding Generation Pipeline

**Archivo:** `src/embeddings/generator.py`

```python
class EmbeddingGenerator:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.dimension = 384  # para all-MiniLM-L6-v2
        
    def generate_from_audio_features(self, features: Dict) -> np.ndarray:
        """Genera embedding desde features de audio"""
        
        # Concatenar features numéricas relevantes
        feature_vector = []
        
        # MFCC means (20 valores)
        feature_vector.extend(features['mfcc']['mean'])
        
        # Spectral features
        feature_vector.append(features['spectral']['centroid_mean'])
        feature_vector.append(features['spectral']['rolloff_mean'])
        feature_vector.extend(features['spectral']['contrast_mean'][:7])  # 7 bands
        
        # Chroma means (12 valores)
        feature_vector.extend(features['chroma']['mean'])
        
        # Zero-crossing rate
        feature_vector.append(features['zero_crossing_rate']['mean'])
        
        # Tempo
        feature_vector.append(features['rhythm']['tempo'] / 200.0)  # normalize
        
        # Total: ~42 features
        feature_vector = np.array(feature_vector, dtype=np.float32)
        
        # Normalizar
        feature_vector = feature_vector / (np.linalg.norm(feature_vector) + 1e-8)
        
        # Expandir a 384 dimensiones con padding
        embedding = np.zeros(self.dimension, dtype=np.float32)
        embedding[:len(feature_vector)] = feature_vector
        
        return embedding
    
    def generate_from_text(self, text: str) -> np.ndarray:
        """Genera embedding desde texto"""
        return self.model.encode(text, convert_to_numpy=True)
    
    def generate_hybrid(self, text: str, audio_features: Dict, alpha: float = 0.5) -> np.ndarray:
        """Genera embedding híbrido (texto + audio)"""
        
        text_emb = self.generate_from_text(text)
        audio_emb = self.generate_from_audio_features(audio_features)
        
        # Combinación ponderada
        hybrid_emb = alpha * text_emb + (1 - alpha) * audio_emb
        
        # Renormalizar
        hybrid_emb = hybrid_emb / (np.linalg.norm(hybrid_emb) + 1e-8)
        
        return hybrid_emb
```

### 6.2 Similarity Search

**Archivo:** `src/embeddings/similarity.py`

```python
class SimilaritySearcher:
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        
    def find_similar_vocalizations(
        self,
        query_embedding: np.ndarray,
        top_k: int = 10,
        species_filter: Optional[str] = None
    ) -> List[Dict]:
        """Encuentra vocalizaciones similares"""
        
        filter_dict = {"species": species_filter} if species_filter else None
        
        results = self.rag.collections['vocalizations'].query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where=filter_dict
        )
        
        # Formatear con scores de similitud
        similar_vocs = []
        for i in range(len(results['ids'][0])):
            similar_vocs.append({
                'id': results['ids'][0][i],
                'species': results['metadatas'][0][i]['species'],
                'type': results['metadatas'][0][i]['type'],
                'similarity_score': 1 - results['distances'][0][i],
                'distance': results['distances'][0][i]
            })
        
        return similar_vocs
    
    def compare_species_patterns(
        self,
        species_a: str,
        species_b: str
    ) -> Dict:
        """Compara patrones comunicativos entre especies"""
        
        # Obtener todos los patrones de ambas especies
        patterns_a = self.rag.retrieve(
            query=species_a,
            collection_name="patterns",
            top_k=10,
            filter_dict={"species": species_a}
        )
        
        patterns_b = self.rag.retrieve(
            query=species_b,
            collection_name="patterns",
            top_k=10,
            filter_dict={"species": species_b}
        )
        
        # Calcular similitud promedio entre patrones
        similarities = []
        for pa in patterns_a:
            for pb in patterns_b:
                # Similitud coseno entre embeddings (via distancia)
                sim = 1 - cosine_distance(pa['embedding'], pb['embedding'])
                similarities.append(sim)
        
        avg_similarity = np.mean(similarities) if similarities else 0.0
        
        return {
            'species_a': species_a,
            'species_b': species_b,
            'avg_similarity': float(avg_similarity),
            'num_patterns_a': len(patterns_a),
            'num_patterns_b': len(patterns_b),
            'interpretation': self._interpret_similarity(avg_similarity)
        }
    
    def _interpret_similarity(self, score: float) -> str:
        if score > 0.8:
            return "Alta convergencia comunicativa"
        elif score > 0.6:
            return "Similitud moderada"
        elif score > 0.4:
            return "Baja similitud"
        else:
            return "Patrones divergentes"
```

### 6.3 Clustering

**Archivo:** `src/embeddings/clustering.py`

```python
from sklearn.cluster import DBSCAN, HDBSCAN
import umap
from sklearn.manifold import TSNE

class VocalizationClusterer:
    def __init__(self):
        pass
        
    def cluster_vocalizations(
        self,
        embeddings: np.ndarray,
        method: str = "hdbscan",
        **kwargs
    ) -> np.ndarray:
        """Clustering de vocalizaciones"""
        
        if method == "dbscan":
            clusterer = DBSCAN(
                eps=kwargs.get('eps', 0.3),
                min_samples=kwargs.get('min_samples', 5),
                metric='cosine'
            )
        elif method == "hdbscan":
            clusterer = HDBSCAN(
                min_cluster_size=kwargs.get('min_cluster_size', 5),
                metric='euclidean'
            )
        else:
            raise ValueError(f"Unknown clustering method: {method}")
        
        labels = clusterer.fit_predict(embeddings)
        
        return labels
    
    def reduce_dimensions_tsne(
        self,
        embeddings: np.ndarray,
        n_components: int = 2,
        perplexity: int = 30
    ) -> np.ndarray:
        """Reducción dimensional con t-SNE"""
        
        tsne = TSNE(
            n_components=n_components,
            perplexity=perplexity,
            random_state=42,
            n_jobs=-1
        )
        
        reduced = tsne.fit_transform(embeddings)
        
        return reduced
    
    def reduce_dimensions_umap(
        self,
        embeddings: np.ndarray,
        n_components: int = 2,
        n_neighbors: int = 15
    ) -> np.ndarray:
        """Reducción dimensional con UMAP"""
        
        reducer = umap.UMAP(
            n_components=n_components,
            n_neighbors=n_neighbors,
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        
        reduced = reducer.fit_transform(embeddings)
        
        return reduced
```

### 6.4 Visualization Data Preparation

**Archivo:** `src/embeddings/visualization.py`

```python
class VisualizationDataPrep:
    def __init__(self, clusterer: VocalizationClusterer):
        self.clusterer = clusterer
        
    def prepare_comparison_data(
        self,
        vocalizations: List[Dict],
        method: str = "umap"
    ) -> pd.DataFrame:
        """Prepara datos para visualización de comparación"""
        
        # Extraer embeddings y metadata
        embeddings = np.array([v['embedding'] for v in vocalizations])
        
        # Reducción dimensional
        if method == "tsne":
            coords_2d = self.clusterer.reduce_dimensions_tsne(embeddings)
        else:
            coords_2d = self.clusterer.reduce_dimensions_umap(embeddings)
        
        # Clustering
        labels = self.clusterer.cluster_vocalizations(embeddings)
        
        # Crear DataFrame para Plotly
        df = pd.DataFrame({
            'x': coords_2d[:, 0],
            'y': coords_2d[:, 1],
            'species': [v['species'] for v in vocalizations],
            'type': [v['type'] for v in vocalizations],
            'cluster': labels,
            'id': [v['id'] for v in vocalizations]
        })
        
        return df
```

---

## 7. Enhanced Streamlit UI

### 7.1 UI Structure Improvements

**Archivo:** `app.py` (enhanced)

**Nuevas features:**

1. **Audio Upload & Preview**

```python
def tab_audio_analysis():
    st.header("Análisis de Audio Real", icon=":material/waveform:")
    
    with st.container(border=True):
        uploaded_file = st.file_uploader(
            "Sube un archivo de audio",
            type=['wav', 'mp3', 'flac', 'ogg'],
            help="Formatos soportados: WAV, MP3, FLAC, OGG (máx 10MB)"
        )
        
        if uploaded_file:
            # Preview del audio
            st.audio(uploaded_file, format=f'audio/{uploaded_file.type.split("/")[1]}')
            
            # Metadatos del archivo
            file_size = len(uploaded_file.getvalue())
            st.caption(f"📁 {uploaded_file.name} ({file_size / 1024:.1f} KB)")
            
            if st.button("🔬 Analizar Audio", type="primary"):
                with st.spinner("Procesando audio..."):
                    # Guardar temporalmente
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{uploaded_file.name.split(".")[-1]}') as tmp:
                        tmp.write(uploaded_file.getvalue())
                        tmp_path = tmp.name
                    
                    # Llamar API
                    response = requests.post(
                        f"{API_URL}/api/v1/decode",
                        json={
                            "audio_base64": base64.b64encode(uploaded_file.getvalue()).decode(),
                            "audio_format": uploaded_file.name.split(".")[-1]
                        }
                    )
                    
                    result = response.json()
                    
                    # Mostrar resultados
                    mostrar_resultado_audio(result)
                    
                    # Limpiar
                    os.remove(tmp_path)
```

2. **Plotly Interactive Visualizations**

```python
def mostrar_espectrograma_interactivo(audio_features: Dict):
    """Espectrograma interactivo 3D con Plotly"""
    
    mel_spec_data = np.array(audio_features['mel_spectrogram']['data'])
    
    # Crear figura 3D
    fig = go.Figure(data=[go.Surface(
        z=mel_spec_data,
        colorscale='Viridis',
        colorbar=dict(title="Potencia (dB)")
    )])
    
    fig.update_layout(
        title="Mel-Spectrogram 3D Interactivo",
        scene=dict(
            xaxis_title="Tiempo (frames)",
            yaxis_title="Mel Frequency Bin",
            zaxis_title="Potencia (dB)"
        ),
        height=500,
        template="plotly_dark"
    )
    
    st.plotly_chart(fig, use_container_width=True)

def mostrar_comparacion_especies_plotly(comparison_df: pd.DataFrame):
    """Visualización de comparación inter-especies con Plotly"""
    
    fig = px.scatter(
        comparison_df,
        x='x',
        y='y',
        color='species',
        hover_data=['type', 'cluster'],
        title="Visualización UMAP de Vocalizaciones Inter-Especies",
        labels={'x': 'UMAP 1', 'y': 'UMAP 2'},
        template="plotly_dark"
    )
    
    fig.update_traces(marker=dict(size=10, opacity=0.7))
    fig.update_layout(height=600)
    
    st.plotly_chart(fig, use_container_width=True)
```

3. **Real-time Metrics Dashboard**

```python
def mostrar_dashboard_metricas():
    """Dashboard de métricas en tiempo real"""
    
    st.subheader("📊 Métricas del Sistema")
    
    # Métricas en columnas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Análisis Totales",
            st.session_state.get('total_analyses', 0),
            delta="+1" if st.session_state.get('last_analysis') else None
        )
    
    with col2:
        avg_confidence = np.mean([h['confianza'] for h in st.session_state.historial]) if st.session_state.historial else 0
        st.metric(
            "Confianza Promedio",
            f"{avg_confidence:.1f}%",
            delta=f"{avg_confidence - 75:.1f}%" if avg_confidence > 0 else None
        )
    
    with col3:
        especies_unicas = len(set([h['tipo'] for h in st.session_state.historial]))
        st.metric("Especies Detectadas", especies_unicas)
    
    with col4:
        st.metric("Patrones en BD", 20)
    
    # Gráfico de evolución de confianza
    if len(st.session_state.historial) > 1:
        df_hist = pd.DataFrame(st.session_state.historial)
        fig = px.line(
            df_hist,
            x=df_hist.index,
            y='confianza',
            title="Evolución de Confianza",
            labels={'x': 'Análisis #', 'confianza': 'Confianza (%)'},
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)
```

4. **Species Comparison Tool**

```python
def tab_comparacion_especies():
    """Herramienta de comparación inter-especies"""
    
    st.header("🔀 Comparación de Especies", icon=":material/compare:")
    
    with st.container(border=True):
        especies_disponibles = [
            "delfín mular", "cachalote", "ballena jorobada", "orca",
            "bonobo", "chimpancé", "mono vervet",
            "cuervo", "loro gris africano", "carbonero japonés",
            "elefante africano"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            especies_seleccionadas = st.multiselect(
                "Selecciona especies a comparar (2-4)",
                especies_disponibles,
                default=["delfín mular", "cachalote"]
            )
        
        with col2:
            metrica_comparacion = st.selectbox(
                "Métrica de comparación",
                ["Similitud de patrones", "Rango de frecuencias", "Complejidad sintáctica"]
            )
        
        if len(especies_seleccionadas) >= 2:
            if st.button("🔬 Comparar Especies", type="primary"):
                with st.spinner("Comparando patrones bioacústicos..."):
                    # Llamar API de comparación
                    response = requests.post(
                        f"{API_URL}/api/v1/compare",
                        json={
                            "species": especies_seleccionadas,
                            "metric": metrica_comparacion
                        }
                    )
                    
                    comparison_data = response.json()
                    
                    # Visualizar resultados
                    mostrar_resultados_comparacion(comparison_data)
        else:
            st.info("Selecciona al menos 2 especies para comparar")
```

### 7.2 Improved Styling

**Mantener estética Bio-Cybernetic Lab con mejoras:**

```python
def inyectar_estilos_futuristas_v2():
    """Estilos mejorados con soporte para Plotly y nuevas features"""
    st.markdown("""
    <style>
    /* ... estilos existentes ... */
    
    /* Plotly chart container styling */
    .js-plotly-plot {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0, 242, 254, 0.15);
    }
    
    /* File uploader styling */
    [data-testid="stFileUploader"] {
        background: rgba(9, 15, 28, 0.85);
        border: 2px dashed rgba(0, 242, 254, 0.3);
        border-radius: 12px;
        padding: 20px;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(0, 242, 254, 0.6);
        background: rgba(9, 15, 28, 0.95);
    }
    
    /* Audio player styling */
    audio {
        width: 100%;
        border-radius: 8px;
        filter: drop-shadow(0 2px 10px rgba(0, 242, 254, 0.2));
    }
    
    /* Metrics enhancement */
    [data-testid="stMetricDelta"] {
        font-family: 'JetBrains Mono', monospace;
    }
    </style>
    """, unsafe_allow_html=True)
```

---

## 8. DevOps Infrastructure

### 8.1 Multi-Stage Dockerfile

**Archivo:** `docker/Dockerfile.api`

```dockerfile
# Stage 1: Build dependencies
FROM python:3.11-slim as builder

WORKDIR /build

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY src/ ./src/
COPY data/ ./data/
COPY .env.example .env

# Make sure scripts in .local are usable
ENV PATH=/root/.local/bin:$PATH

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Archivo:** `docker/Dockerfile.streamlit`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app.py .
COPY agent/ ./agent/
COPY assets/ ./assets/
COPY data/ ./data/
COPY .streamlit/ ./.streamlit/
COPY .env.example .env

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 8.2 Docker Compose

**Archivo:** `docker-compose.yml`

```yaml
version: '3.8'

services:
  # ChromaDB Vector Database
  chromadb:
    image: chromadb/chroma:latest
    container_name: frankenstein-chromadb
    ports:
      - "8001:8000"
    volumes:
      - chroma_data:/chroma/chroma
    environment:
      - IS_PERSISTENT=TRUE
      - ANONYMIZED_TELEMETRY=FALSE
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/heartbeat"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - frankenstein-network

  # FastAPI Backend
  api:
    build:
      context: .
      dockerfile: docker/Dockerfile.api
    container_name: frankenstein-api
    ports:
      - "8000:8000"
    environment:
      - CHROMA_HOST=chromadb
      - CHROMA_PORT=8000
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - audio_temp:/tmp/audio
    depends_on:
      chromadb:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - frankenstein-network
    restart: unless-stopped

  # Streamlit Frontend
  streamlit:
    build:
      context: .
      dockerfile: docker/Dockerfile.streamlit
    container_name: frankenstein-streamlit
    ports:
      - "8501:8501"
    environment:
      - API_URL=http://api:8000
      - STREAMLIT_SERVER_PORT=8501
      - STREAMLIT_SERVER_ADDRESS=0.0.0.0
    depends_on:
      api:
        condition: service_healthy
    networks:
      - frankenstein-network
    restart: unless-stopped

volumes:
  chroma_data:
    driver: local
  audio_temp:
    driver: local

networks:
  frankenstein-network:
    driver: bridge
```

### 8.3 GitHub Actions CI/CD

**Archivo:** `.github/workflows/ci-cd.yml`

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  # Job 1: Linting y Code Quality
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install flake8 black isort mypy
      
      - name: Run Black
        run: black --check .
      
      - name: Run isort
        run: isort --check-only .
      
      - name: Run Flake8
        run: flake8 src/ tests/ --max-line-length=100
      
      - name: Run mypy
        run: mypy src/ --ignore-missing-imports

  # Job 2: Unit Tests
  test:
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install system dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y libsndfile1 ffmpeg
      
      - name: Install Python dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      
      - name: Run tests with coverage
        run: |
          pytest --cov=src --cov-report=xml --cov-report=html -v
      
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
          fail_ci_if_error: false

  # Job 3: Integration Tests
  integration-test:
    runs-on: ubuntu-latest
    needs: test
    services:
      chromadb:
        image: chromadb/chroma:latest
        ports:
          - 8001:8000
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y libsndfile1 ffmpeg
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-asyncio
      
      - name: Run integration tests
        run: |
          pytest tests/integration/ -v
        env:
          CHROMA_HOST: localhost
          CHROMA_PORT: 8001

  # Job 4: Build Docker Images
  build:
    runs-on: ubuntu-latest
    needs: [test, integration-test]
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      
      - name: Login to DockerHub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}
      
      - name: Build and push API image
        uses: docker/build-push-action@v4
        with:
          context: .
          file: docker/Dockerfile.api
          push: true
          tags: |
            ${{ secrets.DOCKERHUB_USERNAME }}/frankenstein-api:latest
            ${{ secrets.DOCKERHUB_USERNAME }}/frankenstein-api:${{ github.sha }}
      
      - name: Build and push Streamlit image
        uses: docker/build-push-action@v4
        with:
          context: .
          file: docker/Dockerfile.streamlit
          push: true
          tags: |
            ${{ secrets.DOCKERHUB_USERNAME }}/frankenstein-streamlit:latest
            ${{ secrets.DOCKERHUB_USERNAME }}/frankenstein-streamlit:${{ github.sha }}

  # Job 5: Deploy (placeholder)
  deploy:
    runs-on: ubuntu-latest
    needs: build
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to production
        run: |
          echo "Deployment would happen here"
          # Add actual deployment steps (e.g., update k8s, trigger cloud run, etc.)
```

### 8.4 Environment Variable Management

**Archivo:** `.env.example`

```bash
# LLM Providers
LLM_PROVIDER=demo  # demo, openai, anthropic, google
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
GOOGLE_API_KEY=
GOOGLE_MODEL=gemini-pro-vision

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8001
CHROMA_PERSIST_DIRECTORY=./chroma_data

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
JWT_SECRET_KEY=change-this-secret-key-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=20

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json  # json or text
LOG_FILE=./logs/frankenstein.log

# Audio Processing
MAX_AUDIO_SIZE_MB=10
AUDIO_TEMP_DIR=/tmp/audio
AUDIO_SUPPORTED_FORMATS=wav,mp3,flac,ogg

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Application
APP_NAME=Frankenstein-Lingua
APP_VERSION=2.0.0
DEBUG=false
```

### 8.5 Structured Logging

**Archivo:** `src/utils/logger.py`

```python
import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict

class JSONFormatter(logging.Formatter):
    """Formatter para logs en formato JSON"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Agregar exception info si existe
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Agregar campos custom
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        
        return json.dumps(log_data)

def setup_logger(name: str, level: str = "INFO", log_format: str = "json") -> logging.Logger:
    """Configura logger estructurado"""
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Handler para stdout
    handler = logging.StreamHandler(sys.stdout)
    
    if log_format == "json":
        handler.setFormatter(JSONFormatter())
    else:
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
    
    logger.addHandler(handler)
    
    return logger

# Logger global
logger = setup_logger("frankenstein", os.getenv("LOG_LEVEL", "INFO"), os.getenv("LOG_FORMAT", "json"))
```

**Uso en API:**

```python
from src.utils.logger import logger

@app.post("/api/v1/decode")
async def decode_signal(request: Request, decode_req: DecodeRequest):
    request_id = str(uuid.uuid4())
    
    logger.info(
        "Decode request received",
        extra={
            "request_id": request_id,
            "has_audio": bool(decode_req.audio_base64),
            "has_observation": bool(decode_req.observation)
        }
    )
    
    try:
        result = await process_decode(decode_req)
        
        logger.info(
            "Decode request completed",
            extra={
                "request_id": request_id,
                "species": result["species"],
                "confidence": result["confidence"]
            }
        )
        
        return result
        
    except Exception as e:
        logger.error(
            "Decode request failed",
            extra={"request_id": request_id},
            exc_info=True
        )
        raise
```

---

## 9. Comprehensive Testing

### 9.1 Testing Strategy

**Coverage objetivo: >80%**

**Niveles de testing:**
1. **Unit tests** (60% coverage target): Funciones individuales
2. **Integration tests** (15% coverage target): Interacciones entre componentes
3. **E2E tests** (5% coverage target): Flujos completos

### 9.2 Unit Tests

**Archivo:** `tests/unit/test_audio_analyzer.py`

```python
import pytest
import numpy as np
import librosa
from src.audio.analyzer import AudioAnalyzer

class TestAudioAnalyzer:
    @pytest.fixture
    def analyzer(self):
        return AudioAnalyzer()
    
    @pytest.fixture
    def sample_audio(self):
        # Generar audio sintético
        sr = 22050
        duration = 2.0
        frequency = 440.0  # A4
        t = np.linspace(0, duration, int(sr * duration))
        y = 0.5 * np.sin(2 * np.pi * frequency * t)
        return y, sr
    
    def test_extract_features_mfcc(self, analyzer, sample_audio):
        y, sr = sample_audio
        features = analyzer.extract_features(y, sr)
        
        assert 'mfcc' in features
        assert 'mean' in features['mfcc']
        assert len(features['mfcc']['mean']) == 20  # n_mfcc=20
    
    def test_extract_features_spectrogram(self, analyzer, sample_audio):
        y, sr = sample_audio
        features = analyzer.extract_features(y, sr)
        
        assert 'spectrogram' in features
        assert 'mean_power' in features['spectrogram']
        assert features['spectrogram']['mean_power'] < 0  # dB scale
    
    def test_extract_features_spectral(self, analyzer, sample_audio):
        y, sr = sample_audio
        features = analyzer.extract_features(y, sr)
        
        assert 'spectral' in features
        assert 'centroid_mean' in features['spectral']
        # Para un tono puro de 440Hz, el centroid debería estar cerca
        assert 300 < features['spectral']['centroid_mean'] < 600
```

**Archivo:** `tests/unit/test_pattern_detector.py`

```python
import pytest
import numpy as np
from src.audio.pattern_detector import BioacousticPatternDetector

class TestBioacousticPatternDetector:
    @pytest.fixture
    def detector(self):
        return BioacousticPatternDetector()
    
    def test_detect_clicks_coda_pattern(self, detector):
        # Generar señal con patrón de clics 1+1+3
        sr = 22050
        duration = 2.0
        y = np.zeros(int(sr * duration))
        
        # Clics en tiempos específicos (patrón 1+1+3)
        click_times = [0.0, 0.4, 0.9, 1.1, 1.3]
        for t in click_times:
            idx = int(t * sr)
            y[idx:idx+100] = 0.8
        
        patterns = detector.detect_clicks(y, sr)
        
        assert len(patterns) > 0
        assert patterns[0]['type'] == 'coda_pattern'
        assert patterns[0]['num_clicks'] >= 5
    
    def test_detect_whistles(self, detector):
        # Generar silbido FM
        sr = 22050
        duration = 1.0
        t = np.linspace(0, duration, int(sr * duration))
        # FM de 4kHz a 7kHz
        f_start, f_end = 4000, 7000
        frequency = np.linspace(f_start, f_end, len(t))
        phase = 2 * np.pi * np.cumsum(frequency) / sr
        y = 0.3 * np.sin(phase)
        
        patterns = detector.detect_whistles(y, sr)
        
        assert len(patterns) > 0
        assert patterns[0]['type'] == 'whistle'
        assert patterns[0]['mean_frequency'] > 4000
```

**Archivo:** `tests/unit/test_rag_engine.py`

```python
import pytest
from unittest.mock import Mock, MagicMock
from src.rag.rag_engine import RAGEngine

class TestRAGEngine:
    @pytest.fixture
    def mock_chroma_client(self):
        client = Mock()
        collection = Mock()
        collection.query.return_value = {
            'ids': [['doc1', 'doc2']],
            'documents': [['Document 1', 'Document 2']],
            'metadatas': [[{'species': 'delfín'}, {'species': 'cachalote'}]],
            'distances': [[0.2, 0.3]]
        }
        client.get_or_create_collection.return_value = collection
        return client
    
    @pytest.fixture
    def mock_embedder(self):
        embedder = Mock()
        embedder.encode.return_value = np.random.rand(384)
        return embedder
    
    @pytest.fixture
    def rag_engine(self, mock_chroma_client, mock_embedder):
        return RAGEngine(mock_chroma_client, mock_embedder)
    
    def test_retrieve_returns_documents(self, rag_engine):
        results = rag_engine.retrieve("delfín silbido", collection_name="patterns", top_k=2)
        
        assert len(results) == 2
        assert results[0]['id'] == 'doc1'
        assert 'relevance_score' in results[0]
        assert results[0]['relevance_score'] > 0.5  # 1 - 0.2 = 0.8
    
    def test_add_document(self, rag_engine):
        rag_engine.add_document(
            collection_name='patterns',
            document='Test document',
            metadata={'species': 'test'},
            doc_id='test_1'
        )
        
        # Verificar que se llamó add en la colección
        collection = rag_engine.collections['patterns']
        collection.add.assert_called_once()
```

### 9.3 Integration Tests

**Archivo:** `tests/integration/test_api_endpoints.py`

```python
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
import base64

@pytest.fixture
def client():
    return TestClient(app)

class TestAPIEndpoints:
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()['status'] == 'healthy'
    
    def test_decode_text_only(self, client):
        response = client.post(
            "/api/v1/decode",
            json={
                "observation": "Un delfín emite un silbido firma individual"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert 'species' in data
        assert 'confidence' in data
        assert 'translation' in data
        assert data['species'] in ['delfín', 'delfín mular']
    
    def test_search_patterns(self, client):
        response = client.get(
            "/api/v1/search",
            params={
                "query": "cachalote coda",
                "collection": "patterns",
                "top_k": 3
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert 'results' in data
        assert len(data['results']) <= 3
    
    def test_rate_limiting(self, client):
        # Hacer más requests que el límite
        for _ in range(15):
            response = client.get("/api/v1/search?query=test")
        
        # El siguiente debería fallar por rate limit
        response = client.get("/api/v1/search?query=test")
        assert response.status_code == 429  # Too Many Requests
```

**Archivo:** `tests/integration/test_agent_workflow.py`

```python
import pytest
from src.agents.state_graph import build_workflow, SpeciesState

@pytest.mark.asyncio
async def test_full_workflow_text_only():
    app = build_workflow()
    
    initial_state = SpeciesState(
        observation="Un cachalote emite una coda rítmica con patrón 1+1+3",
        audio_path=None,
        csv_path=None,
        images=None,
        species_detected=None,
        family=None,
        confidence=0.0,
        audio_features=None,
        patterns_matched=[],
        translation=None,
        analysis_metrics=None,
        embeddings=None,
        agent_history=[],
        errors=[]
    )
    
    result = await app.ainvoke(initial_state)
    
    assert result['species_detected'] == 'cachalote'
    assert result['family'] == 'cetáceos'
    assert result['confidence'] > 0
    assert result['translation'] is not None
    assert 'decoder' in result['agent_history']
    assert 'translator' in result['agent_history']

@pytest.mark.asyncio
async def test_workflow_with_audio(sample_audio_file):
    app = build_workflow()
    
    initial_state = SpeciesState(
        observation="Delfín",
        audio_path=sample_audio_file,
        # ... otros campos
    )
    
    result = await app.ainvoke(initial_state)
    
    assert 'audio_processor' in result['agent_history']
    assert result['audio_features'] is not None
    assert 'mfcc' in result['audio_features']
```

### 9.4 E2E Tests

**Archivo:** `tests/e2e/test_complete_flow.py`

```python
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
import time

@pytest.mark.e2e
class TestCompleteFlow:
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    def test_full_bioacoustic_analysis_flow(self, client, sample_wav_file):
        """Test flujo completo desde upload hasta visualización"""
        
        # 1. Upload y análisis de audio
        with open(sample_wav_file, 'rb') as f:
            audio_data = f.read()
        
        audio_b64 = base64.b64encode(audio_data).decode()
        
        response = client.post(
            "/api/v1/decode",
            json={
                "observation": "Vocalización de delfín",
                "audio_base64": audio_b64,
                "audio_format": "wav"
            }
        )
        
        assert response.status_code == 200
        decode_result = response.json()
        
        # 2. Buscar vocalizaciones similares
        response = client.get(
            f"/api/v1/search",
            params={
                "query": decode_result['species'],
                "collection": "vocalizations",
                "top_k": 5
            }
        )
        
        assert response.status_code == 200
        search_results = response.json()
        assert len(search_results['results']) > 0
        
        # 3. Comparar con otra especie
        response = client.post(
            "/api/v1/compare",
            json={
                "vocalizations": [
                    {"species": decode_result['species'], "audio_base64": audio_b64},
                    {"species": "cachalote", "observation": "Coda rítmica 1+1+3"}
                ]
            }
        )
        
        assert response.status_code == 200
        comparison = response.json()
        assert 'similarity_matrix' in comparison
```

### 9.5 Test Configuration

**Archivo:** `pytest.ini`

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end tests
    slow: Slow running tests

addopts =
    -v
    --strict-markers
    --cov=src
    --cov-report=html
    --cov-report=term-missing
    --cov-fail-under=80

asyncio_mode = auto
```

**Comandos de testing:**

```bash
# Todos los tests
pytest

# Solo unit tests
pytest -m unit

# Solo integration tests (requiere ChromaDB running)
pytest -m integration

# Con coverage report
pytest --cov=src --cov-report=html

# Tests específicos
pytest tests/unit/test_audio_analyzer.py -v

# Parallel execution
pytest -n auto
```

---

## 10. Documentation

### 10.1 Updated README Structure

**Archivo:** `README.md` (versión 2.0)

```markdown
# ⚡ Frankenstein Lingua v2.0

**Production-Ready Bioacoustic Decoding and Inter-Species Communication System**

[badges de CI/CD, coverage, version, etc.]

## 🚀 What's New in v2.0

- 🤖 Multi-agent architecture with LangGraph StateGraph
- 🎵 Real audio processing (WAV/MP3/FLAC) with librosa
- 🔍 RAG system with ChromaDB for semantic search
- 🌐 FastAPI REST API with OpenAPI documentation
- 📊 Advanced embeddings and species comparison
- 🎨 Enhanced Streamlit UI with Plotly visualizations
- 🐳 Docker deployment with docker-compose
- ✅ >80% test coverage
- 🔄 CI/CD pipeline with GitHub Actions

## ⭐ Quick Start

### Docker (Recommended)

```bash
git clone https://github.com/AngelTroncoso/Frankenstein-Lingua.git
cd Frankenstein-Lingua
cp .env.example .env
# Edit .env with your API keys
docker-compose up -d
```

Access:
- Streamlit UI: http://localhost:8501
- FastAPI Docs: http://localhost:8000/docs
- ChromaDB: http://localhost:8001

### Local Development

[instrucciones detalladas]

## 📚 Documentation

- [Architecture Overview](docs/design/design_overview.md)
- [Technical Specifications](docs/design/technical_specs.md)
- [API Documentation](docs/design/api_specification.md)
- [Database Schema](docs/design/database_schema.md)
- [Implementation Plan](docs/design/implementation_plan.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

[resto del README actualizado]
```

### 10.2 API Documentation

**Archivo:** `docs/design/api_specification.md`

**Contenido:**
- OpenAPI 3.0 specification completa
- Ejemplos de requests/responses para cada endpoint
- Códigos de error y su significado
- Guía de autenticación JWT
- Rate limiting policies
- Best practices para consumir la API

### 10.3 Deployment Guide

**Archivo:** `docs/DEPLOYMENT.md`

**Secciones:**
- Prerequisites (Docker, docker-compose, etc.)
- Environment variable configuration
- Production deployment checklist
- Scaling considerations
- Monitoring setup
- Backup and recovery procedures
- Troubleshooting common issues

### 10.4 ADRs (Architecture Decision Records)

**Directorio:** `docs/adr/`

**ADRs a crear:**
- `001-langgraph-multi-agent.md`
- `002-chromadb-vector-database.md`
- `003-maintain-demo-mode.md`
- `004-fastapi-streamlit-architecture.md`
- `005-librosa-audio-processing.md`
- `006-sentence-transformers-embeddings.md`

**Template ADR:**

```markdown
# ADR-XXX: [Título de la Decisión]

**Estado:** Aceptada / Propuesta / Obsoleta  
**Fecha:** YYYY-MM-DD  
**Autores:** [nombres]

## Contexto

[Descripción del problema o situación que requiere una decisión]

## Decisión

[La decisión tomada]

## Justificación

[Razones por las que se tomó esta decisión]

## Alternativas Consideradas

1. **Alternativa 1**
   - Pros: ...
   - Cons: ...
   
2. **Alternativa 2**
   - Pros: ...
   - Cons: ...

## Consecuencias

### Positivas
- [Consecuencia positiva 1]
- [Consecuencia positiva 2]

### Negativas
- [Consecuencia negativa 1]
- [Consecuencia negativa 2]

## Referencias

- [Link a documentación relevante]
- [Paper científico]
```

---

## Conclusión

Este documento de especificaciones técnicas detalla la implementación concreta de cada uno de los 10 áreas de mejora para transformar Frankenstein-Lingua en un sistema competitivo de hackathon.

**Próximos pasos:**
1. Revisar `api_specification.md` para detalles de API REST
2. Revisar `database_schema.md` para esquema completo de ChromaDB
3. Revisar `implementation_plan.md` para plan de implementación por fases

**Principios de implementación:**
- Test-driven development (escribir tests primero)
- Documentación continua (actualizar docs con cada feature)
- Commits atómicos y descriptivos
- Code reviews obligatorios
- Demo mode siempre funcional

Este diseño técnico está listo para comenzar la implementación.
