from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.proposed_change import ChangeStatus, ChangeType

class ProposalCreate(BaseModel):
    client_id: int
    change_type: ChangeType
    details: str  # JSON string
    reason: Optional[str] = None

class ProposalResponse(BaseModel):
    id: int
    rm_id: int
    client_id: int
    change_type: ChangeType
    status: ChangeStatus
    details: str
    reason: Optional[str]
    proposed_at: datetime
    reviewed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class ProposalReview(BaseModel):
    status: ChangeStatus  # approved or rejected