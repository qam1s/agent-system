from pydantic import BaseModel, Field


class ChatIn(BaseModel):
    message: str = Field(min_length=1)
    thread_id: str | None = None


class ChatOut(BaseModel):
    thread_id: str
    reply: str
