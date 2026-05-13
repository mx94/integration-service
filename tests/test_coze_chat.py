from __future__ import annotations

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(autouse=True)
def _set_test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COZE_VERIFICATION_TOKEN", "coze-secret")
    monkeypatch.setenv("HERMES_API_SERVER_URL", "http://127.0.0.1:8642/v1/chat/completions")
    monkeypatch.setenv("HERMES_API_SERVER_KEY", "hermes-secret")
    monkeypatch.setenv("HERMES_API_SERVER_MODEL", "hermes-agent")
    monkeypatch.setenv("HERMES_SESSION_KEY", "user:mx94")
    monkeypatch.setenv("COZE_DEFAULT_SESSION_ID", "coze:default")


def test_healthcheck_returns_ok():
    app = create_app()
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "integration-service"}


def test_coze_chat_requires_bearer_token():
    app = create_app()
    client = TestClient(app)

    response = client.post("/api/integration/coze/chat", json={"message": {"content": "hello"}})

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing or invalid Authorization header"


def test_coze_chat_rejects_non_json_content_type():
    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/integration/coze/chat",
        headers={"Authorization": "Bearer coze-secret", "Content-Type": "text/plain"},
        content="hello",
    )

    assert response.status_code == 415
    assert response.json()["detail"] == "Content-Type must be application/json"


def test_coze_chat_requires_message_content():
    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/integration/coze/chat",
        headers={"Authorization": "Bearer coze-secret"},
        json={"message": {}},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "message.content is required and must be a non-empty string"


def test_coze_chat_forwards_to_hermes_with_default_session(monkeypatch: pytest.MonkeyPatch):
    upstream_response = httpx.Response(
        200,
        json={
            "choices": [
                {"message": {"content": "Hermes reply"}},
            ]
        },
    )
    captured: dict = {}

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, url: str, headers: dict, json: dict) -> httpx.Response:
            captured["url"] = url
            captured["headers"] = headers
            captured["json"] = json
            return upstream_response

    monkeypatch.setattr("app.services.hermes.httpx.AsyncClient", FakeAsyncClient)

    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/integration/coze/chat",
        headers={"Authorization": "Bearer coze-secret"},
        json={"message": {"content": "hello"}},
    )

    assert response.status_code == 200
    assert response.json() == {"content": "Hermes reply", "session_id": "coze:default"}
    assert captured["url"] == "http://127.0.0.1:8642/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer hermes-secret"
    assert captured["headers"]["X-Hermes-Session-Id"] == "coze:default"
    assert captured["headers"]["X-Hermes-Session-Key"] == "user:mx94"
    assert captured["json"] == {
        "model": "hermes-agent",
        "messages": [{"role": "user", "content": "hello"}],
        "stream": False,
    }


def test_coze_chat_uses_provided_session_id(monkeypatch: pytest.MonkeyPatch):
    upstream_response = httpx.Response(
        200,
        json={
            "choices": [
                {"message": {"content": "Hermes reply"}},
            ]
        },
    )
    captured: dict = {}

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, url: str, headers: dict, json: dict) -> httpx.Response:
            captured["headers"] = headers
            return upstream_response

    monkeypatch.setattr("app.services.hermes.httpx.AsyncClient", FakeAsyncClient)

    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/integration/coze/chat",
        headers={"Authorization": "Bearer coze-secret"},
        json={"message": {"content": "hello"}, "session_id": "coze:custom"},
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "coze:custom"
    assert captured["headers"]["X-Hermes-Session-Id"] == "coze:custom"
