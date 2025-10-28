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
