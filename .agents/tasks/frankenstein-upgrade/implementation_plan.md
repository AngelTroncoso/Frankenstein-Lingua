# Implementation Plan: Frankenstein-Lingua Hackathon Upgrade

**Generated:** 2024
**Task:** Transform Frankenstein-Lingua from Streamlit demo into production-ready hackathon system
**Approach:** Feature-based decomposition (FEAT-001 through FEAT-006)

---

## Overview

This implementation transforms the existing Frankenstein-Lingua bioacoustic platform into a production-ready system with:
- Multi-agent architecture using LangGraph StateGraph
- Real audio processing with librosa (MFCC, spectrograms)
- RAG system with ChromaDB vector database
- FastAPI REST API (13+ endpoints)
- Advanced embeddings and clustering
- Enhanced Streamlit UI with Plotly visualizations
- Full DevOps: Docker, CI/CD, comprehensive testing (>80% coverage)

**Key Principle:** Incremental delivery. Each FEAT leaves the codebase buildable and demo mode functional.

---

## Feature Breakdown

### FEAT-001: Foundation Infrastructure
**Focus:** Audio processing, testing setup, project structure
**Files:** 
- `src/audio/analyzer.py`, `src/audio/validator.py`
- `tests/unit/test_audio_analyzer.py`, `tests/unit/test_audio_validator.py`
- `pytest.ini`, `.pre-commit-config.yaml`
- `tests/fixtures/audio/` (sample audio files)

**Verification:** `pytest tests/unit/test_audio_*.py -v --cov=src/audio`

**Key Change:** Introduces real audio processing with librosa, replacing Web Audio API synthesis placeholders.

---

### FEAT-002: Multi-Agent Architecture + RAG
**Focus:** LangGraph StateGraph, LLM selector, ChromaDB, embeddings foundation
**Files:**
- `src/agents/state_graph.py`, `src/agents/{decoder,translator,audio_processor,analysis}_agent.py`
- `src/models/llm_selector.py`, `src/models/providers.py`
- `src/rag/rag_engine.py`, `src/database/setup_chromadb.py`
- `src/embeddings/generator.py` (text embeddings only)
- `tests/unit/test_llm_selector.py`, `tests/unit/test_agents.py`, `tests/integration/test_agent_workflow.py`

**Verification:** `pytest tests/unit/test_llm_selector.py tests/unit/test_agents.py tests/integration/test_agent_workflow.py -v`

**Key Change:** Replaces monolithic `FrankensteinAgent` with 4-agent StateGraph. Adds semantic search via ChromaDB.

---

### FEAT-003: FastAPI REST API
**Focus:** Complete REST API with auth, rate limiting, 13+ endpoints
**Files:**
- `src/api/main.py`, `src/api/routes/{health,decode,translate,search,analyze,species,compare,router}.py`
- `src/api/middleware/{auth,rate_limit}.py`
- `src/utils/logger.py`
- `tests/integration/test_api_endpoints.py`

**Verification:** `uvicorn src.api.main:app --reload` then `pytest tests/integration/test_api_endpoints.py -v`

**Key Change:** Exposes all functionality via REST API. Enables headless clients, mobile apps, integrations.

---

### FEAT-004: Embeddings & Analytics
**Focus:** Similarity search, clustering (HDBSCAN, DBSCAN), dimensionality reduction (UMAP, t-SNE)
**Files:**
- `src/embeddings/similarity.py`, `src/embeddings/clustering.py`, `src/embeddings/dimensionality_reduction.py`
- `src/api/routes/{embeddings,clustering}.py`
- `tests/unit/test_embedding_generator.py`, `tests/unit/test_similarity.py`, `tests/unit/test_clustering.py`

**Verification:** `pytest tests/unit/test_embedding_*.py tests/unit/test_similarity.py tests/unit/test_clustering.py -v`

**Key Change:** Enables species comparison, pattern clustering, and visualization data prep.

---

### FEAT-005: Enhanced Streamlit UI
**Focus:** Plotly visualizations, audio upload, API integration, dashboard
**Files:**
- `app.py` (major updates)
- New tabs: Audio Upload & Analysis, Species Comparison, Real-time Dashboard
- Updated tabs: Traducción Bioacústica (calls API), Router Inter-Especies (calls API)

**Verification:** `streamlit run app.py` (manual testing checklist)

**Key Change:** Transforms UI from demo-only to production-ready with interactive visualizations.

---

### FEAT-006: DevOps & Documentation
**Focus:** Docker, CI/CD, comprehensive docs, final polish
**Files:**
- `docker/Dockerfile.api`, `docker/Dockerfile.streamlit`, `docker/docker-compose.yml`
- `.github/workflows/ci.yml`
- `README.md` (major update), `docs/DEPLOYMENT.md`, `docs/adr/*.md`, `CONTRIBUTING.md`
- `tests/e2e/test_complete_flow.py`

**Verification:** `docker-compose up --build` then `pytest tests/e2e/ --cov=src --cov=agent`

**Key Change:** Makes system deployable, maintainable, and hackathon-ready.

---

## Dependency Graph

```
FEAT-001 (Foundation)
    ↓
FEAT-002 (Multi-Agent + RAG)
    ↓
FEAT-003 (FastAPI) ← depends on FEAT-002 agents
FEAT-004 (Embeddings) ← depends on FEAT-002 RAG
    ↓
FEAT-005 (UI) ← depends on FEAT-003 API, FEAT-004 embeddings
    ↓
FEAT-006 (DevOps) ← depends on all above
```

**Note:** FEAT-003 and FEAT-004 are largely independent and could be developed in parallel, but sequential execution ensures thorough testing.

---

## Testing Strategy

### Coverage Targets
- FEAT-001: >70% on `src/audio/`
- FEAT-002: >75% on `src/agents/`, `src/models/`, `src/rag/`
- FEAT-003: >80% on `src/api/`
- FEAT-004: >80% on `src/embeddings/`
- FEAT-005: Manual UI testing (checklist)
- FEAT-006: >80% overall on `src/` and `agent/`

### Test Types
- **Unit tests:** Focus on individual functions/classes, mock external dependencies
- **Integration tests:** Test API endpoints, agent workflows, RAG retrieval
- **E2E tests:** Full pipelines (upload audio → analyze → decode → compare)
- **Manual tests:** Streamlit UI features, visual inspection

---

## Build & Test Commands

### Current (from exploration)
```bash
# Install
pip install -r requirements.txt

# Run app
streamlit run app.py

# Test
pytest -v
```

### Post-Implementation
```bash
# Install (dev)
pip install -r requirements.txt

# Lint
black src/ agent/ tests/
isort src/ agent/ tests/
flake8 src/ agent/ tests/

# Test
pytest tests/ -v --cov=src --cov=agent --cov-report=html

# Run (development)
# Terminal 1: API
uvicorn src.api.main:app --reload

# Terminal 2: Streamlit
streamlit run app.py

# Run (production via Docker)
docker-compose -f docker/docker-compose.yml up --build
```

---

## Verification Per FEAT

Each FEAT includes detailed verification steps in its JSON file. Key verifications:

1. **FEAT-001:** `pytest tests/unit/test_audio_*.py -v` → 14 tests pass, >70% coverage
2. **FEAT-002:** `pytest tests/integration/test_agent_workflow.py -v` → 4 workflow tests pass
3. **FEAT-003:** `curl http://localhost:8000/docs` → Swagger UI shows 13+ endpoints
4. **FEAT-004:** `python scripts/analyze_embeddings.py` → clustering plot generated
5. **FEAT-005:** Manual testing: upload audio → see spectrogram, compare species → see heatmap
6. **FEAT-006:** `docker-compose up` → 3 services healthy, UI accessible at localhost:8501

---

## Risk Mitigation

### High Risks
1. **librosa/ffmpeg installation issues on Windows**
   - Mitigation: Document Windows-specific ffmpeg install (choco install ffmpeg)
   - Fallback: Provide pre-generated sample audio features for demo

2. **ChromaDB persistence issues**
   - Mitigation: Use PersistentClient with explicit path, test across restarts
   - Fallback: In-memory mode for demos

3. **LLM API rate limits during development**
   - Mitigation: Maintain robust demo mode throughout
   - Use mocks for tests

4. **Coverage target <80%**
   - Mitigation: Write tests incrementally, prioritize critical paths
   - Focus: agents, API endpoints, audio processing

---

## Success Criteria (from Design Review)

✅ All 10 task areas implemented:
1. Multi-Agent (LangGraph StateGraph with 4 agents)
2. Multimodal Models (GPT-4o, Claude 3.5, Gemini)
3. Real Audio Processing (librosa MFCC, spectrograms)
4. RAG System (ChromaDB with 4 collections, semantic search)
5. FastAPI REST API (13+ endpoints, auth, rate limiting)
6. Embeddings (similarity, clustering, UMAP)
7. Enhanced UI (Plotly, audio upload, dashboard)
8. DevOps (Docker, CI/CD, GitHub Actions)
9. Testing (>80% coverage, unit+integration+e2e)
10. Documentation (README, API docs, ADRs, DEPLOYMENT)

✅ Demo mode preserved throughout
✅ Incremental delivery (working software at each FEAT)
✅ All design review findings addressed

---

## Digest

This plan is executed via FEAT-based decomposition. Each FEAT is implemented by a dedicated coder agent that:
1. Reads `context.json` and its FEAT file FIRST (no re-exploration)
2. Implements all steps sequentially
3. Runs verification commands
4. Records findings and sets status to `completed`
5. Commits changes to the `hackathon-upgrade-2024` branch

After all FEATs complete, a convergence loop runs integration verification and a final reviewer checks the complete implementation against design requirements.

---

## Files Changed (Summary)

### New Files (~60 files)
- `src/audio/`: analyzer.py, validator.py
- `src/agents/`: state_graph.py, 4 agent files
- `src/models/`: llm_selector.py, providers.py
- `src/rag/`: rag_engine.py
- `src/database/`: setup_chromadb.py
- `src/embeddings/`: generator.py, similarity.py, clustering.py, dimensionality_reduction.py
- `src/api/`: main.py, 8 route files, 2 middleware files
- `src/utils/`: logger.py
- `tests/unit/`: 10+ test files
- `tests/integration/`: 3+ test files
- `tests/e2e/`: test_complete_flow.py
- `docker/`: 2 Dockerfiles, docker-compose.yml
- `.github/workflows/`: ci.yml
- `docs/`: DEPLOYMENT.md, 4 ADRs, API.md
- `scripts/`: demo_setup.sh, demo_setup.ps1

### Modified Files (~5 files)
- `requirements.txt`: +20 dependencies
- `app.py`: major refactor (API integration, new tabs)
- `agent/frankenstein_agent.py`: add `use_langgraph` flag
- `README.md`: major update (v2.0 features, architecture)
- `CHANGELOG.md`: v2.0.0 entry

### Configuration Files (~5 files)
- `pytest.ini`, `.pre-commit-config.yaml`, `.dockerignore`, `.gitattributes`, `CITATION.cff`

**Total:** ~70 new/modified files, ~8,000 lines of new code, ~2,500 lines of tests.

---

This plan is comprehensive, grounded in the current codebase (explored: app.py, agent/frankenstein_agent.py, agent/bioacoustics.py, data/patrones.json, tests/, requirements.txt, design docs), and ready for execution by specialized coder agents working from FEAT artifacts.
