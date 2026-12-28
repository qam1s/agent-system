import os
from collections.abc import Iterator
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver


def open_checkpointer(database_url: str = "") -> Iterator[Any]:
    url = database_url.strip() or os.getenv("DATABASE_URL", "").strip()
    if not url:
        yield InMemorySaver()
        return
    from langgraph.checkpoint.postgres import PostgresSaver

    with PostgresSaver.from_conn_string(url) as saver:
        saver.setup()
        yield saver
