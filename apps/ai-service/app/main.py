"""
FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import query, index, health

app = FastAPI(
    title=settings.APP_NAME,
    docs_url=f"{settings.API_PREFIX}/docs",
    openapi_url=f"{settings.API_PREFIX}/openapi.json"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router, prefix=settings.API_PREFIX, tags=["Health"])
app.include_router(query.router, prefix=settings.API_PREFIX, tags=["Query"])
app.include_router(index.router, prefix=settings.API_PREFIX, tags=["Indexing"])


@app.get("/")
async def root():
    return {"message": "WaBot AI Service", "status": "running"}
