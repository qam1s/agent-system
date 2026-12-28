from collections.abc import Callable
from typing import Any

from fastapi.testclient import TestClient

from back.controllers.http import MAX_CHAT_BODY_BYTES


def test_chat_controller_replies(
    client: TestClient, parse_sse_events: Callable[[str], list[dict[str, Any]]]
):
    response = client.post("/chat", json={"message": "how does the checkpointer work"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = parse_sse_events(response.text)[0]
    assert "[S1]" in body["reply"]
    assert body["thread_id"]


def test_chat_controller_abstains_on_no_hit(
    client: TestClient, parse_sse_events: Callable[[str], list[dict[str, Any]]]
):
    response = client.post("/chat", json={"message": "hello"})
    body = parse_sse_events(response.text)[0]

    assert "abstain" in body["reply"]


def test_chat_controller_idempotent(
    client: TestClient, parse_sse_events: Callable[[str], list[dict[str, Any]]]
):
    headers = {"Idempotency-Key": "controller-key-1"}

    first = parse_sse_events(
        client.post("/chat", json={"message": "m1"}, headers=headers).text
    )[0]
    second = parse_sse_events(
        client.post("/chat", json={"message": "other"}, headers=headers).text
    )[0]

    assert first == second


def test_chat_controller_rejects_empty_message(client: TestClient):
    response = client.post("/chat", json={"message": ""})

    assert response.status_code == 422


def test_chat_controller_rejects_oversized_body(client: TestClient):
    response = client.post("/chat", json={"message": "x" * (MAX_CHAT_BODY_BYTES + 100)})

    assert response.status_code == 413


def test_health_controller(client: TestClient):
    assert client.get("/health").json() == {"ok": True}
