from sqlalchemy import Column, DateTime, Float, Integer, String, func

from app.db import Base


class Holding(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True, nullable=False)
    shares = Column(Float, nullable=False)
    cost_basis = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
