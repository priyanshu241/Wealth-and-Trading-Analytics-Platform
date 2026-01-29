# backend/app/models/alert.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base

class AlertType(str, enum.Enum):
    PRICE_ABOVE = "price_above"
    PRICE_BELOW = "price_below"
    PORTFOLIO_DROP = "portfolio_drop"
    PORTFOLIO_GAIN = "portfolio_gain"
    GOAL_MILESTONE = "goal_milestone"

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    alert_type = Column(Enum(AlertType), nullable=False)
    symbol = Column(String, nullable=True)  # For price alerts
    
    threshold_value = Column(Float, nullable=False)
    current_value = Column(Float, nullable=True)
    
    is_active = Column(Boolean, default=True)
    is_triggered = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    triggered_at = Column(DateTime, nullable=True)
    
    message = Column(String, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="alerts")