from __future__ import annotations

from fastapi import FastAPI

from finmars.presentation.api.v1 import router as v1_router


def create_app() -> FastAPI:
    """Application factory for the FastAPI app."""
    app = FastAPI(
        title="Finmars Platform",
        version="2.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    app.include_router(v1_router, prefix="/api/v1")

    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    return app
