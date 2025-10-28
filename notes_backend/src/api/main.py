from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.notes import router as notes_router

# Create FastAPI app with metadata for OpenAPI and docs
app = FastAPI(
    title="Notes Backend",
    description="A simple FastAPI backend for managing personal notes with JSON persistence.",
    version="1.0.0",
    openapi_tags=[
        {"name": "health", "description": "Service health and meta endpoints"},
        {"name": "notes", "description": "CRUD operations for personal notes"},
    ],
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Consider restricting in production via env var
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure data directory exists on startup without doing heavy IO.
@app.on_event("startup")
def ensure_data_dir() -> None:
    """Ensure the storage data directory exists before handling requests."""
    try:
        # Defer heavy IO; only create the base directory if missing.
        from pathlib import Path
        base_dir = Path(__file__).resolve().parents[2] / "data"
        base_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        # Do not fail startup for directory issues; storage layer will handle lazily.
        # This prevents the app from crashing at import/startup.
        pass


# PUBLIC_INTERFACE
@app.get("/", tags=["health"], summary="Health Check")
def health_check():
    """Health check endpoint for readiness probes.

    Returns:
        dict: A JSON object indicating the service is healthy.
    """
    return {"message": "Healthy"}


# Wire routes
app.include_router(notes_router, prefix="/notes", tags=["notes"])
