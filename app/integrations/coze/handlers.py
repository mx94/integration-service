from __future__ import annotations

from typing import Any

from fastapi import HTTPException, Request, status

from app.core.config import get_settings
from app.core.security import require_json_content_type
from app.services.hermes import forward_chat_to_hermes



def _extract_message_content(payload: dict[str, Any]) -> str:
    message = payload.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="message.content is required and must be a non-empty string",
        )
    return content.strip()



def _extract_session_id(payload: dict[str, Any]) -> str:
    session_id = payload.get("session_id")
    settings = get_settings()
    if isinstance(session_id, str) and session_id.strip():
        return session_id.strip()
    return settings.coze_default_session_id


async def handle_coze_chat(request: Request) -> dict[str, str]:
    require_json_content_type(request)
    payload = await request.json()
    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Request body must be a JSON object",
        )

    content = _extract_message_content(payload)
    session_id = _extract_session_id(payload)
    return await forward_chat_to_hermes(message_content=content, session_id=session_id)
