# backend/app/schemas/portfolio.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.portfolio import AssetType

class PortfolioBase(BaseModel):
    asset_type: AssetType
    symbol: str
    asset_name: str
    quantity: float = Field(gt=0)
    average_buy_price: float = Field(gt=0)
    exchange: Optional[str] = None
    isin: Optional[str] = None

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioUpdate(BaseModel):
    quantity: Optional[float] = None
    average_buy_price: Optional[float] = None
    current_price: Optional[float] = None

class PortfolioResponse(PortfolioBase):
    id: int
    user_id: int
    current_price: float
    total_invested: float
    current_value: float
    unrealized_pnl: float
    returns_percentage: float
    first_buy_date: datetime
    last_updated: datetime
    
    class Config:
        from_attributes = True
