from datetime import datetime, timezone

from fastapi import APIRouter

from app.schemas import NewsItem, NewsResponse
from app.services import market_data, sentiment

router = APIRouter(prefix="/news", tags=["news"])


def _extract_fields(raw: dict) -> tuple[str, str | None, str | None, str | None]:
    """Handle both legacy and current yfinance news payload shapes."""
    content = raw.get("content", raw)
    title = content.get("title") or raw.get("title") or ""
    publisher = (
        (content.get("provider") or {}).get("displayName")
        if isinstance(content.get("provider"), dict)
        else raw.get("publisher")
    )
    link = (
        (content.get("canonicalUrl") or {}).get("url")
        if isinstance(content.get("canonicalUrl"), dict)
        else raw.get("link")
    )
    published_raw = content.get("pubDate") or raw.get("providerPublishTime")
    published = None
    if isinstance(published_raw, str):
        published = published_raw
    elif isinstance(published_raw, (int, float)):
        published = datetime.fromtimestamp(published_raw, tz=timezone.utc).isoformat()
    return title, publisher, link, published


@router.get("/{ticker}", response_model=NewsResponse)
def get_news(ticker: str) -> NewsResponse:
    raw_items = market_data.get_news(ticker)

    items: list[NewsItem] = []
    for raw in raw_items:
        title, publisher, link, published = _extract_fields(raw)
        if not title:
            continue
        s = sentiment.score(title)
        items.append(
            NewsItem(
                title=title,
                publisher=publisher,
                link=link,
                published=published,
                sentiment_score=s,
                sentiment_label=sentiment.label(s),
            )
        )

    average = sum(i.sentiment_score for i in items) / len(items) if items else 0.0

    return NewsResponse(
        ticker=ticker.upper(),
        average_sentiment=average,
        overall_label=sentiment.label(average),
        items=items,
    )
