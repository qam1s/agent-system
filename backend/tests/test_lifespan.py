from collections.abc import Iterator
from typing import Any

from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver

from back.ioc import get_checkpointer
from back.main import app


def test_checkpointer_lifespan_opens_and_closes(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    events: list[str] = []

    def fake_checkpointer() -> Iterator[Any]:
        events.append("open")
        yield InMemorySaver()
        events.append("close")

    app.dependency_overrides[get_checkpointer] = fake_checkpointer
    try:
        with TestClient(app) as client:
            assert events == ["open"]
            assert client.get("/health").status_code == 200
            assert client.post("/chat", json={"message": "hello"}).status_code == 200
            assert client.post("/chat", json={"message": "again"}).status_code == 200
    finally:
        app.dependency_overrides.clear()

    assert events == ["open", "close"]
