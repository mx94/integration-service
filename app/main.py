from __future__ import annotations

from fastapi import FastAPI

from app.integrations.coze.router import router as coze_router



def create_app() -> FastAPI:
    app = FastAPI(title="integration-service", version="0.2.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "integration-service"}

    app.include_router(coze_router)
    return app


app = create_app()
