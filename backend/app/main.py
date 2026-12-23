from fastapi import FastAPI

from app.core.logging import setup_logging

setup_logging()

app = FastAPI(title="6.006 Lecture Q&A")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
