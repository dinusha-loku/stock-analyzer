from fastapi import APIRouter

from app.schemas import FundamentalsResponse
from app.services import market_data

router = APIRouter(prefix="/fundamentals", tags=["fundamentals"])


@router.get("/{ticker}", response_model=FundamentalsResponse)
def get_fundamentals(ticker: str) -> FundamentalsResponse:
    info = market_data.get_info(ticker)
    return FundamentalsResponse(
        ticker=ticker.upper(),
        name=info.get("longName") or info.get("shortName"),
        sector=info.get("sector"),
        industry=info.get("industry"),
        market_cap=info.get("marketCap"),
        pe_ratio=info.get("trailingPE"),
        forward_pe=info.get("forwardPE"),
        peg_ratio=info.get("trailingPegRatio") or info.get("pegRatio"),
        price_to_book=info.get("priceToBook"),
        dividend_yield=info.get("dividendYield"),
        eps=info.get("trailingEps"),
        revenue=info.get("totalRevenue"),
        profit_margin=info.get("profitMargins"),
        return_on_equity=info.get("returnOnEquity"),
        debt_to_equity=info.get("debtToEquity"),
        fifty_two_week_high=info.get("fiftyTwoWeekHigh"),
        fifty_two_week_low=info.get("fiftyTwoWeekLow"),
        current_price=info.get("currentPrice") or info.get("regularMarketPrice"),
    )
