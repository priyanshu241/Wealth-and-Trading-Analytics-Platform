# backend/app/api/goals.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate, GoalResponse
from app.utils.calculations import FinancialCalculations

router = APIRouter(prefix="/api/goals", tags=["Goals"])

@router.get("/", response_model=List[GoalResponse])
async def get_goals(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all goals for current user"""
    
    goals = db.query(Goal).filter(Goal.user_id == current_user.id).all()
    return goals

@router.post("/", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
async def create_goal(
    goal_data: GoalCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new goal"""
    
    # Calculate months to goal
    months_to_goal = (goal_data.target_date - datetime.utcnow()).days / 30
    
    if months_to_goal <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target date must be in the future"
        )
    
    # Calculate monthly investment required
    calc = FinancialCalculations()
    monthly_sip = calc.calculate_sip_required(
        goal_data.target_amount,
        0,  # Starting from 0
        int(months_to_goal),
        goal_data.expected_return_rate
    )
    
    new_goal = Goal(
        user_id=current_user.id,
        goal_name=goal_data.goal_name,
        target_amount=goal_data.target_amount,
        target_date=goal_data.target_date,
        expected_return_rate=goal_data.expected_return_rate,
        monthly_investment_required=monthly_sip
    )
    
    db.add(new_goal)
    db.commit()
    db.refresh(new_goal)
    
    return new_goal

@router.put("/{goal_id}", response_model=GoalResponse)
async def update_goal(
    goal_id: int,
    goal_data: GoalUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a goal"""
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    # Update fields
    if goal_data.goal_name is not None:
        goal.goal_name = goal_data.goal_name
    
    if goal_data.target_amount is not None:
        goal.target_amount = goal_data.target_amount
    
    if goal_data.current_amount is not None:
        goal.current_amount = goal_data.current_amount
        # Check if achieved
        if goal.current_amount >= goal.target_amount:
            goal.is_achieved = True
    
    if goal_data.target_date is not None:
        goal.target_date = goal_data.target_date
    
    if goal_data.expected_return_rate is not None:
        goal.expected_return_rate = goal_data.expected_return_rate
    
    # Recalculate monthly SIP
    months_remaining = (goal.target_date - datetime.utcnow()).days / 30
    if months_remaining > 0:
        calc = FinancialCalculations()
        goal.monthly_investment_required = calc.calculate_sip_required(
            goal.target_amount,
            goal.current_amount,
            int(months_remaining),
            goal.expected_return_rate
        )
    
    db.commit()
    db.refresh(goal)
    
    return goal

@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    goal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a goal"""
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    db.delete(goal)
    db.commit()
    
    return None

@router.get("/{goal_id}/progress")
async def get_goal_progress(
    goal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed progress for a goal"""
    
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    
    # Calculate progress
    total_months = (goal.target_date - goal.created_at).days / 30
    months_elapsed = (datetime.utcnow() - goal.created_at).days / 30
    
    calc = FinancialCalculations()
    progress = calc.calculate_goal_progress(
        goal.target_amount,
        goal.current_amount,
        int(months_elapsed),
        int(total_months),
        goal.expected_return_rate
    )
    
    return {
        "goal_id": goal.id,
        "goal_name": goal.goal_name,
        "target_amount": goal.target_amount,
        "current_amount": goal.current_amount,
        "progress_percentage": progress["progress_percentage"],
        "on_track": progress["on_track"],
        "projected_final": progress["projected_final"],
        "shortfall": progress["shortfall"],
        "months_remaining": int(max(0, (goal.target_date - datetime.utcnow()).days / 30)),
        "monthly_sip_required": goal.monthly_investment_required
    }