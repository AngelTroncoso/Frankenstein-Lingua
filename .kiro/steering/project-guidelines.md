---
name: "Project Guidelines"
description: "Frankenstein-Lingua development standards and best practices"
inclusion: always
---

# Frankenstein-Lingua Development Guidelines

## Project Overview
Frankenstein-Lingua is a cutting-edge bioacoustic decoding platform focused on inter-species communication using AI. This project is built for the Kiro Hackathon with emphasis on modern architecture and professional UI/UX.

## Core Technologies
- **Backend**: Python 3.11+, FastAPI, LangGraph, LangChain
- **Frontend**: Streamlit with custom React components
- **AI Models**: GPT-4o, Claude 3.5 Sonnet, Gemini Pro Vision
- **Audio Processing**: librosa, numpy, scipy
- **Vector DB**: ChromaDB for RAG
- **Deployment**: Docker, docker-compose

## Code Standards

### Python Style
- Follow PEP 8 strictly
- Use type hints for all functions
- Docstrings in Google style format
- Maximum line length: 100 characters
- Use black for formatting, ruff for linting

### Architecture Principles
1. **Multi-Agent System**: Specialized agents for decode, translate, analyze, process
2. **RAG-First**: All bioacoustic pattern retrieval uses vector search
3. **API-First**: FastAPI endpoints for all core functionality
4. **Testing**: Minimum 80% coverage, pytest for all tests
5. **Error Handling**: Robust error handling with custom exceptions

### File Organization
```
frankenstein-lingua/
├── .kiro/                    # Kiro configuration (MUST be versioned)
│   ├── hooks/                # Agent hooks
│   ├── steering/             # Steering files
│   └── workflows/            # Workflow definitions
├── src/                      # Source code
│   ├── agents/               # LangGraph agents
│   ├── api/                  # FastAPI endpoints
│   ├── audio/                # Audio processing
│   ├── ui/                   # Streamlit UI
│   └── rag/                  # RAG and embeddings
├── tests/                    # Test suite
├── docker/                   # Docker configurations
└── docs/                     # Documentation
```

## UI/UX Standards

### Modern Design System
- **Framework**: Streamlit + Custom React Components
- **Style**: Neo-brutalism meets glassmorphism
- **Colors**: 
  - Primary: `#00f2fe` (cyan)
  - Secondary: `#4facfe` (blue)
  - Background: `#0a0e1a` (dark)
  - Accent: `#10b981` (emerald)
- **Typography**: 
  - Headings: Space Grotesk
  - Body: Inter
  - Code: JetBrains Mono

### Component Guidelines
- All interactive elements must have hover states
- Loading states use skeleton screens, not spinners
- Animations: 200-300ms duration, ease-out timing
- Spacing: 8px grid system (8, 16, 24, 32, 48, 64)

## Bioacoustic Processing Rules

### Supported Species
Focus on species with proto-language and syntax:
1. **Cetaceans**: Sperm whales, dolphins, humpback whales, orcas
2. **Primates**: Bonobos, chimpanzees, vervet monkeys
3. **Corvids/Parrots**: Ravens, grey parrots, Japanese tits
4. **Elephants**: African elephants (infrasonic communication)

### Audio Processing Pipeline
1. Load audio file (WAV/MP3/FLAC)
2. Normalize and denoise
3. Extract features (MFCC, spectral centroid, zero-crossing rate)
4. Generate spectrogram/mel-spectrogram
5. Pattern matching via RAG
6. Calculate Shannon entropy and complexity metrics

### Scientific Accuracy
- Always cite peer-reviewed sources
- Include confidence scores (0-100%)
- Add ethical disclaimers for interpretations
- Reference Project CETI, Nature papers, etc.

## API Endpoints Design

All endpoints follow RESTful conventions:
- `POST /api/v1/decode` - Decode bioacoustic signals
- `POST /api/v1/translate` - Inter-species translation
- `POST /api/v1/analyze` - Audio analysis
- `GET /api/v1/patterns` - Search bioacoustic patterns
- `GET /api/v1/species/{name}` - Species profile

Authentication: JWT tokens in Authorization header
Rate limiting: 100 requests/minute per user

## Testing Requirements

### Unit Tests
- Every function must have at least one test
- Use pytest fixtures for common setup
- Mock external API calls (OpenAI, etc.)

### Integration Tests
- Test API endpoints end-to-end
- Test agent workflows
- Test RAG retrieval accuracy

### E2E Tests
- Test complete user flows through UI
- Test audio upload → decode → translate pipeline

## Deployment Checklist

Before deployment:
- [ ] All tests passing
- [ ] Docker images build successfully
- [ ] Environment variables documented
- [ ] API documentation generated (OpenAPI)
- [ ] README updated with new features
- [ ] .kiro directory committed and pushed
- [ ] Demo video prepared (90 seconds)

## Hackathon-Specific Requirements

### Kiro Integration
1. **Hooks**: Create hooks for file saves, test runs, deployments
2. **Steering**: Project guidelines and agent instructions
3. **Workflows**: Define agent workflows for complex tasks
4. **Specs**: Document feature specifications

### Demonstration Focus
- Emphasize modern UI/UX (this is a differentiator)
- Show real audio processing capabilities
- Demonstrate multi-agent coordination
- Highlight inter-species translation innovation

## References
- Project CETI: https://www.projectceti.org/
- Sharma et al. (2024) Nature Communications
- Janik & Sayigh (2013) - Dolphin signature whistles
- Suzuki et al. (2016) Nature Comms - Bird syntax
