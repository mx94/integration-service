from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Coze
    coze_verification_token: str

    # Hermes
    hermes_api_server_url: str
    hermes_api_server_key: str
    hermes_api_server_model: str
    hermes_session_key: str
    coze_default_session_id: str



def get_settings() -> Settings:
    return Settings(
        coze_verification_token=os.getenv("COZE_VERIFICATION_TOKEN", ""),
        hermes_api_server_url=os.getenv("HERMES_API_SERVER_URL", "http://127.0.0.1:8642/v1/chat/completions"),
        hermes_api_server_key=os.getenv("HERMES_API_SERVER_KEY", ""),
        hermes_api_server_model=os.getenv("HERMES_API_SERVER_MODEL", "hermes-agent"),
        hermes_session_key=os.getenv("HERMES_SESSION_KEY", "user:mx94"),
        coze_default_session_id=os.getenv("COZE_DEFAULT_SESSION_ID", "coze:default"),
    )
