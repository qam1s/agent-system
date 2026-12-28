from fastapi import APIRouter, Header

from ..application.dto import ChatInput
from ..ioc import InteractorDep
from .schemas import ChatIn, ChatOut

router = APIRouter()


@router.post("/chat", response_model=ChatOut)
def chat(
    body: ChatIn,
    interactor: InteractorDep,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    out = interactor(
        ChatInput(message=body.message, thread_id=body.thread_id),
        idempotency_key=idempotency_key,
    )
    return ChatOut(thread_id=out.thread_id, reply=out.reply)


@router.get("/health")
def health():
    return {"ok": True}
