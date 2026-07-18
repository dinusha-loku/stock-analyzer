# Stock Analyzer

FastAPI backend for stock analysis: fundamentals, technicals, news sentiment, and portfolio tracking. Uses free data via `yfinance`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interactive docs at `http://localhost:8000/docs`.

## Endpoints

- `GET /fundamentals/{ticker}` — company info and valuation ratios (P/E, PEG, ROE, margins, etc.)
- `GET /technicals/{ticker}?period=6mo&interval=1d` — price history with SMA/EMA, RSI, MACD, Bollinger Bands
- `GET /news/{ticker}` — recent headlines with VADER sentiment scoring
- `POST /portfolio/holdings` — add a holding `{ticker, shares, cost_basis}`
- `GET /portfolio/holdings` — list holdings
- `DELETE /portfolio/holdings/{id}` — remove a holding
- `GET /portfolio/summary` — current value, P&L, and allocation across holdings

Portfolio data persists in a local SQLite file (`stock_analyzer.db`, gitignored).

## Notes

- Data comes from Yahoo Finance via `yfinance` — free, but rate-limited and not real-time.
- This is an MVP: no auth, no caching layer, single-process SQLite. Revisit before any multi-user or production use.
