"""Settings, read from environment variables. The defaults are for development."""

import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///ledger.db")

_default_origins = "http://localhost:8080,http://127.0.0.1:8080"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", _default_origins).split(",")
    if origin.strip()
]
