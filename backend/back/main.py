from fastapi import FastAPI

from .controllers.http import router

app = FastAPI(title="agent-system")
app.include_router(router)
