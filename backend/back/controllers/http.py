from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Header
from fastapi.sse import EventSourceResponse

from ..application.dto import ChatInput
from ..ioc import InteractorDep
from .schemas import ChatIn, ChatOut

MAX_CHAT_BODY_BYTES = 64 * 1024

router = APIRouter()


@router.post(
    "/chat",
    response_class=EventSourceResponse,
    max_body_size=MAX_CHAT_BODY_BYTES,
)
def chat(
    body: ChatIn,
    interactor: InteractorDep,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> Iterator[ChatOut]:
    out = interactor(
        ChatInput(message=body.message, thread_id=body.thread_id),
        idempotency_key=idempotency_key,
    )
    yield ChatOut(thread_id=out.thread_id, reply=out.reply)


@router.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}
