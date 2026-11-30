# Specification: RAG System for Bioacoustic Patterns

**Status**: Planned  
**Priority**: High  
**Created**: 2026-11-30  
**Owner**: Backend Team

## Overview

Implement a Retrieval-Augmented Generation (RAG) system using ChromaDB to enable semantic search and retrieval of bioacoustic patterns, scientific literature, and species communication data.

## Goals

1. **Semantic Search**: Enable natural language queries for bioacoustic patterns
2. **Pattern Matching**: Find similar vocalizations across species
3. **Scientific Context**: Retrieve relevant research papers and citations
4. **Scalability**: Support thousands of audio samples and documents
5. **Low Latency**: Query response time < 200ms

## Requirements

### Functional Requirements

#### FR-1: Vector Database Setup
- **Description**: Initialize ChromaDB with appropriate collections
- **Collections**:
  - `bioacoustic_patterns`: Embeddings of vocalization descriptions
  - `audio_features`: Embeddings of audio feature vectors (MFCCs, spectral features)
  - `scientific_papers`: Embeddings of research abstracts and findings
  - `species_profiles`: Embeddings of species communication characteristics

#### FR-2: Embedding Generation
- **Description**: Generate embeddings for all data types
- **Models**:
  - Text embeddings: `text-embedding-3-small` (OpenAI) or `all-MiniLM-L6-v2` (open-source)
  - Audio embeddings: Custom CNN-based model or pre-trained audio embeddings
- **Metadata**: Store relevant metadata (species, frequency range, duration, confidence, source)

#### FR-3: Semantic Search API
- **Description**: Provide search functionality across collections
- **Endpoints**:
  - `POST /api/v1/search/patterns`: Search bioacoustic patterns
  - `POST /api/v1/search/similar`: Find similar audio samples
  - `POST /api/v1/search/papers`: Search scientific literature
  - `GET /api/v1/search/species/{name}`: Get species profile with references

#### FR-4: Hybrid Search
- **Description**: Combine vector search with traditional filters
- **Filters**:
  - Species family (Cetaceans, Primates, etc.)
  - Frequency range (Hz)
  - Duration range (seconds)
  - Confidence score threshold
  - Date range (for papers)

#### FR-5: Context Retrieval for LLM
- **Description**: Retrieve relevant context for LLM prompts
- **Use Cases**:
  - Decode query: Retrieve similar patterns and scientific explanations
  - Translation query: Retrieve cross-species communication studies
  - Analysis query: Retrieve feature extraction methodologies

### Non-Functional Requirements

#### NFR-1: Performance
- Embedding generation: < 100ms per document
- Search query: < 200ms
- Batch operations: Support 100+ documents
- Index building: < 5 minutes for 10k documents

#### NFR-2: Scalability
- Support 50,000+ bioacoustic patterns
- Support 10,000+ scientific papers
- Efficient disk usage with compression
- Horizontal scaling capability

#### NFR-3: Accuracy
- Top-5 retrieval accuracy > 90%
- Relevance score calibration
- Cross-validation with known patterns

#### NFR-4: Maintainability
- Clear collection schema documentation
- Versioned embeddings (track model changes)
- Automated reindexing pipeline
- Monitoring and logging

## Technical Architecture

### Data Flow

```
┌─────────────┐
│ Audio File  │
└──────┬──────┘
       │
       ├─> Feature Extraction (librosa)
       │   └─> MFCC, Spectral Features
       │       └─> Audio Embedding Model
       │           └─> Vector (1536-dim)
       │
       └─> Pattern Description (text)
           └─> LLM-generated description
               └─> Text Embedding Model
                   └─> Vector (384-dim)
                       
┌────────────────────┐
│ Scientific Paper   │
└─────────┬──────────┘
          │
          └─> Abstract + Key Findings
              └─> Text Embedding Model
                  └─> Vector (384-dim)
                  
                      ↓
                      
              ┌────────────────┐
              │   ChromaDB     │
              ├────────────────┤
              │  Collections:  │
              │  - patterns    │
              │  - audio       │
              │  - papers      │
              │  - species     │
              └────────────────┘
                      ↓
                      
              Query: "whale clicks"
                      ↓
              Vector Similarity Search
                      ↓
              Top-K Results + Metadata
                      ↓
              Augment LLM Prompt
```

### Database Schema

#### Collection: `bioacoustic_patterns`
```python
{
    "id": "pattern_001",
    "embedding": [0.123, -0.456, ...],  # 384-dim vector
    "metadata": {
        "species": "Physeter macrocephalus",
        "common_name": "Sperm Whale",
        "family": "Cetaceans",
        "pattern_type": "coda",
        "description": "1+1+3 rhythmic click pattern",
        "frequency_range": "2000-20000 Hz",
        "duration": "0.8 seconds",
        "confidence": 0.92,
        "source": "Project CETI",
        "reference": "Sharma et al. (2024)",
        "created_at": "2026-11-30T12:00:00Z"
    }
}
```

#### Collection: `audio_features`
```python
{
    "id": "audio_001",
    "embedding": [0.789, 0.234, ...],  # 1536-dim vector (audio features)
    "metadata": {
        "species": "Tursiops truncatus",
        "sample_rate": 44100,
        "duration": 2.5,
        "mfcc_mean": [12.3, -5.6, ...],
        "spectral_centroid": 3500.2,
        "zero_crossing_rate": 0.08,
        "file_path": "data/audio/dolphin_001.wav",
        "processed_at": "2026-11-30T12:00:00Z"
    }
}
```

#### Collection: `scientific_papers`
```python
{
    "id": "paper_001",
    "embedding": [0.345, -0.678, ...],  # 384-dim vector
    "metadata": {
        "title": "Contextual and combinatorial structure in sperm whale vocalisations",
        "authors": ["Sharma, P.", "Ede, S.", "et al."],
        "journal": "Nature Communications",
        "year": 2024,
        "doi": "10.1038/s41467-024-47221-8",
        "abstract": "Full abstract text...",
        "key_findings": "Sperm whales use combinatorial coding...",
        "species": ["Physeter macrocephalus"],
        "indexed_at": "2026-11-30T12:00:00Z"
    }
}
```

### Implementation Components

```
src/rag/
├── __init__.py
├── vectorstore.py           # ChromaDB client and operations
├── embeddings.py            # Embedding generation
├── indexer.py               # Batch indexing pipeline
├── retriever.py             # Search and retrieval logic
├── audio_embeddings.py      # Audio feature to embedding
└── hybrid_search.py         # Combined vector + filter search

src/rag/models/
├── text_embedder.py         # Text embedding model wrapper
└── audio_embedder.py        # Audio embedding model

src/api/routes/
└── search.py                # FastAPI search endpoints
```

## API Specifications

### Search Patterns
```http
POST /api/v1/search/patterns
Content-Type: application/json

{
  "query": "rhythmic clicking sounds with pauses",
  "species_filter": ["Physeter macrocephalus", "Orcinus orca"],
  "top_k": 5,
  "confidence_threshold": 0.7
}

Response:
{
  "results": [
    {
      "id": "pattern_001",
      "species": "Physeter macrocephalus",
      "pattern_type": "coda",
      "description": "1+1+3 rhythmic click pattern",
      "similarity": 0.94,
      "metadata": { ... }
    }
  ],
  "query_time_ms": 156
}
```

### Search Similar Audio
```http
POST /api/v1/search/similar
Content-Type: multipart/form-data

audio_file: [binary data]
top_k: 10
species_filter: ["Cetaceans"]

Response:
{
  "results": [
    {
      "id": "audio_042",
      "species": "Tursiops truncatus",
      "similarity": 0.88,
      "file_path": "data/audio/dolphin_042.wav",
      "metadata": { ... }
    }
  ],
  "audio_features": {
    "mfcc_mean": [...],
    "spectral_centroid": 3200.5
  },
  "query_time_ms": 189
}
```

## Data Ingestion Pipeline

### Initial Population
1. Load existing patterns from `data/patrones.json`
2. Generate descriptions using LLM
3. Create embeddings for all descriptions
4. Store in ChromaDB with metadata

### Ongoing Updates
1. User uploads new audio file
2. Extract features with librosa
3. Generate audio embeddings
4. Create description with LLM
5. Generate text embeddings
6. Store both in respective collections
7. Link audio and pattern records

### Scientific Literature
1. Curate list of key papers (Project CETI, Nature papers, etc.)
2. Extract abstracts and key findings
3. Generate embeddings
4. Store with full citation metadata
5. Automated updates via API (arXiv, PubMed)

## Retrieval Strategies

### Strategy 1: Dense Retrieval
- Pure vector similarity search
- Best for semantic queries
- Use for: "find communication about danger"

### Strategy 2: Hybrid Retrieval
- Vector search + metadata filters
- Best for specific constraints
- Use for: "whale songs between 500-2000 Hz"

### Strategy 3: Multi-Query Retrieval
- Generate multiple query variations
- Combine results with score fusion
- Best for complex queries
- Use for: "how do different species warn about predators"

### Strategy 4: Contextual Retrieval
- Retrieve based on conversation history
- Best for multi-turn interactions
- Use for: follow-up questions in chat

## Integration with Agents

### Decoder Agent
```python
# When decoding an audio sample
similar_patterns = rag.search_patterns(
    query=audio_description,
    species_filter=[detected_species],
    top_k=3
)

scientific_context = rag.search_papers(
    query=f"{detected_species} {pattern_type} communication",
    top_k=2
)

# Augment LLM prompt with retrieved context
prompt = f"""
Decode this bioacoustic signal:
{audio_description}

Similar known patterns:
{similar_patterns}

Scientific context:
{scientific_context}

Provide analysis with confidence score.
"""
```

### Translator Agent
```python
# When translating between species
source_patterns = rag.search_patterns(
    query=source_audio_description,
    species_filter=[source_species],
    top_k=2
)

cross_species_research = rag.search_papers(
    query=f"communication between {source_species} and {target_species}",
    top_k=1
)

target_patterns = rag.search_patterns(
    query=semantic_intent,  # e.g., "warning call"
    species_filter=[target_species],
    top_k=3
)

# Use retrieved context for informed translation
```

## Testing Strategy

### Unit Tests
- Embedding generation consistency
- Search result ranking
- Metadata filtering accuracy
- Error handling (invalid inputs)

### Integration Tests
- End-to-end indexing pipeline
- API endpoint responses
- Cross-collection queries
- Performance benchmarks

### Evaluation Tests
- Retrieval accuracy on known queries
- Precision@K and Recall@K
- Mean Reciprocal Rank (MRR)
- User feedback loop

## Success Metrics

- **Retrieval Accuracy**: Top-5 accuracy > 90%
- **Query Latency**: p95 < 200ms
- **Coverage**: 20+ patterns per species (40+ species = 800+ patterns)
- **Scientific Papers**: 100+ indexed papers
- **User Satisfaction**: 85%+ find results helpful

## Milestones

- [ ] ChromaDB setup and configuration
- [ ] Embedding model selection and testing
- [ ] Initial data ingestion (patrones.json)
- [ ] Search API implementation
- [ ] Integration with decoder agent
- [ ] Scientific literature indexing
- [ ] Hybrid search with filters
- [ ] Performance optimization
- [ ] Evaluation and tuning
- [ ] Documentation and examples

## Dependencies

- ChromaDB 0.4.22+
- OpenAI API (or alternative embedding service)
- sentence-transformers (for open-source embeddings)
- librosa (audio feature extraction)
- FastAPI (search endpoints)
- pytest (testing)

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Embedding quality poor | High | Medium | Test multiple models, fine-tune on domain data |
| Query latency too high | Medium | Low | Optimize index, use caching, consider approximate search |
| Data quality issues | High | Medium | Implement validation, human review for critical patterns |
| Cost of OpenAI embeddings | Medium | High | Use open-source models (sentence-transformers) |
| Scaling challenges | Medium | Low | Use persistent storage, monitor performance metrics |

## References

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [Audio Embeddings with Deep Learning](https://arxiv.org/abs/1912.10211)
- [Hybrid Search Strategies](https://weaviate.io/blog/hybrid-search-explained)
