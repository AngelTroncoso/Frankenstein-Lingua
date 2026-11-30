# Frankenstein-Lingua: Diseño General de Arquitectura

**Versión:** 2.0.0 Hackathon Edition  
**Fecha:** Noviembre 2024  
**Estado:** Propuesta de Diseño  

---

## Resumen Ejecutivo

Frankenstein-Lingua evoluciona de una aplicación de demostración basada en Streamlit hacia un sistema de producción competitivo para hackathon que implementa un **agente multi-modal de decodificación bioacústica** con capacidades avanzadas de IA, procesamiento de audio real, búsqueda semántica y arquitectura distribuida.

### Transformación Clave

**Estado Actual:**
- Aplicación monolítica Streamlit con modo demo
- Agente único con LangChain básico
- Síntesis de audio mediante Web Audio API (sin análisis real)
- Patrones estáticos en JSON
- Sin persistencia ni búsqueda semántica

**Estado Objetivo (v2.0):**
- Arquitectura multi-agente con LangGraph y StateGraph
- API REST FastAPI + UI Streamlit mejorada (arquitectura desacoplada)
- Procesamiento real de audio con librosa (WAV/MP3/FLAC)
- Sistema RAG con ChromaDB para búsqueda semántica
- Embeddings avanzados para comparación inter-especies
- Pipeline DevOps completo con Docker, CI/CD y monitoreo
- Cobertura de testing >80%
- Preservación del modo demo (sin API keys)

---

## Visión de Arquitectura

### Principios Rectores

1. **Modularidad:** Separación clara entre agentes, procesadores, almacenamiento y presentación
2. **Escalabilidad:** Diseño distribuido que permite escalar componentes independientemente
3. **Observabilidad:** Logging estructurado, métricas y health checks en todos los componentes
4. **Compatibilidad:** Mantener modo demo funcional junto con capacidades avanzadas
5. **Estética:** Preservar la identidad visual Bio-Cybernetic Lab

### Arquitectura de Sistemas (High-Level)

```
┌─────────────────────────────────────────────────────────────────┐
│                        CAPA DE PRESENTACIÓN                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────┐      ┌──────────────────────────┐  │
│  │   Streamlit UI         │      │   FastAPI Docs           │  │
│  │   (Enhanced)           │◄─────┤   (Swagger/OpenAPI)      │  │
│  │   - Audio Upload       │      │   - Interactive Testing   │  │
│  │   - Plotly Charts      │      │   - JWT Auth UI          │  │
│  │   - Real-time Metrics  │      └──────────────────────────┘  │
│  │   - Species Comparison │                                     │
│  └────────────▲───────────┘                                     │
│               │                                                  │
└───────────────┼──────────────────────────────────────────────────┘
                │ HTTP/REST
┌───────────────▼──────────────────────────────────────────────────┐
│                      CAPA DE SERVICIOS                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                     FastAPI REST API                        │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │ │
│  │  │  /decode │ │/translate│ │ /analyze │ │   /search    │  │ │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │ │
│  │  - Rate Limiting  - JWT Auth  - Request Validation        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
└───────────────┬──────────────────────────────────────────────────┘
                │
┌───────────────▼──────────────────────────────────────────────────┐
│                   CAPA DE ORQUESTACIÓN                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                LangGraph StateGraph                        │  │
│  │  ┌────────────┐  ┌────────────┐  ┌──────────────────┐    │  │
│  │  │  Decoder   │  │ Translator │  │  AudioProcessor  │    │  │
│  │  │   Agent    │─►│   Agent    │◄─┤      Agent       │    │  │
│  │  └────────────┘  └────────────┘  └──────────────────┘    │  │
│  │        │               │                   │               │  │
│  │        └───────────────┼───────────────────┘               │  │
│  │                        ▼                                    │  │
│  │              ┌─────────────────┐                           │  │
│  │              │  Analysis Agent │                           │  │
│  │              └─────────────────┘                           │  │
│  │                                                             │  │
│  │  Shared State: Species, Confidence, Audio Features, etc.   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
└───────────────┬──────────────────────────────────────────────────┘
                │
┌───────────────▼──────────────────────────────────────────────────┐
│                   CAPA DE PROCESAMIENTO                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │ Audio Processor │  │  Model Selector  │  │   RAG Engine │  │
│  │  - librosa      │  │  - GPT-4o        │  │  - ChromaDB  │  │
│  │  - MFCC         │  │  - Claude 3.5    │  │  - Retrieval │  │
│  │  - Spectrograms │  │  - Gemini Pro    │  │  - Embeddings│  │
│  │  - Mel-scale    │  │  - Fallback      │  │              │  │
│  └─────────────────┘  └──────────────────┘  └──────────────┘  │
│                                                                  │
│  ┌─────────────────┐  ┌──────────────────┐                     │
│  │Embedding Engine │  │  Pattern Matcher │                     │
│  │  - Sentence     │  │  - Scientific    │                     │
│  │    Transformers │  │    Papers Index  │                     │
│  │  - Species      │  │  - 20+ Patterns  │                     │
│  │    Comparison   │  │                  │                     │
│  └─────────────────┘  └──────────────────┘                     │
│                                                                  │
└───────────────┬──────────────────────────────────────────────────┘
                │
┌───────────────▼──────────────────────────────────────────────────┐
│                      CAPA DE DATOS                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────┐         ┌──────────────────────────┐   │
│  │   ChromaDB         │         │   File Storage           │   │
│  │   Collections:     │         │   - Audio files (temp)   │   │
│  │   - vocalizations  │         │   - Spectrograms         │   │
│  │   - patterns       │         │   - Analysis results     │   │
│  │   - papers         │         └──────────────────────────┘   │
│  └────────────────────┘                                         │
│                                                                  │
│  ┌────────────────────┐         ┌──────────────────────────┐   │
│  │   Cache Layer      │         │   Config Store           │   │
│  │   - Redis (opt.)   │         │   - Environment vars     │   │
│  │   - In-memory      │         │   - API keys             │   │
│  └────────────────────┘         └──────────────────────────┘   │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Componentes Principales

### 1. Multi-Agent System (LangGraph)

**Responsabilidad:** Orquestación de flujos de trabajo complejos con estado compartido y memoria persistente.

**Agentes Especializados:**

- **DecoderAgent**: Identifica especies, extrae características acústicas, calcula confianza inicial
- **TranslatorAgent**: Traduce señales a interpretación humana usando contexto científico
- **AudioProcessorAgent**: Analiza audio real (MFCC, espectrogramas, features bioacústicas)
- **AnalysisAgent**: Genera métricas cuantitativas, compara con patrones, produce insights

**StateGraph Design:**
- Nodos: Agentes especializados
- Edges: Transiciones condicionales basadas en resultados
- Shared State: `SpeciesState`, `AudioState`, `AnalysisState`
- Checkpointing: Persistencia en cada nodo para debugging/replay

### 2. Advanced Model Integration

**Responsabilidad:** Acceso robusto a múltiples LLMs con selección automática y fallback.

**Estrategia:**
- **Selector Automático**: Elegir modelo según tarea (GPT-4o para multimodal, Claude para texto largo)
- **Retry Logic**: Exponential backoff con 3 reintentos
- **Circuit Breaker**: Desactivar proveedores con fallos consecutivos
- **Demo Mode Fallback**: Siempre disponible cuando no hay API keys

**Proveedores:**
- OpenAI GPT-4o / GPT-4o-mini (multimodal, visión)
- Anthropic Claude 3.5 Sonnet (texto largo, razonamiento)
- Google Gemini Pro Vision (multimodal, alternativa)

### 3. Real Audio Processing Pipeline

**Responsabilidad:** Análisis científico de archivos de audio reales.

**Capacidades:**
- **Formatos soportados**: WAV, MP3, FLAC, OGG
- **Extracción de features**:
  - MFCC (Mel-Frequency Cepstral Coefficients)
  - Espectrogramas (STFT)
  - Mel-spectrogramas
  - Chroma features
  - Zero-crossing rate
  - Spectral centroid, rolloff, contrast
- **Detección de patrones bioacústicos**:
  - Segmentación de vocalizaciones
  - Detección de pulsos/clics
  - Análisis de formantes
  - Comparación con templates conocidos

### 4. RAG System con ChromaDB

**Responsabilidad:** Búsqueda semántica y recuperación de información científica.

**Colecciones:**
- `vocalizations`: Embeddings de vocalizaciones documentadas
- `patterns`: 20+ patrones bioacústicos curados
- `papers`: Abstracts y findings de papers científicos (Project CETI, Nature, etc.)
- `species_profiles`: Perfiles detallados de especies

**Flujo RAG:**
1. Query de usuario → Embedding (SentenceTransformers)
2. Búsqueda de vecinos cercanos en ChromaDB
3. Reranking por relevancia
4. Contexto augmentado → LLM
5. Respuesta enriquecida con citas científicas

### 5. FastAPI REST API

**Responsabilidad:** Interfaz programática robusta y documentada.

**Endpoints principales:**
- `POST /api/v1/decode` - Decodificar audio + metadatos
- `POST /api/v1/translate` - Traducir observación textual
- `POST /api/v1/analyze` - Análisis profundo con features
- `GET /api/v1/search` - Búsqueda semántica en base de conocimiento
- `POST /api/v1/compare` - Comparar vocalizaciones de especies
- `GET /api/v1/species/{name}` - Perfil de especie

**Características:**
- OpenAPI 3.0 completa con ejemplos
- JWT authentication (opcional, para rate limiting)
- Rate limiting por IP/usuario
- Request validation con Pydantic V2
- Response compression (gzip)
- CORS configurado

### 6. Enhanced Streamlit UI

**Responsabilidad:** Interfaz de usuario avanzada con capacidades interactivas.

**Mejoras:**
- **Audio Upload/Preview**: Reproducir audio antes de analizar
- **Plotly Visualizations**: 
  - Espectrogramas interactivos 3D
  - Comparación de especies lado a lado
  - t-SNE/UMAP de embeddings
- **Real-time Dashboard**:
  - Métricas en tiempo real
  - Historial de análisis
  - Visualización de confianza
- **Species Comparison Tool**:
  - Seleccionar 2-4 especies
  - Comparar features acústicas
  - Visualizar similitudes/diferencias

### 7. Embedding & Comparison System

**Responsabilidad:** Representación vectorial y comparación de vocalizaciones.

**Pipeline:**
1. Extracción de features de audio (librosa)
2. Normalización y escalado
3. Embedding con modelo pre-entrenado
4. Almacenamiento en ChromaDB
5. Búsqueda de similitud (cosine similarity)
6. Clustering (DBSCAN/HDBSCAN)
7. Visualización dimensional reducida (t-SNE/UMAP)

**Casos de uso:**
- "Encuentra vocalizaciones similares a esta"
- "Qué especies tienen patrones comunicativos parecidos"
- "Clusteriza todas las vocalizaciones por tipo"

---

## Estrategia de Implementación

### Fases de Desarrollo

#### Fase 1: Fundamentos (Semanas 1-2)
- Reestructurar codebase con nueva arquitectura de directorios
- Implementar LangGraph StateGraph básico con 2 agentes
- Integrar librosa para análisis de audio real
- Setup ChromaDB y colección inicial

#### Fase 2: Backend Robusto (Semanas 2-3)
- Desarrollar FastAPI completo con todos los endpoints
- Implementar sistema RAG con retrieval funcional
- Multi-model selector con fallback
- Sistema de embeddings operacional

#### Fase 3: Frontend Avanzado (Semanas 3-4)
- Mejorar Streamlit UI con Plotly
- Implementar audio upload/preview
- Dashboard de métricas en tiempo real
- Herramienta de comparación de especies

#### Fase 4: DevOps & Testing (Semanas 4-5)
- Dockerfile multi-stage para API y UI
- docker-compose.yml completo
- GitHub Actions CI/CD
- Suite de tests (unit, integration, e2e) >80% coverage

#### Fase 5: Pulido & Documentación (Semana 5)
- Logging estructurado y observabilidad
- Health checks y métricas
- Documentación completa (README, API docs, ADRs)
- Demo mode refinado

---

## Decisiones Arquitectónicas Clave

### ADR-001: LangGraph para Orquestación Multi-Agente

**Contexto:** Necesitamos orquestar múltiples agentes especializados con estado compartido.

**Decisión:** Usar LangGraph StateGraph en lugar de orquestación custom.

**Justificación:**
- StateGraph proporciona gestión de estado declarativa
- Checkpointing automático para debugging
- Visualización de grafos de flujo
- Integración nativa con LangChain
- Soporte para condicionales complejos

**Consecuencias:**
- Dependencia de langgraph>=0.0.20
- Curva de aprendizaje para el equipo
- Mejor mantenibilidad a largo plazo

### ADR-002: ChromaDB como Vector Database

**Contexto:** Requerimos búsqueda semántica de vocalizaciones y papers.

**Decisión:** ChromaDB en lugar de Pinecone/Weaviate/Qdrant.

**Justificación:**
- Embeddable (no requiere servidor separado en desarrollo)
- Open source y gratuito
- Cliente Python nativo
- Soporte para persistencia local y remota
- Suficiente para el alcance del hackathon

**Alternativas consideradas:**
- Pinecone: Requiere cuenta cloud, costo
- Weaviate: Más complejo de desplegar
- FAISS: No tiene servidor, solo local

### ADR-003: Mantener Modo Demo

**Contexto:** No todos los jueces/usuarios tendrán API keys.

**Decisión:** Preservar y mejorar el modo demo sin API keys.

**Justificación:**
- Accesibilidad universal
- Permite demostración sin dependencias externas
- Fallback automático si API falla
- Muestra capacidades del sistema incluso sin IA real

**Implementación:**
- Detectar ausencia de API keys
- Activar respuestas pre-generadas científicamente válidas
- Audio synthesis mantiene Web Audio API
- Patrones JSON siguen siendo authoritative source

### ADR-004: Arquitectura Desacoplada (FastAPI + Streamlit)

**Contexto:** Necesitamos flexibilidad para escalar y diferentes interfaces.

**Decisión:** Separar backend (FastAPI) de frontend (Streamlit).

**Justificación:**
- FastAPI puede servir a múltiples clientes (UI, CLI, mobile)
- Escalabilidad independiente de cada capa
- Testing más fácil de API
- Documentación automática con OpenAPI
- Preparado para agregar otros frontends

**Trade-offs:**
- Mayor complejidad de despliegue
- Latencia adicional por HTTP
- Más código de integración

---

## Requisitos No Funcionales

### Performance
- **Latencia de API**: <2s p95 para análisis simple, <5s para análisis completo
- **Throughput**: 10 req/s por instancia de API
- **Audio Processing**: Archivos hasta 10MB, <30s procesamiento

### Escalabilidad
- Stateless API permite escalar horizontalmente
- ChromaDB puede escalar a millones de vectores
- LangGraph checkpointing permite procesamiento distribuido

### Seguridad
- JWT tokens con expiración de 24h
- Rate limiting: 100 req/hora por IP en modo anónimo
- Validación de inputs en todos los endpoints
- API keys en variables de entorno, nunca en código

### Observabilidad
- Structured logging (JSON) con contexto de request
- Health checks en `/health` y `/ready`
- Métricas Prometheus (opcional): latencias, throughput, errores
- Request tracing con correlation IDs

### Compatibilidad
- Python 3.11+
- Docker para portabilidad
- Variables de entorno para configuración
- Fallback a modo demo sin dependencias externas

---

## Riesgos y Mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Complejidad de LangGraph retrasa desarrollo | Media | Alto | Comenzar con StateGraph simple, iterar |
| Dependencia de APIs externas (rate limits) | Alta | Medio | Modo demo como fallback robusto |
| librosa performance en archivos grandes | Media | Medio | Límite de tamaño 10MB, procesamiento asíncrono |
| Integración ChromaDB con contenedores | Baja | Alto | docker-compose bien configurado, volúmenes persistentes |
| Testing alcanzar 80% coverage | Media | Medio | Escribir tests desde inicio, TDD para features críticas |

---

## Métricas de Éxito

### Objetivos Técnicos
- ✅ 4 agentes LangGraph operacionales
- ✅ 3 LLMs integrados con fallback
- ✅ Procesamiento real de audio WAV/MP3/FLAC
- ✅ RAG funcional con ChromaDB
- ✅ API REST completa (6+ endpoints)
- ✅ >80% test coverage
- ✅ Docker deployment funcional
- ✅ Modo demo preservado

### Objetivos de Hackathon
- 🎯 Demo impresionante en <3 minutos
- 🎯 Documentación clara y profesional
- 🎯 UI visualmente atractiva (Bio-Cybernetic Lab)
- 🎯 Sistema funcional de inicio a fin
- 🎯 Innovación técnica visible (LangGraph, RAG, embeddings)

---

## Conclusión

Este diseño transforma Frankenstein-Lingua de un prototipo educativo en un sistema de producción competitivo para hackathon, manteniendo su esencia (comunicación inter-especies con rigor científico) mientras agrega capacidades avanzadas de IA, procesamiento real de audio, y arquitectura escalable.

La clave del éxito es la implementación incremental por fases, comenzando con los fundamentos sólidos (LangGraph, audio processing) y construyendo hacia las features avanzadas (RAG, embeddings, visualizaciones), siempre manteniendo el modo demo funcional como red de seguridad.

**Próximos pasos:** Revisar technical_specs.md para detalles de implementación de cada componente.
