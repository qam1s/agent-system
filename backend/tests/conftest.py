from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from back.config import AppConfig
from back.ioc import AppContainer, create_container, get_container
from back.main import app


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
