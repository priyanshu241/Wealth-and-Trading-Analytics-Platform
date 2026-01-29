# backend/app/schemas/transaction.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.transaction import TransactionType

class TransactionBase(BaseModel):
    transaction_type: TransactionType
    symbol: str
    asset_name: str
    quantity: float = Field(gt=0)
    price: float = Field(gt=0)
    transaction_date: datetime
    brokerage: Optional[float] = 0.0
    taxes: Optional[float] = 0.0
    notes: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    portfolio_id: Optional[int]
    total_amount: float
    realized_pnl: float
    created_at: datetime
    
    class Config:
        from_attributes = True