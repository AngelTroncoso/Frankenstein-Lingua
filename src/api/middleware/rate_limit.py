"""
Rate limiting middleware using slowapi
Configured with per-IP limits and endpoint-specific overrides
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

# Initialize rate limiter with memory backend
# For production, use Redis: storage_uri="redis://localhost:6379"
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100/minute"],
    storage_uri="memory://",
    headers_enabled=True  # Add X-RateLimit-* headers
)
