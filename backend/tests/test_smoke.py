from collections.abc import Callable
from typing import Any

from fastapi.testclient import TestClient
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig

from back.ioc import AppContainer


def test_chat_thread_continues(
    client: TestClient,
    container: AppContainer,
    parse_sse_events: Callable[[str], list[dict[str, Any]]],
):
    r1 = parse_sse_events(
        client.post("/chat", json={"message": "how does the checkpointer work"}).text
    )[0]
    assert "[S1]" in r1["reply"]
    r2 = parse_sse_events(
        client.post(
            "/chat", json={"message": "again", "thread_id": r1["thread_id"]}
        ).text
    )[0]
    assert r2["thread_id"] == r1["thread_id"]
    assert "abstain" in r2["reply"]
    state = container.graph.get_state(
        config={"configurable": {"thread_id": r1["thread_id"]}}
    )
    assert len(state.values["messages"]) == 4


def test_idempotency_key_replays(
    client: TestClient, parse_sse_events: Callable[[str], list[dict[str, Any]]]
):
    headers = {"Idempotency-Key": "test-key-1"}
    a = parse_sse_events(
        client.post("/chat", json={"message": "m1"}, headers=headers).text
    )[0]
    b = parse_sse_events(
        client.post("/chat", json={"message": "other"}, headers=headers).text
    )[0]
    assert a == b


async def test_stream_modes(container: AppContainer):
    config: RunnableConfig = {"configurable": {"thread_id": "test-stream"}}
    msgs = [
        chunk
        async for chunk in container.graph.astream(
            {"messages": [HumanMessage(content="hi")]},
            config=config,
            stream_mode="messages",
        )
    ]
    vals = [
        chunk
        async for chunk in container.graph.astream(
            {"messages": [HumanMessage(content="hi2")]},
            config=config,
            stream_mode="values",
        )
    ]
    assert msgs
    assert vals and "messages" in vals[-1]
