# Frankenstein-Lingua: Database Schema & Data Architecture

**Version:** 2.0.0  
**Database:** ChromaDB (Vector Database)  
**Embedding Model:** sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)

---

## Overview

Frankenstein-Lingua uses ChromaDB as a vector database for semantic search and retrieval augmented generation (RAG). ChromaDB stores embeddings of bioacoustic patterns, scientific papers, vocalization recordings, and species profiles.

**Architecture Pattern:** Embedding-based semantic search with metadata filtering

**Key Features:**
- Cosine similarity search
- Metadata filtering
- Persistent storage
- HNSW index for fast retrieval
- Multi-collection organization

---

## ChromaDB Collections

### Collection 1: `vocalizations`

**Purpose:** Store embeddings of recorded animal vocalizations for similarity search

**Schema:**

```python
{
    "id": str,                    # Unique identifier: "vocalization_{uuid}"
    "embedding": List[float],     # 384-dim vector from audio features
    "metadata": {
        "species": str,           # e.g., "delfín mular"
        "scientific_name": str,   # e.g., "Tursiops truncatus"
        "family": str,            # e.g., "cetáceos"
        "type": str,              # e.g., "silbido firma", "coda", "pant-hoot"
        "frequency_range": str,   # e.g., "4-22 kHz"
        "duration_seconds": float,
        "source_file": str,       # Original filename
        "recording_date": str,    # ISO 8601 format
        "location": str,          # Geographic location (optional)
        "quality_score": float,   # 0-1, recording quality
        "tags": List[str]         # Additional tags
    },
    "document": str              # Textual description of the vocalization
}
```

**Example:**

```json
{
    "id": "vocalization_delfin_001",
    "embedding": [0.123, -0.456, 0.789, ...],  // 384 values
    "metadata": {
        "species": "delfín mular",
        "scientific_name": "Tursiops truncatus",
        "family": "cetáceos",
        "type": "silbido firma",
        "frequency_range": "4-22 kHz",
        "duration_seconds": 1.2,
        "source_file": "dolphin_recording_2023_05_15.wav",
        "recording_date": "2023-05-15T10:30:00Z",
        "location": "Costa Oeste, California",
        "quality_score": 0.92,
        "tags": ["individual_signature", "social_context", "pod_communication"]
    },
    "document": "Silbido firma individual de delfín mular con modulación ascendente FM. Frecuencia pico 14.5 kHz. Duración 1.2 segundos. Contexto: Comunicación intra-pod durante forrajeo cooperativo."
}
```

**Indexes:**
- Primary: HNSW on embedding vector (cosine similarity)
- Metadata: `species`, `family`, `type`

**Queries Supported:**
- Find similar vocalizations: `query_embedding` → top-k similar
- Filter by species: `where={"species": "delfín"}`
- Filter by type: `where={"type": "silbido firma"}`
- Combined: `where={"species": "delfín", "family": "cetáceos"}`

---

### Collection 2: `patterns`

**Purpose:** Store curated bioacoustic patterns from scientific literature

**Schema:**

```python
{
    "id": str,                    # "pattern_{id}" from patrones.json
    "embedding": List[float],     # 384-dim from semantic meaning
    "metadata": {
        "pattern_id": int,        # Original ID from JSON
        "type": str,              # "animal", "planta", "hongo"
        "family": str,            # e.g., "cetáceos", "primates"
        "species": str,           # e.g., "cachalote", "bonobo"
        "signal": str,            # Description of signal
        "meaning": str,           # Interpretation/meaning
        "confidence_base": int,   # Base confidence 0-100
        "source_paper": str,      # Citation
        "keywords": List[str]     # Extracted keywords
    },
    "document": str              # Combined description for search
}
```

**Example:**

```json
{
    "id": "pattern_003",
    "embedding": [0.234, 0.567, -0.123, ...],
    "metadata": {
        "pattern_id": 3,
        "type": "animal",
        "family": "cetáceos",
        "species": "cachalote",
        "signal": "coda rítmica de clics con combinatoria temporal y ritmo 1+1+3",
        "meaning": "codificación sintáctica compleja con propiedades de alfabeto acústico y ornamentación de tempo",
        "confidence_base": 90,
        "source_paper": "Project CETI: Sharma et al., Nature Communications 2024",
        "keywords": ["coda", "clics", "sintaxis", "combinatoria", "alfabeto acústico"]
    },
    "document": "Cachalote - coda rítmica de clics con combinatoria temporal y ritmo 1+1+3: codificación sintáctica compleja con propiedades de alfabeto acústico y ornamentación de tempo. Fuente: Project CETI: Sharma et al., Nature Communications 2024"
}
```

**Indexes:**
- Primary: HNSW on embedding
- Metadata: `species`, `family`, `type`

**Initial Data:** 20 patterns from `data/patrones.json`

---

### Collection 3: `papers`

**Purpose:** Store scientific papers' abstracts and findings for RAG context

**Schema:**

```python
{
    "id": str,                    # "paper_{doi}" or "paper_{uuid}"
    "embedding": List[float],     # From title + abstract
    "metadata": {
        "title": str,
        "authors": str,           # Comma-separated
        "journal": str,
        "year": int,
        "doi": str,               # Optional
        "url": str,               # Optional
        "species": List[str],     # Mentioned species
        "topics": List[str],      # Research topics
        "keywords": List[str]
    },
    "document": str              # Title + Abstract + Key Findings
}
```

**Example:**

```json
{
    "id": "paper_nature_2024_ceti",
    "embedding": [0.456, -0.234, 0.890, ...],
    "metadata": {
        "title": "Contextual and combinatorial structure in sperm whale vocalisations",
        "authors": "Sharma, Pradyot; Lamoni, Luca; Torrents-Barrena, Jordi; et al.",
        "journal": "Nature Communications",
        "year": 2024,
        "doi": "10.1038/s41467-024-47221-8",
        "url": "https://www.nature.com/articles/s41467-024-47221-8",
        "species": ["cachalote", "Physeter macrocephalus"],
        "topics": ["bioacoustics", "animal communication", "syntax", "combinatoriality", "cetacean intelligence"],
        "keywords": ["codas", "click patterns", "phonemic alphabet", "context", "combinatorial structure"]
    },
    "document": "Contextual and combinatorial structure in sperm whale vocalisations. Sharma et al., Nature Communications 2024.\n\nAbstract: Sperm whales exchange patterns of clicks called codas in a manner that exhibits the characteristics of a communication system. Using data from the Dominica Sperm Whale Project spanning over 8,000 recordings made between 2005 and 2018, we show how their communication system exhibits both contextual and combinatorial structure. We find that codas consist of a building block of patterns of clicks, which we term a 'click rhythm'. These click rhythms are added to base coda types in a combinatorial manner, and their usage depends strongly on the conversational context..."
}
```

**Initial Data:** Key papers on:
- Project CETI (cachalotes)
- Janik & Sayigh (delfines)
- Suzuki et al. (aves sintaxis)
- Pardo et al. (elefantes)
- Savage-Rumbaugh (primates)

---

### Collection 4: `species_profiles`

**Purpose:** Comprehensive species information for reference

**Schema:**

```python
{
    "id": str,                    # "species_{name}"
    "embedding": List[float],     # From full description
    "metadata": {
        "species": str,           # Common name
        "scientific_name": str,
        "family": str,
        "order": str,             # Taxonomic order
        "conservation_status": str,  # IUCN status
        "communication_types": List[str],
        "frequency_range_hz": List[int],  # [min, max]
        "frequency_peak_khz": float,
        "acoustic_channel": str,
        "cognitive_abilities": List[str],
        "social_structure": str,
        "habitat": str,
        "lifespan_years": int     # Approximate
    },
    "document": str              # Full species description
}
```

**Example:**

```json
{
    "id": "species_delfin_mular",
    "embedding": [0.678, 0.234, -0.456, ...],
    "metadata": {
        "species": "delfín mular",
        "scientific_name": "Tursiops truncatus",
        "family": "cetáceos",
        "order": "Cetartiodactyla",
        "conservation_status": "Least Concern",
        "communication_types": ["silbido firma", "clics ecolocalización", "burst pulses"],
        "frequency_range_hz": [4000, 22000],
        "frequency_peak_khz": 14.5,
        "acoustic_channel": "Bioacústica marina subacuática (ultrasonido / FM)",
        "cognitive_abilities": ["self-recognition", "tool use", "symbolic learning", "vocal learning"],
        "social_structure": "Fission-fusion societies with stable alliances",
        "habitat": "Coastal and offshore waters worldwide",
        "lifespan_years": 40
    },
    "document": "Delfín mular (Tursiops truncatus) - Cetáceo de la familia Delphinidae. Utiliza silbidos firma individuales como identificadores acústicos personales, análogos a nombres propios. Sistema de comunicación complejo con más de 30 tipos de vocalizaciones diferentes. Capacidades cognitivas avanzadas incluyendo auto-reconocimiento en espejo, uso de herramientas, aprendizaje simbólico y aprendizaje vocal. Estructura social de fisión-fusión con alianzas estables entre machos. Rango de frecuencia: 4-22 kHz, pico en 14.5 kHz. Población: Least Concern según IUCN."
}
```

**Initial Species:**
- Cetáceos: delfín mular, cachalote, ballena jorobada, orca
- Primates: bonobo, chimpancé, mono vervet
- Aves: cuervo, loro gris africano, carbonero japonés
- Elefantes: elefante africano

---

## Embedding Generation Strategy

### 1. Text Embeddings (SentenceTransformers)

For patterns, papers, and species profiles:

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# Generate embedding
text = "Cachalote coda rítmica 1+1+3 con sintaxis combinatoria"
embedding = model.encode(text)  # Returns 384-dim numpy array
```

### 2. Audio Feature Embeddings

For vocalizations, combine audio features:

```python
def generate_audio_embedding(audio_features: Dict) -> np.ndarray:
    """
    Combine audio features into 384-dim embedding
    """
    feature_vector = []
    
    # MFCC means (20 values)
    feature_vector.extend(audio_features['mfcc']['mean'])
    
    # Spectral features (8 values)
    feature_vector.append(audio_features['spectral']['centroid_mean'])
    feature_vector.append(audio_features['spectral']['rolloff_mean'])
    feature_vector.extend(audio_features['spectral']['contrast_mean'][:6])
    
    # Chroma means (12 values)
    feature_vector.extend(audio_features['chroma']['mean'])
    
    # Other features (2 values)
    feature_vector.append(audio_features['zero_crossing_rate']['mean'])
    feature_vector.append(audio_features['rhythm']['tempo'] / 200.0)
    
    # Total: 42 values
    # Pad to 384 dimensions
    feature_vector = np.array(feature_vector, dtype=np.float32)
    feature_vector = feature_vector / (np.linalg.norm(feature_vector) + 1e-8)
    
    embedding = np.zeros(384, dtype=np.float32)
    embedding[:len(feature_vector)] = feature_vector
    
    return embedding
```

### 3. Hybrid Embeddings

For vocalization documents (text + audio):

```python
def generate_hybrid_embedding(
    text: str,
    audio_features: Dict,
    alpha: float = 0.5
) -> np.ndarray:
    """
    Combine text and audio embeddings
    alpha: weight for text (1-alpha for audio)
    """
    text_emb = sentence_model.encode(text)
    audio_emb = generate_audio_embedding(audio_features)
    
    hybrid = alpha * text_emb + (1 - alpha) * audio_emb
    hybrid = hybrid / (np.linalg.norm(hybrid) + 1e-8)
    
    return hybrid
```

---

## Data Ingestion Pipeline

### Initial Setup Script

**File:** `src/rag/setup_database.py`

```python
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import json
from pathlib import Path

def setup_chromadb():
    """Initialize ChromaDB with all collections"""
    
    # Initialize client
    client = chromadb.PersistentClient(
        path="./chroma_data",
        settings=Settings(
            anonymized_telemetry=False
        )
    )
    
    # Create collections
    vocalizations = client.get_or_create_collection(
        name="vocalizations",
        metadata={"hnsw:space": "cosine"}
    )
    
    patterns = client.get_or_create_collection(
        name="patterns",
        metadata={"hnsw:space": "cosine"}
    )
    
    papers = client.get_or_create_collection(
        name="papers",
        metadata={"hnsw:space": "cosine"}
    )
    
    species_profiles = client.get_or_create_collection(
        name="species_profiles",
        metadata={"hnsw:space": "cosine"}
    )
    
    return client, {
        'vocalizations': vocalizations,
        'patterns': patterns,
        'papers': papers,
        'species_profiles': species_profiles
    }

def ingest_patterns(collection, embedder, patterns_json_path: str):
    """Ingest patterns from existing JSON"""
    
    with open(patterns_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    ids, embeddings, documents, metadatas = [], [], [], []
    
    for pattern in data['patrones']:
        # Create document text
        doc_text = (
            f"{pattern['especie']} - {pattern['señal']}: "
            f"{pattern['significado']}. "
            f"Fuente: {pattern['fuente']}"
        )
        
        # Generate embedding
        emb = embedder.encode(doc_text)
        
        # Prepare metadata
        metadata = {
            'pattern_id': pattern['id'],
            'type': pattern['tipo'],
            'family': pattern['familia'],
            'species': pattern['especie'],
            'signal': pattern['señal'],
            'meaning': pattern['significado'],
            'confidence_base': pattern['confianza_base'],
            'source_paper': pattern['fuente']
        }
        
        ids.append(f"pattern_{pattern['id']:03d}")
        embeddings.append(emb.tolist())
        documents.append(doc_text)
        metadatas.append(metadata)
    
    # Batch insert
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    
    print(f"✅ Ingested {len(ids)} patterns")

def ingest_initial_species(collection, embedder):
    """Ingest initial species profiles"""
    
    species_data = [
        {
            'species': 'delfín mular',
            'scientific_name': 'Tursiops truncatus',
            'family': 'cetáceos',
            'description': 'Cetáceo con capacidades cognitivas avanzadas...'
            # ... full data
        },
        # ... more species
    ]
    
    ids, embeddings, documents, metadatas = [], [], [], []
    
    for sp in species_data:
        doc_text = f"{sp['species']} ({sp['scientific_name']}) - {sp['description']}"
        emb = embedder.encode(doc_text)
        
        ids.append(f"species_{sp['species'].replace(' ', '_')}")
        embeddings.append(emb.tolist())
        documents.append(doc_text)
        metadatas.append(sp)
    
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    
    print(f"✅ Ingested {len(ids)} species profiles")

if __name__ == "__main__":
    embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    client, collections = setup_chromadb()
    
    # Ingest patterns
    patterns_path = Path(__file__).parent.parent.parent / "data" / "patrones.json"
    ingest_patterns(collections['patterns'], embedder, str(patterns_path))
    
    # Ingest species
    ingest_initial_species(collections['species_profiles'], embedder)
    
    print("✅ Database setup complete!")
```

---

## Query Patterns

### 1. Similarity Search

```python
# Find similar vocalizations
results = vocalizations_collection.query(
    query_embeddings=[query_embedding],
    n_results=10,
    where={"species": "delfín"}
)
```

### 2. Metadata Filtering

```python
# Find all cachalote patterns
results = patterns_collection.query(
    query_embeddings=[query_embedding],
    n_results=5,
    where={"species": "cachalote", "family": "cetáceos"}
)
```

### 3. Hybrid Search

```python
# Text search + metadata filter
results = papers_collection.query(
    query_embeddings=[embedder.encode("syntactic communication")],
    n_results=3,
    where={"year": {"$gte": 2020}}  # Papers from 2020 onwards
)
```

### 4. Cross-Collection Search

```python
def search_all_collections(query: str, top_k: int = 5):
    """Search across all collections"""
    
    query_emb = embedder.encode(query).tolist()
    all_results = []
    
    for collection_name, collection in collections.items():
        results = collection.query(
            query_embeddings=[query_emb],
            n_results=top_k
        )
        
        for i in range(len(results['ids'][0])):
            all_results.append({
                'collection': collection_name,
                'id': results['ids'][0][i],
                'document': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i],
                'score': 1 - results['distances'][0][i]
            })
    
    # Sort by score
    all_results.sort(key=lambda x: x['score'], reverse=True)
    
    return all_results[:top_k]
```

---

## Maintenance & Updates

### Adding New Vocalizations

```python
def add_vocalization(
    audio_path: str,
    species: str,
    description: str,
    metadata: Dict
):
    """Add new vocalization to database"""
    
    # 1. Process audio
    y, sr = librosa.load(audio_path)
    features = audio_analyzer.extract_features(y, sr)
    
    # 2. Generate embedding
    text_emb = embedder.encode(description)
    audio_emb = generate_audio_embedding(features)
    hybrid_emb = 0.5 * text_emb + 0.5 * audio_emb
    
    # 3. Add to collection
    vocalizations_collection.add(
        ids=[f"vocalization_{uuid.uuid4().hex[:12]}"],
        embeddings=[hybrid_emb.tolist()],
        documents=[description],
        metadatas=[{
            'species': species,
            'source_file': os.path.basename(audio_path),
            **metadata
        }]
    )
```

### Updating Patterns

```python
def update_pattern(pattern_id: str, updates: Dict):
    """Update existing pattern"""
    
    # ChromaDB doesn't support updates, need to delete + re-add
    patterns_collection.delete(ids=[pattern_id])
    
    # Re-add with updates
    # ...
```

### Backup & Restore

```python
# Backup
def backup_chromadb(backup_dir: str):
    """Backup ChromaDB data"""
    import shutil
    shutil.copytree("./chroma_data", backup_dir)

# Restore
def restore_chromadb(backup_dir: str):
    """Restore from backup"""
    import shutil
    shutil.rmtree("./chroma_data")
    shutil.copytree(backup_dir, "./chroma_data")
```

---

## Performance Considerations

### Index Configuration

- **HNSW parameters:**
  - `M`: 16 (number of connections per layer)
  - `ef_construction`: 200 (search depth during construction)
  - `ef_search`: 100 (search depth during query)

### Batch Operations

```python
# Efficient batch insert
collection.add(
    ids=list_of_ids,        # List of 1000 IDs
    embeddings=batch_embs,  # List of 1000 embeddings
    documents=batch_docs,
    metadatas=batch_metas
)
```

### Caching Strategy

- Cache frequently accessed species profiles in memory
- Cache recent query results (5 minutes TTL)
- Warm up cache on application startup

---

## Migration Path from JSON

**Current State:** `data/patrones.json` with 20 patterns

**Migration Steps:**

1. Run `setup_database.py` to create collections
2. Ingest patterns from JSON
3. Add species profiles manually
4. Test queries
5. Update application code to use ChromaDB instead of JSON loading

**Backward Compatibility:** Keep `patrones.json` for demo mode fallback

---

## Monitoring & Analytics

### Collection Statistics

```python
def get_collection_stats(collection):
    """Get collection statistics"""
    return {
        'total_documents': collection.count(),
        'name': collection.name,
        'metadata': collection.metadata
    }
```

### Query Performance Metrics

Track:
- Query latency (p50, p95, p99)
- Cache hit rate
- Most frequent queries
- Failed queries

---

## Security Considerations

1. **Access Control:** ChromaDB doesn't have built-in auth. Use API layer for auth.
2. **Data Validation:** Validate all metadata before insertion
3. **Sanitization:** Sanitize text inputs to prevent injection
4. **Rate Limiting:** Limit insertions to prevent abuse

---

## Future Enhancements

1. **Multi-modal embeddings:** Combine audio, text, and spectrogram images
2. **Temporal indexing:** Track evolution of species communication over time
3. **Geographic indexing:** Spatial queries for location-based patterns
4. **User-generated content:** Allow researchers to contribute vocalizations
5. **Federated search:** Connect multiple ChromaDB instances

---

**Next Steps:**
1. Implement `setup_database.py`
2. Test ingestion pipeline
3. Validate query performance
4. Integrate with RAG engine
5. Add monitoring dashboards
