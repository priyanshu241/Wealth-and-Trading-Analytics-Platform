# backend/app/schemas/alert.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.alert import AlertType

class AlertBase(BaseModel):
    alert_type: AlertType
    symbol: Optional[str] = None
    threshold_value: float
    message: Optional[str] = None

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    threshold_value: Optional[float] = None
    is_active: Optional[bool] = None

class AlertResponse(AlertBase):
    id: int
    user_id: int
    current_value: Optional[float]
    is_active: bool
    is_triggered: bool
    created_at: datetime
    triggered_at: Optional[datetime]
    
    class Config:
        from_attributes = True