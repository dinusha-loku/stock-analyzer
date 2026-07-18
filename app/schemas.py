from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FundamentalsResponse(BaseModel):
    ticker: str
    name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    forward_pe: Optional[float] = None
    peg_ratio: Optional[float] = None
    price_to_book: Optional[float] = None
    dividend_yield: Optional[float] = None
    eps: Optional[float] = None
    revenue: Optional[float] = None
    profit_margin: Optional[float] = None
    return_on_equity: Optional[float] = None
    debt_to_equity: Optional[float] = None
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None
    current_price: Optional[float] = None


class IndicatorPoint(BaseModel):
    date: str
    close: float
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    ema_12: Optional[float] = None
    ema_26: Optional[float] = None
    rsi_14: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    bollinger_upper: Optional[float] = None
    bollinger_lower: Optional[float] = None
    bollinger_mid: Optional[float] = None


class TechnicalsResponse(BaseModel):
    ticker: str
    period: str
    interval: str
    points: list[IndicatorPoint]


class NewsItem(BaseModel):
    title: str
    publisher: Optional[str] = None
    link: Optional[str] = None
    published: Optional[str] = None
    sentiment_score: float
    sentiment_label: str


class NewsResponse(BaseModel):
    ticker: str
    average_sentiment: float
    overall_label: str
    items: list[NewsItem]


class HoldingCreate(BaseModel):
    ticker: str = Field(min_length=1)
    shares: float = Field(gt=0)
    cost_basis: float = Field(gt=0)


class HoldingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    shares: float
    cost_basis: float
    created_at: Optional[datetime] = None


class HoldingPosition(BaseModel):
    id: int
    ticker: str
    shares: float
    cost_basis: float
    current_price: float
    market_value: float
    total_cost: float
    unrealized_pl: float
    unrealized_pl_pct: float
    weight_pct: float


class PortfolioSummary(BaseModel):
    total_market_value: float
    total_cost: float
    total_unrealized_pl: float
    total_unrealized_pl_pct: float
    positions: list[HoldingPosition]
    errors: list[str] = []
