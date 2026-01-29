# backend/app/schemas/goal.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class GoalBase(BaseModel):
    goal_name: str
    target_amount: float = Field(gt=0)
    target_date: datetime
    expected_return_rate: Optional[float] = 12.0

class GoalCreate(GoalBase):
    pass

class GoalUpdate(BaseModel):
    goal_name: Optional[str] = None
    target_amount: Optional[float] = None
    current_amount: Optional[float] = None
    target_date: Optional[datetime] = None
    expected_return_rate: Optional[float] = None

class GoalResponse(GoalBase):
    id: int
    user_id: int
    current_amount: float
    monthly_investment_required: float
    is_achieved: bool
    created_at: datetime
    
    class Config:
        from_attributes = True