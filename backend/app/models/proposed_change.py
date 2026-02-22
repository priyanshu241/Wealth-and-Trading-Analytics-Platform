from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base

class ChangeStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"

class ChangeType(str, enum.Enum):
    BUY = "buy"
    SELL = "sell"
    REBALANCE = "rebalance"
    GOAL_UPDATE = "goal_update"

class ProposedChange(Base):
    __tablename__ = "proposed_changes"
    
    id = Column(Integer, primary_key=True, index=True)
    rm_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    change_type = Column(Enum(ChangeType), nullable=False)
    status = Column(Enum(ChangeStatus), default=ChangeStatus.PENDING)
    
    # Change details (JSON stored as text)
    details = Column(Text, nullable=False)  # JSON: {"symbol": "RELIANCE", "quantity": 10, "price": 2500}
    reason = Column(Text, nullable=True)  # Why RM is proposing this
    
    proposed_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)
    executed_at = Column(DateTime, nullable=True)
    
    # Audit trail
    rm_signature = Column(String, nullable=True)  # Digital signature/hash
    client_signature = Column(String, nullable=True)
    
    # Relationships
    rm = relationship("User", foreign_keys=[rm_id], back_populates="proposals_created")
    client = relationship("User", foreign_keys=[client_id], back_populates="proposals_received")