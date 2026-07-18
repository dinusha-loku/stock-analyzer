from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import Base, engine
from app.routers import fundamentals, news, portfolio, technicals

STATIC_DIR = Path(__file__).resolve().parent / "static"

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock Analyzer", version="0.1.0")

app.include_router(fundamentals.router)
app.include_router(technicals.router)
app.include_router(news.router)
app.include_router(portfolio.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
