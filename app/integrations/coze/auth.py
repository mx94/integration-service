from __future__ import annotations

from fastapi import HTTPException, Request, status

from app.core.config import get_settings
from app.core.security import extract_bearer_token, verify_expected_token



def verify_coze_request(request: Request) -> None:
    settings = get_settings()
    if not settings.coze_verification_token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="COZE_VERIFICATION_TOKEN is not configured",
        )

    incoming_token = extract_bearer_token(request)
    verify_expected_token(actual=incoming_token, expected=settings.coze_verification_token)
