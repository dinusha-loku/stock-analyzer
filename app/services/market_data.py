import pandas as pd
import yfinance as yf
from fastapi import HTTPException


def get_ticker(ticker: str) -> yf.Ticker:
    """Return a fresh Ticker instance per call.

    Deliberately not cached: yfinance's own Ticker object caches .info / .news
    internally for its lifetime, so reusing a cached Ticker across requests
    would freeze prices/fundamentals/news at their first-fetched values for
    the life of the process.
    """
    return yf.Ticker(ticker.strip().upper())


def get_info(ticker: str) -> dict:
    t = get_ticker(ticker)
    info = t.info
    if not info or (info.get("regularMarketPrice") is None and info.get("currentPrice") is None):
        raise HTTPException(status_code=404, detail=f"No data found for ticker '{ticker}'")
    return info


def get_current_price(ticker: str) -> float:
    info = get_info(ticker)
    price = info.get("currentPrice")
    if price is None:
        price = info.get("regularMarketPrice")
    if price is None:
        raise HTTPException(status_code=404, detail=f"No price data for ticker '{ticker}'")
    return float(price)


def get_price_history(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    t = get_ticker(ticker)
    hist = t.history(period=period, interval=interval)
    if hist.empty:
        raise HTTPException(status_code=404, detail=f"No price history for ticker '{ticker}'")
    return hist


def get_news(ticker: str, limit: int = 10) -> list[dict]:
    t = get_ticker(ticker)
    try:
        news = t.news or []
    except Exception:
        news = []
    return news[:limit]
