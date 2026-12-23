from fastapi import FastAPI

from app.api.ask import router as ask_router
from app.core.logging import setup_logging

setup_logging()

app = FastAPI(title="6.006 Lecture Q&A")
app.include_router(ask_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
