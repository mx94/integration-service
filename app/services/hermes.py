from __future__ import annotations

from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings



def extract_text_from_openai_payload(payload: dict[str, Any]) -> str:
    choices = payload.get("choices") if isinstance(payload, dict) else None
    if not isinstance(choices, list):
        return ""

    texts: list[str] = []
    for item in choices:
        if not isinstance(item, dict):
            continue
        message = item.get("message")
        if not isinstance(message, dict):
            continue
        content = message.get("content")
        if isinstance(content, str) and content.strip():
            texts.append(content.strip())

    return "\n\n".join(texts)


async def forward_chat_to_hermes(*, message_content: str, session_id: str) -> dict[str, str]:
    settings = get_settings()
    if not settings.hermes_api_server_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="HERMES_API_SERVER_KEY is not configured",
        )

    payload = {
        "model": settings.hermes_api_server_model,
        "messages": [{"role": "user", "content": message_content}],
        "stream": False,
    }
    headers = {
        "Authorization": f"Bearer {settings.hermes_api_server_key}",
        "Content-Type": "application/json",
        "X-Hermes-Session-Id": session_id,
        "X-Hermes-Session-Key": settings.hermes_session_key,
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        upstream = await client.post(settings.hermes_api_server_url, headers=headers, json=payload)

    try:
        upstream_json = upstream.json()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Hermes API server returned non-JSON response",
        ) from exc

    if upstream.status_code >= 400:
        raise HTTPException(status_code=upstream.status_code, detail=upstream_json)

    return {
        "content": extract_text_from_openai_payload(upstream_json),
        "session_id": session_id,
    }
