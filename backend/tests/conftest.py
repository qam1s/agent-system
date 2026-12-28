import json
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from back.config import AppConfig
from back.ioc import AppContainer, create_container, get_container
from back.main import app


def parse_sse(text: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for block in text.split("\n\n"):
        for line in block.splitlines():
            if line.startswith("data: "):
                events.append(json.loads(line.removeprefix("data: ")))
    return events


@pytest.fixture
def container(monkeypatch: pytest.MonkeyPatch) -> AppContainer:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    return create_container(AppConfig(database_url="", default_role="researcher"))


@pytest.fixture
def client(container: AppContainer) -> Iterator[TestClient]:
    app.dependency_overrides[get_container] = lambda: container
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def parse_sse_events() -> Callable[[str], list[dict[str, Any]]]:
    return parse_sse
