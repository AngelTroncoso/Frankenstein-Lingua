# Frankenstein-Lingua: Implementation Plan

**Version:** 2.0.0 Hackathon Edition  
**Timeline:** 5 weeks  
**Team Size:** 1-3 developers  
**Start Date:** Flexible  

---

## Executive Summary

This implementation plan transforms Frankenstein-Lingua from a Streamlit demo into a production-ready system with multi-agent architecture, real audio processing, RAG capabilities, and full DevOps pipeline. The plan is divided into 5 weekly phases with clear deliverables, testing requirements, and success criteria.

**Key Principle:** Incremental delivery with working demo mode at every phase.

---

## Project Structure

### New Directory Layout

```
Frankenstein-Lingua/
├── .github/
│   └── workflows/
│       ├── ci-cd.yml
│       └── tests.yml
├── .streamlit/
│   └── config.toml
├── agent/                      # Legacy (keep for now)
│   ├── __init__.py
│   ├── frankenstein_agent.py
│   ├── bioacoustics.py
│   └── tools.py
├── src/                        # New modular structure
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── state_graph.py      # LangGraph orchestration
│   │   ├── decoder_agent.py
│   │   ├── translator_agent.py
│   │   ├── audio_processor_agent.py
│   │   └── analysis_agent.py
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── analyzer.py          # librosa features
│   │   ├── pattern_detector.py  # Bioacoustic patterns
│   │   └── validator.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── llm_selector.py      # Multi-model selector
│   │   └── providers.py         # OpenAI, Anthropic, Google
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── rag_engine.py
│   │   ├── ingest.py
│   │   └── setup_database.py
│   ├── embeddings/
│   │   ├── __init__.py
│   │   ├── generator.py
│   │   ├── similarity.py
│   │   └── clustering.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── routes/
│   │   │   ├── decode.py
│   │   │   ├── search.py
│   │   │   └── species.py
│   │   └── middleware/
│   │       ├── auth.py
│   │       └── rate_limit.py
│   └── utils/
│       ├── __init__.py
│       ├── logger.py
│       └── config.py
├── tests/
│   ├── unit/
│   │   ├── test_audio_analyzer.py
│   │   ├── test_pattern_detector.py
│   │   ├── test_rag_engine.py
│   │   └── test_agents.py
│   ├── integration/
│   │   ├── test_api_endpoints.py
│   │   └── test_agent_workflow.py
│   └── e2e/
│       └── test_complete_flow.py
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.streamlit
│   └── docker-compose.yml
├── docs/
│   ├── design/
│   │   ├── design_overview.md
│   │   ├── technical_specs.md
│   │   ├── api_specification.md
│   │   ├── database_schema.md
│   │   └── implementation_plan.md (this file)
│   └── adr/
│       ├── 001-langgraph-multi-agent.md
│       └── ...
├── data/
│   ├── patrones.json
│   └── scientific_papers/
├── chroma_data/                # ChromaDB persistent storage
├── app.py                      # Enhanced Streamlit UI
├── requirements.txt
├── .env.example
├── .gitignore
├── pytest.ini
└── README.md
```

---

## Phase 1: Foundations (Week 1)

**Goal:** Set up core infrastructure, restructure codebase, implement basic LangGraph, integrate librosa

### Tasks

#### 1.1 Project Restructuring (Day 1-2)

- [ ] Create new `src/` directory structure
- [ ] Move existing code to legacy `agent/` folder
- [ ] Set up `pytest` configuration
- [ ] Configure `black`, `isort`, `flake8`, `mypy`
- [ ] Update `.gitignore` for new structure
- [ ] Create `.env.example` with all required variables

**Deliverable:** Clean directory structure with linting setup

#### 1.2 Audio Processing Foundation (Day 2-3)

- [ ] Install librosa, soundfile, ffmpeg
- [ ] Implement `src/audio/analyzer.py`:
  - [ ] `extract_features()` with MFCC, spectrograms, spectral features
  - [ ] `load_audio()` with format validation
  - [ ] `generate_mel_spectrogram()`
- [ ] Implement `src/audio/validator.py`:
  - [ ] File format validation (WAV, MP3, FLAC, OGG)
  - [ ] Size limits (10MB)
  - [ ] Duration limits (0.1s - 60s)
- [ ] Write unit tests for audio analyzer (target: 90% coverage)

**Deliverable:** Working audio analysis pipeline with tests

#### 1.3 LangGraph StateGraph (Day 3-5)

- [ ] Install langgraph, langchain-core
- [ ] Design `SpeciesState` TypedDict
- [ ] Implement basic StateGraph with 2 agents:
  - [ ] `DecoderAgent`: Species identification
  - [ ] `TranslatorAgent`: Interpretation with existing LLM
- [ ] Conditional edges: `should_process_audio()`
- [ ] Simple checkpointing with MemorySaver
- [ ] Write integration test for workflow

**Deliverable:** Working LangGraph with 2 agents, demo mode compatible

#### 1.4 Testing Setup (Day 5)

- [ ] Configure pytest with coverage
- [ ] Add pytest-asyncio for async tests
- [ ] Create fixtures for sample audio files
- [ ] Set up CI pipeline stub (GitHub Actions)
- [ ] Add pre-commit hooks (black, isort)

**Deliverable:** Test infrastructure with >70% coverage target

### Success Criteria

✅ Audio files can be loaded and analyzed with librosa  
✅ MFCC and spectral features extracted correctly  
✅ LangGraph executes simple 2-agent workflow  
✅ Unit tests pass with >70% coverage  
✅ Demo mode still functional  

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| librosa performance issues | Profile early, optimize later if needed |
| LangGraph learning curve | Start with simple graph, iterate |
| Breaking existing demo | Keep `agent/` folder functional, gradual migration |

---

## Phase 2: Backend Expansion (Week 2)

**Goal:** Complete agent system, integrate ChromaDB, implement model selector

### Tasks

#### 2.1 Complete Agent System (Day 6-7)

- [ ] Implement `AudioProcessorAgent`:
  - [ ] Call audio analyzer
  - [ ] Update confidence based on features
  - [ ] Handle errors gracefully
- [ ] Implement `AnalysisAgent`:
  - [ ] Calculate Shannon entropy
  - [ ] Generate embeddings (placeholder)
  - [ ] Produce analysis metrics
- [ ] Update StateGraph with 4 agents
- [ ] Add conditional edge: `should_analyze()`
- [ ] Implement checkpointing with SqliteSaver

**Deliverable:** Full 4-agent LangGraph operational

#### 2.2 ChromaDB Integration (Day 7-9)

- [ ] Install chromadb, sentence-transformers
- [ ] Implement `src/rag/setup_database.py`:
  - [ ] Create 4 collections (vocalizations, patterns, papers, species_profiles)
  - [ ] Ingest patterns from `patrones.json`
  - [ ] Ingest initial species profiles
- [ ] Implement `src/rag/rag_engine.py`:
  - [ ] `retrieve()` method with metadata filtering
  - [ ] `add_document()` method
  - [ ] `search_by_species()`
- [ ] Write tests for RAG engine
- [ ] Run database setup script

**Deliverable:** ChromaDB operational with initial data

#### 2.3 Multi-Model Selector (Day 9-10)

- [ ] Implement `src/models/llm_selector.py`:
  - [ ] Model selection logic (task-based)
  - [ ] Circuit breaker pattern
  - [ ] Retry with exponential backoff (tenacity)
- [ ] Implement provider classes:
  - [ ] `OpenAIProvider`
  - [ ] `AnthropicProvider` (optional)
  - [ ] `GoogleProvider` (optional)
  - [ ] `DemoProvider` (enhanced)
- [ ] Integrate selector with TranslatorAgent
- [ ] Add provider tests with mocking

**Deliverable:** Robust LLM selector with fallback

#### 2.4 Embeddings System (Day 10)

- [ ] Implement `src/embeddings/generator.py`:
  - [ ] `generate_from_text()`
  - [ ] `generate_from_audio_features()`
  - [ ] `generate_hybrid()`
- [ ] Integrate embedding generation into AnalysisAgent
- [ ] Add embeddings to ChromaDB vocalizations collection
- [ ] Write tests

**Deliverable:** Working embedding generation pipeline

### Success Criteria

✅ 4-agent workflow executes correctly with audio  
✅ ChromaDB populated with 20 patterns + species  
✅ RAG retrieval works with semantic search  
✅ LLM selector chooses appropriate model  
✅ Fallback to demo mode when API keys missing  
✅ >75% test coverage  

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| ChromaDB setup complexity | Use docker-compose for consistent environment |
| Embedding dimension mismatch | Standardize on 384-dim (all-MiniLM-L6-v2) |
| API rate limits during testing | Use mock responses, demo mode |

---

## Phase 3: REST API & Frontend (Week 3)

**Goal:** Build FastAPI REST API, enhance Streamlit UI with Plotly

### Tasks

#### 3.1 FastAPI Foundation (Day 11-12)

- [ ] Install fastapi, uvicorn, pydantic
- [ ] Implement `src/api/main.py`:
  - [ ] App setup with middleware (CORS, GZip)
  - [ ] Health and readiness endpoints
  - [ ] OpenAPI documentation configuration
- [ ] Implement core endpoints:
  - [ ] `POST /api/v1/decode`
  - [ ] `POST /api/v1/translate`
  - [ ] `GET /api/v1/search`
- [ ] Pydantic models for request/response validation
- [ ] Error handling middleware

**Deliverable:** Basic FastAPI with 3 endpoints

#### 3.2 API Authentication & Rate Limiting (Day 12-13)

- [ ] Install slowapi, python-jose
- [ ] Implement JWT authentication (optional)
- [ ] Configure rate limiting per endpoint
- [ ] Add rate limit headers to responses
- [ ] Write API integration tests

**Deliverable:** Secured API with rate limiting

#### 3.3 Additional API Endpoints (Day 13)

- [ ] `POST /api/v1/analyze` (deep analysis with embeddings)
- [ ] `GET /api/v1/species/{name}` (species profile)
- [ ] `POST /api/v1/compare` (multi-species comparison)
- [ ] `POST /api/v1/router/interspecies` (Animal A → B)
- [ ] Update OpenAPI documentation with examples

**Deliverable:** Complete REST API (8+ endpoints)

#### 3.4 Enhanced Streamlit UI (Day 14-15)

- [ ] Install plotly, additional streamlit components
- [ ] Implement audio upload and preview:
  - [ ] `st.file_uploader` for audio
  - [ ] `st.audio` for preview
  - [ ] Call `/api/v1/decode` endpoint
- [ ] Implement Plotly visualizations:
  - [ ] Interactive 3D spectrogram
  - [ ] Species comparison scatter plot (UMAP)
  - [ ] Real-time metrics dashboard
- [ ] Add species comparison tool:
  - [ ] Multi-select species
  - [ ] Call `/api/v1/compare`
  - [ ] Visualize results
- [ ] Maintain Bio-Cybernetic Lab aesthetic

**Deliverable:** Enhanced UI with real-time visualizations

### Success Criteria

✅ FastAPI serves all endpoints correctly  
✅ OpenAPI documentation complete at `/docs`  
✅ Rate limiting enforces limits correctly  
✅ Streamlit calls API instead of direct agent  
✅ Audio upload and analysis works end-to-end  
✅ Plotly charts render correctly  
✅ >80% API test coverage  

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| API-UI communication issues | Test thoroughly, good error handling |
| Plotly performance with large datasets | Limit data points, use sampling |
| Breaking existing UI | Keep old UI as fallback temporarily |

---

## Phase 4: DevOps & Testing (Week 4)

**Goal:** Dockerize, CI/CD pipeline, comprehensive testing

### Tasks

#### 4.1 Docker Containerization (Day 16-17)

- [ ] Write `docker/Dockerfile.api`:
  - [ ] Multi-stage build
  - [ ] Python 3.11-slim base
  - [ ] Install librosa dependencies
  - [ ] Healthcheck
- [ ] Write `docker/Dockerfile.streamlit`:
  - [ ] Lightweight image
  - [ ] Environment variables
- [ ] Write `docker-compose.yml`:
  - [ ] chromadb service
  - [ ] api service (depends on chromadb)
  - [ ] streamlit service (depends on api)
  - [ ] Volumes for persistence
  - [ ] Networks
- [ ] Test docker-compose locally
- [ ] Write `.dockerignore`

**Deliverable:** Working docker-compose stack

#### 4.2 GitHub Actions CI/CD (Day 17-18)

- [ ] Create `.github/workflows/ci-cd.yml`:
  - [ ] Job 1: Linting (black, isort, flake8, mypy)
  - [ ] Job 2: Unit tests with coverage
  - [ ] Job 3: Integration tests (with ChromaDB service)
  - [ ] Job 4: Build Docker images
  - [ ] Job 5: Push to DockerHub (on main branch)
- [ ] Configure GitHub secrets:
  - [ ] DOCKERHUB_USERNAME
  - [ ] DOCKERHUB_TOKEN
- [ ] Add status badges to README
- [ ] Test CI pipeline with PR

**Deliverable:** Automated CI/CD pipeline

#### 4.3 Comprehensive Testing (Day 18-20)

- [ ] Write additional unit tests:
  - [ ] Pattern detector (clicks, whistles, infrasound)
  - [ ] Similarity searcher
  - [ ] Clustering
  - [ ] All agents
- [ ] Write integration tests:
  - [ ] Full agent workflow with audio
  - [ ] API endpoints with real ChromaDB
  - [ ] Multi-model selector with real APIs (optional)
- [ ] Write E2E test:
  - [ ] Upload audio → Decode → Search similar → Compare
- [ ] Achieve >80% code coverage
- [ ] Fix any failing tests

**Deliverable:** >80% test coverage, all tests passing

#### 4.4 Logging & Observability (Day 20)

- [ ] Implement `src/utils/logger.py`:
  - [ ] Structured JSON logging
  - [ ] Request ID tracking
  - [ ] Log levels (DEBUG, INFO, WARNING, ERROR)
- [ ] Add logging to all agents
- [ ] Add logging to API endpoints
- [ ] Configure log rotation
- [ ] Add prometheus metrics (optional):
  - [ ] Request count
  - [ ] Latency histograms
  - [ ] Error rates

**Deliverable:** Production-ready logging

### Success Criteria

✅ `docker-compose up` starts all services  
✅ CI/CD pipeline passes all checks  
✅ Docker images pushed to registry  
✅ >80% test coverage achieved  
✅ All tests passing  
✅ Structured logging operational  

### Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Docker image size too large | Multi-stage builds, alpine base images |
| CI pipeline too slow | Parallelize jobs, cache dependencies |
| Coverage target not met | Prioritize critical paths first |

---

## Phase 5: Polish & Documentation (Week 5)

**Goal:** Documentation, demo preparation, final polish

### Tasks

#### 5.1 Documentation (Day 21-22)

- [ ] Update `README.md`:
  - [ ] New features in v2.0
  - [ ] Quick start with Docker
  - [ ] Architecture diagram
  - [ ] Links to design docs
- [ ] Write `docs/DEPLOYMENT.md`:
  - [ ] Production deployment guide
  - [ ] Environment variable reference
  - [ ] Scaling considerations
  - [ ] Monitoring setup
- [ ] Write ADRs (Architecture Decision Records):
  - [ ] 001: LangGraph for multi-agent
  - [ ] 002: ChromaDB as vector database
  - [ ] 003: Maintain demo mode
  - [ ] 004: FastAPI + Streamlit architecture
- [ ] Generate API documentation:
  - [ ] Export OpenAPI spec
  - [ ] Add examples to Swagger UI

**Deliverable:** Comprehensive documentation

#### 5.2 Similarity & Clustering Features (Day 22-23)

- [ ] Implement `src/embeddings/clustering.py`:
  - [ ] DBSCAN clustering
  - [ ] HDBSCAN clustering
  - [ ] t-SNE dimensionality reduction
  - [ ] UMAP dimensionality reduction
- [ ] Implement `src/embeddings/similarity.py`:
  - [ ] `find_similar_vocalizations()`
  - [ ] `compare_species_patterns()`
- [ ] Add `/api/v1/cluster` endpoint
- [ ] Add clustering visualization to Streamlit
- [ ] Write tests

**Deliverable:** Working clustering and visualization

#### 5.3 Demo Mode Enhancements (Day 23-24)

- [ ] Enhance `DemoProvider` responses:
  - [ ] More realistic translations
  - [ ] Species-specific details
- [ ] Add demo data:
  - [ ] 5-10 sample audio files (synthetic or public domain)
  - [ ] Pre-computed embeddings for instant comparison
- [ ] Add demo toggle in UI:
  - [ ] "Try with real AI" CTA button
  - [ ] Clear demo mode indicator
- [ ] Test all features in demo mode

**Deliverable:** Polished demo mode

#### 5.4 Final Polish & Hackathon Prep (Day 24-25)

- [ ] Performance optimization:
  - [ ] Profile slow endpoints
  - [ ] Add caching where appropriate
  - [ ] Optimize audio processing
- [ ] UI polish:
  - [ ] Loading animations
  - [ ] Error messages
  - [ ] Empty states
  - [ ] Mobile responsiveness (basic)
- [ ] Prepare hackathon demo:
  - [ ] 90-second demo script
  - [ ] Sample queries/audio files
  - [ ] Key talking points
- [ ] Record demo video (optional)
- [ ] Final testing on clean environment

**Deliverable:** Production-ready system, demo-ready

### Success Criteria

✅ Documentation complete and clear  
✅ Clustering visualizations working  
✅ Demo mode impressive and functional  
✅ Performance acceptable (<2s p95 for simple decode)  
✅ UI polished and professional  
✅ Hackathon demo rehearsed  

---

## Testing Strategy

### Unit Tests (60% of coverage)

**Files to test:**
- `src/audio/analyzer.py`
- `src/audio/pattern_detector.py`
- `src/rag/rag_engine.py`
- `src/embeddings/generator.py`
- `src/agents/decoder_agent.py`
- `src/agents/translator_agent.py`
- `src/models/llm_selector.py`

**Tools:** pytest, pytest-cov, unittest.mock

### Integration Tests (20% of coverage)

**Scenarios:**
- Full agent workflow (text only)
- Full agent workflow (with audio)
- API endpoint integration
- ChromaDB integration
- LLM selector with multiple providers

**Tools:** pytest, pytest-asyncio, TestClient (FastAPI)

### E2E Tests (5% of coverage)

**Flows:**
1. Upload audio → Decode → View results
2. Text observation → Translate → Search similar patterns
3. Compare multiple species → Visualize

**Tools:** pytest, requests, selenium (optional)

### Manual Testing Checklist

- [ ] Audio upload works for WAV, MP3, FLAC
- [ ] All Plotly charts render correctly
- [ ] Rate limiting works
- [ ] Demo mode fallback works
- [ ] Error messages are user-friendly
- [ ] Mobile layout acceptable
- [ ] Docker stack starts cleanly

---

## Deployment Checklist

### Pre-Deployment

- [ ] All tests passing
- [ ] Coverage >80%
- [ ] CI/CD pipeline green
- [ ] Docker images built and pushed
- [ ] Environment variables documented
- [ ] Security audit completed
- [ ] Performance profiling done
- [ ] Demo mode tested

### Deployment

- [ ] Set up server/cloud instance
- [ ] Install Docker and docker-compose
- [ ] Clone repository
- [ ] Copy `.env.example` to `.env` and configure
- [ ] Run `docker-compose up -d`
- [ ] Verify health checks passing
- [ ] Test all endpoints
- [ ] Set up monitoring (optional)
- [ ] Configure backups for ChromaDB

### Post-Deployment

- [ ] Monitor logs for errors
- [ ] Check metrics/performance
- [ ] Test from external network
- [ ] Update DNS (if applicable)
- [ ] Announce launch

---

## Risk Management

### High-Priority Risks

| Risk | Probability | Impact | Mitigation | Contingency |
|------|-------------|--------|------------|-------------|
| librosa performance issues | Medium | High | Profile early, optimize hotspots | Use simpler features |
| LLM API rate limits | High | Medium | Demo mode fallback, caching | Throttle requests |
| ChromaDB instability | Low | High | Use stable version, docker | Fallback to JSON patterns |
| Test coverage <80% | Medium | Medium | Write tests from day 1 | Prioritize critical paths |
| Time overrun | Medium | High | Buffer in final week | Cut optional features |

### Monitoring & Alerts

**Key Metrics:**
- API latency (p50, p95, p99)
- Error rate
- ChromaDB query time
- Memory usage
- Disk usage (ChromaDB grows)

**Alerts:**
- Error rate >5%
- Latency p95 >5s
- Disk >80% full
- ChromaDB connection failures

---

## Success Metrics

### Technical Metrics

- ✅ >80% test coverage
- ✅ All CI/CD checks passing
- ✅ API latency <2s p95 for simple operations
- ✅ Zero critical bugs
- ✅ Docker deployment successful

### Functional Metrics

- ✅ 4 agents operational in LangGraph
- ✅ Real audio processing (WAV, MP3, FLAC)
- ✅ RAG with ChromaDB functional
- ✅ 8+ REST API endpoints
- ✅ 3+ LLM providers integrated
- ✅ Plotly visualizations working
- ✅ Demo mode preserved

### Hackathon Metrics

- ✅ Demo under 3 minutes
- ✅ Clear value proposition
- ✅ Impressive visualizations
- ✅ Working on judge's machine (via demo mode)
- ✅ Professional presentation

---

## Resource Requirements

### Hardware

**Development:**
- CPU: 4+ cores
- RAM: 16GB minimum
- Disk: 20GB free

**Production (small scale):**
- CPU: 2-4 cores
- RAM: 8GB minimum
- Disk: 50GB (ChromaDB can grow)

### Software

**Required:**
- Python 3.11+
- Docker & docker-compose
- Git
- ffmpeg (for audio)

**Optional:**
- CUDA (for faster embeddings)
- Kubernetes (for scaling)

### APIs

**Required for full functionality:**
- OpenAI API key (or)
- Anthropic API key (or)
- Google AI API key

**Note:** Demo mode works without any API keys

---

## Post-Hackathon Roadmap

### Short-term (1-2 months)

- [ ] Add more species (100+ target)
- [ ] Ingest scientific papers (100+ papers)
- [ ] User authentication and profiles
- [ ] Save and share analyses
- [ ] Mobile app (React Native)

### Medium-term (3-6 months)

- [ ] Real-time audio streaming analysis
- [ ] Collaboration features (teams)
- [ ] API marketplace/pricing tiers
- [ ] Advanced ML models (fine-tuned)
- [ ] Multi-language support

### Long-term (6-12 months)

- [ ] Citizen science platform
- [ ] IoT device integration (field recorders)
- [ ] Academic partnerships
- [ ] Publishing plugin (export to papers)
- [ ] Educational modules

---

## Team Roles (if >1 developer)

### Lead Developer
- Architecture decisions
- LangGraph implementation
- Code reviews
- DevOps setup

### Backend Developer
- FastAPI implementation
- ChromaDB integration
- Testing
- Audio processing

### Frontend Developer
- Streamlit enhancements
- Plotly visualizations
- UX/UI polish
- Demo preparation

**Solo Developer:** Follow plan sequentially, adjust timeline as needed.

---

## Daily Standup Template

**What did I accomplish yesterday?**
- 

**What will I work on today?**
- 

**Any blockers or concerns?**
- 

**Coverage/tests status:**
- Current: X%
- Tests passing: Y/Z

---

## Conclusion

This implementation plan provides a clear roadmap to transform Frankenstein-Lingua into a hackathon-winning system. The phased approach ensures working software at each stage, with demo mode as a safety net. The 5-week timeline is aggressive but achievable with focused execution.

**Key to success:**
1. Start with Phase 1 foundations - don't skip
2. Write tests as you go, not at the end
3. Keep demo mode working throughout
4. Prioritize hackathon demo experience
5. Document continuously

**When to deviate:**
- If a phase is ahead of schedule, start next phase early
- If behind, cut optional features (e.g., Anthropic/Google providers)
- If blocking issue, timebox investigation (2 hours) then find workaround

**Final check before hackathon:**
- [ ] Demo works without API keys
- [ ] 90-second pitch rehearsed
- [ ] All design docs complete
- [ ] GitHub repo clean and professional
- [ ] README has impressive visuals
- [ ] Confident in technical Q&A

Good luck! 🚀⚡
