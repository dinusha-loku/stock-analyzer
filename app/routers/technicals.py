import math

from fastapi import APIRouter, Query

from app.schemas import IndicatorPoint, TechnicalsResponse
from app.services import indicators, market_data

router = APIRouter(prefix="/technicals", tags=["technicals"])


def _clean(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return float(value)


@router.get("/{ticker}", response_model=TechnicalsResponse)
def get_technicals(
    ticker: str,
    period: str = Query("6mo", description="e.g. 1mo, 3mo, 6mo, 1y, 2y, 5y, max"),
    interval: str = Query("1d", description="e.g. 1d, 1wk, 1mo"),
) -> TechnicalsResponse:
    history = market_data.get_price_history(ticker, period=period, interval=interval)
    computed = indicators.compute_all(history)

    points = [
        IndicatorPoint(
            date=idx.strftime("%Y-%m-%d"),
            close=_clean(row["close"]),
            sma_20=_clean(row["sma_20"]),
            sma_50=_clean(row["sma_50"]),
            ema_12=_clean(row["ema_12"]),
            ema_26=_clean(row["ema_26"]),
            rsi_14=_clean(row["rsi_14"]),
            macd=_clean(row["macd"]),
            macd_signal=_clean(row["macd_signal"]),
            macd_histogram=_clean(row["macd_histogram"]),
            bollinger_upper=_clean(row["bollinger_upper"]),
            bollinger_lower=_clean(row["bollinger_lower"]),
            bollinger_mid=_clean(row["bollinger_mid"]),
        )
        for idx, row in computed.iterrows()
    ]

    return TechnicalsResponse(ticker=ticker.upper(), period=period, interval=interval, points=points)
