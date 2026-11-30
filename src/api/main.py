"""
Frankenstein Lingua API - Main FastAPI Application
Production-ready REST API for bioacoustic decoding and inter-species communication
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import logging

from src.api.middleware.rate_limit import limiter
from src.api.routes import health, decode, translate, search, analyze, species, compare, router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Frankenstein Lingua API",
    version="2.0.0",
    description="Bioacoustic decoding and inter-species communication API with AI-powered translation, pattern recognition, and semantic routing capabilities.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add rate limiting state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS Middleware - Allow all origins for hackathon
# PRODUCTION: Restrict to specific domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For hackathon - restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip compression middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Global error handlers
@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    logger.error(f"Internal server error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": str(exc),
            "status_code": 500
        }
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "Not Found",
            "detail": "The requested resource was not found",
            "status_code": 404
        }
    )


@app.exception_handler(422)
async def validation_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": str(exc),
            "status_code": 422
        }
    )


# Mount routers
app.include_router(health.router, tags=["Health"])
app.include_router(decode.router, prefix="/api/v1", tags=["Decode"])
app.include_router(translate.router, prefix="/api/v1", tags=["Translate"])
app.include_router(search.router, prefix="/api/v1", tags=["Search"])
app.include_router(analyze.router, prefix="/api/v1", tags=["Analyze"])
app.include_router(species.router, prefix="/api/v1", tags=["Species"])
app.include_router(compare.router, prefix="/api/v1", tags=["Compare"])
app.include_router(router.router, prefix="/api/v1", tags=["Router"])


@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Frankenstein Lingua API starting up...")
    logger.info(f"📡 API available at http://localhost:8000")
    logger.info(f"📚 Documentation at http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 Frankenstein Lingua API shutting down...")
