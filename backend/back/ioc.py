from collections.abc import Iterator
from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Depends

from .application.interactors import ChatInteractor
from .config import AppConfig
from .infrastructure.checkpointer import open_checkpointer
from .infrastructure.conversation_runner import GraphConversationRunner
from .infrastructure.langgraph_graph import build_graph
from .infrastructure.mcp_registry import InMemoryMcpRegistry
from .infrastructure.memory_audit import InMemoryAuditWriter
from .infrastructure.memory_idempotency import InMemoryIdempotencyStore
from .infrastructure.researcher import register_researcher
from .infrastructure.role_registry import InMemoryRoleRegistry


@dataclass
class AppContainer:
    config: AppConfig
    audit: InMemoryAuditWriter
    idempotency: InMemoryIdempotencyStore
    roles: InMemoryRoleRegistry
    mcps: InMemoryMcpRegistry
    graph: Any
    interactor: ChatInteractor


def create_container(
    config: AppConfig | None = None, checkpointer: Any | None = None
) -> AppContainer:
    cfg = config or AppConfig.from_env()
    audit = InMemoryAuditWriter()
    idempotency = InMemoryIdempotencyStore()
    roles = InMemoryRoleRegistry()
    register_researcher(roles)
    mcps = InMemoryMcpRegistry()
    graph = build_graph(
        checkpointer=checkpointer,
        roles=roles,
        audit=audit,
        default_role=cfg.default_role,
    )
    runner = GraphConversationRunner(graph)
    interactor = ChatInteractor(runner=runner, idempotency=idempotency)
    return AppContainer(
        config=cfg,
        audit=audit,
        idempotency=idempotency,
        roles=roles,
        mcps=mcps,
        graph=graph,
        interactor=interactor,
    )


def get_config() -> AppConfig:
    return AppConfig.from_env()


ConfigDep = Annotated[AppConfig, Depends(get_config, scope="lifespan")]


def get_checkpointer(config: ConfigDep) -> Iterator[Any]:
    yield from open_checkpointer(config.database_url)


CheckpointerDep = Annotated[Any, Depends(get_checkpointer, scope="lifespan")]


def get_container(config: ConfigDep, checkpointer: CheckpointerDep) -> AppContainer:
    return create_container(config, checkpointer)


ContainerDep = Annotated[AppContainer, Depends(get_container, scope="lifespan")]


def get_interactor(container: ContainerDep) -> ChatInteractor:
    return container.interactor


InteractorDep = Annotated[ChatInteractor, Depends(get_interactor)]
