from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Holding
from app.schemas import HoldingCreate, HoldingPosition, HoldingResponse, PortfolioSummary
from app.services import market_data

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.post("/holdings", response_model=HoldingResponse)
def add_holding(holding: HoldingCreate, db: Session = Depends(get_db)) -> Holding:
    db_holding = Holding(
        ticker=holding.ticker.upper(),
        shares=holding.shares,
        cost_basis=holding.cost_basis,
    )
    db.add(db_holding)
    db.commit()
    db.refresh(db_holding)
    return db_holding


@router.get("/holdings", response_model=list[HoldingResponse])
def list_holdings(db: Session = Depends(get_db)) -> list[Holding]:
    return db.query(Holding).all()


@router.delete("/holdings/{holding_id}")
def delete_holding(holding_id: int, db: Session = Depends(get_db)) -> dict:
    db_holding = db.query(Holding).filter(Holding.id == holding_id).first()
    if not db_holding:
        raise HTTPException(status_code=404, detail=f"Holding {holding_id} not found")
    db.delete(db_holding)
    db.commit()
    return {"deleted": holding_id}


@router.get("/summary", response_model=PortfolioSummary)
def get_summary(db: Session = Depends(get_db)) -> PortfolioSummary:
    holdings = db.query(Holding).all()

    positions: list[HoldingPosition] = []
    total_market_value = 0.0
    total_cost = 0.0

    errors: list[str] = []
    priced: list[tuple[Holding, float, float]] = []
    for h in holdings:
        try:
            current_price = market_data.get_current_price(h.ticker)
        except HTTPException as exc:
            errors.append(f"{h.ticker}: {exc.detail}")
            continue
        market_value = current_price * h.shares
        total_cost_for_holding = h.cost_basis * h.shares
        total_market_value += market_value
        total_cost += total_cost_for_holding
        priced.append((h, current_price, market_value))

    for h, current_price, market_value in priced:
        total_cost_for_holding = h.cost_basis * h.shares
        unrealized_pl = market_value - total_cost_for_holding
        unrealized_pl_pct = (unrealized_pl / total_cost_for_holding * 100) if total_cost_for_holding else 0.0
        weight_pct = (market_value / total_market_value * 100) if total_market_value else 0.0
        positions.append(
            HoldingPosition(
                id=h.id,
                ticker=h.ticker,
                shares=h.shares,
                cost_basis=h.cost_basis,
                current_price=current_price,
                market_value=market_value,
                total_cost=total_cost_for_holding,
                unrealized_pl=unrealized_pl,
                unrealized_pl_pct=unrealized_pl_pct,
                weight_pct=weight_pct,
            )
        )

    total_unrealized_pl = total_market_value - total_cost
    total_unrealized_pl_pct = (total_unrealized_pl / total_cost * 100) if total_cost else 0.0

    return PortfolioSummary(
        total_market_value=total_market_value,
        total_cost=total_cost,
        total_unrealized_pl=total_unrealized_pl,
        total_unrealized_pl_pct=total_unrealized_pl_pct,
        positions=positions,
        errors=errors,
    )
