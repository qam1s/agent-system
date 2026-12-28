from fastapi.testclient import TestClient


def test_chat_controller_replies(client: TestClient):
    response = client.post("/chat", json={"message": "how does the checkpointer work"})

    assert response.status_code == 200
    body = response.json()
    assert "[S1]" in body["reply"]
    assert body["thread_id"]


def test_chat_controller_abstains_on_no_hit(client: TestClient):
    body = client.post("/chat", json={"message": "hello"}).json()

    assert "abstain" in body["reply"]


def test_chat_controller_idempotent(client: TestClient):
    headers = {"Idempotency-Key": "controller-key-1"}

    first = client.post("/chat", json={"message": "m1"}, headers=headers).json()
    second = client.post("/chat", json={"message": "other"}, headers=headers).json()

    assert first == second


def test_health_controller(client: TestClient):
    assert client.get("/health").json() == {"ok": True}
