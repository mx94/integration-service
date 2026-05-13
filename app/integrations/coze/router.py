from __future__ import annotations

from fastapi import APIRouter, Request

from app.integrations.coze.auth import verify_coze_request
from app.integrations.coze.handlers import handle_coze_chat

router = APIRouter(prefix="/api/integration/coze", tags=["coze"])


@router.post("/chat")
async def coze_chat(request: Request) -> dict[str, str]:
    verify_coze_request(request)
    return await handle_coze_chat(request)
