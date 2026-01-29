# backend/app/models/portfolio.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base

class AssetType(str, enum.Enum):
    EQUITY = "equity"
    MUTUAL_FUND = "mutual_fund"
    CRYPTO = "crypto"
    FIXED_DEPOSIT = "fixed_deposit"
    GOLD = "gold"
    BONDS = "bonds"
    ETF = "etf"
    OTHER = "other"

class Portfolio(Base):
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    asset_type = Column(Enum(AssetType), nullable=False)
    symbol = Column(String, nullable=False, index=True)  # Stock symbol, MF code, etc.
    asset_name = Column(String, nullable=False)
    
    quantity = Column(Float, nullable=False)
    average_buy_price = Column(Float, nullable=False)
    current_price = Column(Float, default=0.0)
    
    total_invested = Column(Float, nullable=False)  # quantity * avg_buy_price
    current_value = Column(Float, default=0.0)  # quantity * current_price
    unrealized_pnl = Column(Float, default=0.0)  # current_value - total_invested
    returns_percentage = Column(Float, default=0.0)
    
    first_buy_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Metadata
    isin = Column(String, nullable=True)  # International Securities Identification Number
    exchange = Column(String, nullable=True)  # NSE, BSE, etc.
    
    # Relationships
    owner = relationship("User", back_populates="portfolios")
    transactions = relationship("Transaction", back_populates="portfolio", cascade="all, delete-orphan")