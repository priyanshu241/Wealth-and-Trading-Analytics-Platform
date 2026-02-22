# backend/app/api/rm.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import json
from datetime import datetime

from app.core.database import get_db
from app.core.dependencies import get_current_rm, get_current_active_user
from app.models.user import User
from app.models.portfolio import Portfolio
from app.models.proposed_change import ProposedChange, ChangeStatus
from app.schemas.user import UserCreate, UserResponse
from app.schemas.proposal import ProposalCreate, ProposalResponse, ProposalReview
from app.core.security import get_password_hash

router = APIRouter(prefix="/api/rm", tags=["Relationship Manager"])

# RM Dashboard
@router.get("/dashboard")
async def rm_dashboard(
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """Get RM dashboard overview"""
    
    # Get all clients
    clients = db.query(User).filter(User.assigned_rm_id == current_rm.id).all()
    
    # Calculate total AUM
    total_aum = 0
    client_performances = []
    
    for client in clients:
        portfolios = db.query(Portfolio).filter(Portfolio.user_id == client.id).all()
        client_value = sum(p.current_value for p in portfolios)
        client_pnl = sum(p.unrealized_pnl for p in portfolios)
        
        total_aum += client_value
        
        client_performances.append({
            "client_id": client.id,
            "client_name": client.full_name,
            "portfolio_value": client_value,
            "total_pnl": client_pnl,
            "returns_pct": (client_pnl / sum(p.total_invested for p in portfolios) * 100) if portfolios else 0
        })
    
    # Sort by performance
    top_performers = sorted(client_performances, key=lambda x: x["returns_pct"], reverse=True)[:5]
    underperformers = sorted(client_performances, key=lambda x: x["returns_pct"])[:5]
    
    return {
        "total_clients": len(clients),
        "total_aum": round(total_aum, 2),
        "top_performers": top_performers,
        "underperformers": underperformers,
        "pending_approvals": db.query(ProposedChange).filter(
            ProposedChange.rm_id == current_rm.id,
            ProposedChange.status == ChangeStatus.PENDING
        ).count()
    }

# Get all clients
@router.get("/clients", response_model=List[UserResponse])
async def get_clients(
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """Get all clients assigned to RM"""
    clients = db.query(User).filter(User.assigned_rm_id == current_rm.id).all()
    return clients

# Assign existing client to RM
@router.put("/clients/{client_id}/assign")
async def assign_existing_client(
    client_id: int,
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """Assign an existing client to current RM"""

    client = db.query(User).filter(
        User.id == client_id,
        User.role == "client"
    ).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    client.assigned_rm_id = current_rm.id
    db.commit()

    return {
        "message": "Client assigned successfully",
        "client_id": client.id,
        "assigned_rm_id": current_rm.id
    }

# Unassign client from RM
@router.put("/clients/{client_id}/unassign")
async def unassign_client(
    client_id: int,
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """Unassign a client from the current RM"""

    client = db.query(User).filter(
        User.id == client_id,
        User.assigned_rm_id == current_rm.id
    ).first()

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found or not assigned to you"
        )

    client.assigned_rm_id = None
    db.commit()

    return {
        "message": "Client unassigned successfully",
        "client_id": client.id
    }


# Create client account
@router.post("/clients", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_client(
    client_data: UserCreate,
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """RM creates a new client account"""
    
    # Check existing
    if db.query(User).filter(User.email == client_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    if db.query(User).filter(User.username == client_data.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create client
    new_client = User(
        email=client_data.email,
        username=client_data.username,
        full_name=client_data.full_name,
        hashed_password=get_password_hash(client_data.password),
        role="client",
        assigned_rm_id=current_rm.id
    )
    
    db.add(new_client)
    db.commit()
    db.refresh(new_client)
    
    return new_client

# View client portfolio
@router.get("/clients/{client_id}/portfolio")
async def get_client_portfolio(
    client_id: int,
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """View specific client's portfolio"""
    
    # Verify client belongs to this RM
    client = db.query(User).filter(
        User.id == client_id,
        User.assigned_rm_id == current_rm.id
    ).first()
    
    if not client:
        raise HTTPException(status_code=404, detail="Client not found or not assigned to you")
    
    # Get portfolio
    holdings = db.query(Portfolio).filter(Portfolio.user_id == client_id).all()
    
    total_invested = sum(h.total_invested for h in holdings)
    current_value = sum(h.current_value for h in holdings)
    
    return {
        "client": {
            "id": client.id,
            "name": client.full_name,
            "email": client.email
        },
        "holdings": holdings,
        "summary": {
            "total_invested": total_invested,
            "current_value": current_value,
            "total_pnl": current_value - total_invested,
            "returns_pct": ((current_value - total_invested) / total_invested * 100) if total_invested > 0 else 0
        }
    }

# Propose change
@router.post("/proposals", response_model=ProposalResponse)
async def create_proposal(
    proposal: ProposalCreate,
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """RM proposes a change to client portfolio"""
    
    # Verify client
    client = db.query(User).filter(
        User.id == proposal.client_id,
        User.assigned_rm_id == current_rm.id
    ).first()
    
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    new_proposal = ProposedChange(
        rm_id=current_rm.id,
        client_id=proposal.client_id,
        change_type=proposal.change_type,
        details=proposal.details,
        reason=proposal.reason,
        rm_signature=f"RM_{current_rm.id}_SIGNED"
    )
    
    db.add(new_proposal)
    db.commit()
    db.refresh(new_proposal)
    
    return new_proposal

# Get proposals
@router.get("/proposals", response_model=List[ProposalResponse])
async def get_proposals(
    current_rm: User = Depends(get_current_rm),
    db: Session = Depends(get_db)
):
    """Get all proposals created by RM"""
    proposals = db.query(ProposedChange).filter(ProposedChange.rm_id == current_rm.id).all()
    return proposals

# Client reviews proposal
@router.put("/proposals/{proposal_id}/review")
async def review_proposal(
    proposal_id: int,
    review: ProposalReview,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Client approves/rejects RM proposal"""
    
    if current_user.role != "client":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only clients can review proposals"
        )

    proposal = db.query(ProposedChange).filter(
        ProposedChange.id == proposal_id,
        ProposedChange.client_id == current_user.id
    ).first()
    
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    
    proposal.status = review.status
    proposal.reviewed_at = datetime.utcnow()
    proposal.client_signature = f"CLIENT_{current_user.id}_SIGNED"
    
    # If approved, execute change
    if review.status == ChangeStatus.APPROVED:

        details = json.loads(proposal.details)

        symbol = details.get("symbol")
        quantity = details.get("quantity", 0)
        price = details.get("price", 0)

        holding = db.query(Portfolio).filter(
            Portfolio.user_id == proposal.client_id,
            Portfolio.symbol == symbol
        ).first()

        # BUY LOGIC
        if proposal.change_type == "buy":
            if holding:
                holding.total_invested += quantity * price
                holding.quantity += quantity
                holding.average_buy_price = holding.total_invested / holding.quantity
                holding.current_value = holding.quantity * price
                holding.unrealized_pnl = holding.current_value - holding.total_invested
            else:
                holding = Portfolio(
                    user_id=proposal.client_id,

                    # REQUIRED FIELDS (CRITICAL)
                    asset_type="EQUITY",
                    symbol=symbol,
                    asset_name=symbol,
                    exchange="NSE",

                    quantity=quantity,
                    average_buy_price=price,
                    current_price=price,

                    total_invested=quantity * price,
                    current_value=quantity * price,
                    unrealized_pnl=0,
                    returns_percentage=0,

                    first_buy_date=datetime.utcnow(),
                    last_updated=datetime.utcnow()
                )
                db.add(holding)


        # SELL LOGIC
        elif proposal.change_type == "sell":
            if not holding or holding.quantity < quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Not enough quantity to sell"
                )

            holding.quantity -= quantity
            holding.total_invested -= quantity * holding.average_buy_price
            holding.current_price = price
            holding.current_value = holding.quantity * price
            holding.unrealized_pnl = holding.current_value - holding.total_invested
            holding.returns_percentage = (
                (holding.unrealized_pnl / holding.total_invested) * 100
                if holding.total_invested > 0 else 0
            )
            holding.last_updated = datetime.utcnow()

            if holding.quantity == 0:
                db.delete(holding)

        proposal.executed_at = datetime.utcnow()
        proposal.status = ChangeStatus.EXECUTED
    
    db.commit()
    
    return {"message": f"Proposal {review.status.value}", "proposal": proposal}

