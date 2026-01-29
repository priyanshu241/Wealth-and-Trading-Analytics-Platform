# backend/app/api/portfolio.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.portfolio import Portfolio
from app.models.transaction import Transaction, TransactionType
from app.schemas.portfolio import PortfolioCreate, PortfolioResponse, PortfolioUpdate
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services.kotak_service import kotak_api

router = APIRouter(prefix="/api/portfolio", tags=["Portfolio"])

@router.get("/holdings", response_model=List[PortfolioResponse])
async def get_holdings(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all portfolio holdings for current user"""
    
    holdings = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    
    # Update with live prices
    if holdings:
        symbols = [h.symbol for h in holdings]
        live_quotes = await kotak_api.get_multiple_quotes(symbols)
        
        for holding in holdings:
            if holding.symbol in live_quotes:
                quote = live_quotes[holding.symbol]
                holding.current_price = quote.get("ltp", 0)
                holding.current_value = holding.quantity * holding.current_price
                holding.unrealized_pnl = holding.current_value - holding.total_invested
                holding.returns_percentage = (
                    (holding.unrealized_pnl / holding.total_invested) * 100
                    if holding.total_invested > 0 else 0
                )
        
        db.commit()
    
    return holdings

@router.post("/holdings", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED)
async def add_holding(
    holding_data: PortfolioCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a new holding to portfolio"""
    
    # Check if holding already exists
    existing = db.query(Portfolio).filter(
        Portfolio.user_id == current_user.id,
        Portfolio.symbol == holding_data.symbol,
        Portfolio.asset_type == holding_data.asset_type
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Holding already exists. Use update endpoint to modify."
        )
    
    # Get current price
    quote = await kotak_api.get_quote(holding_data.symbol)
    current_price = quote.get("ltp", 0) if quote else 0
    
    # Calculate values
    total_invested = holding_data.quantity * holding_data.average_buy_price
    current_value = holding_data.quantity * current_price
    unrealized_pnl = current_value - total_invested
    returns_percentage = (unrealized_pnl / total_invested) * 100 if total_invested > 0 else 0
    
    # Create holding
    new_holding = Portfolio(
        user_id=current_user.id,
        asset_type=holding_data.asset_type,
        symbol=holding_data.symbol,
        asset_name=holding_data.asset_name,
        quantity=holding_data.quantity,
        average_buy_price=holding_data.average_buy_price,
        current_price=current_price,
        total_invested=total_invested,
        current_value=current_value,
        unrealized_pnl=unrealized_pnl,
        returns_percentage=returns_percentage,
        isin=holding_data.isin,
        exchange=holding_data.exchange
    )
    
    db.add(new_holding)
    db.commit()
    db.refresh(new_holding)
    
    # Create initial buy transaction
    transaction = Transaction(
        user_id=current_user.id,
        portfolio_id=new_holding.id,
        transaction_type=TransactionType.BUY,
        symbol=holding_data.symbol,
        asset_name=holding_data.asset_name,
        quantity=holding_data.quantity,
        price=holding_data.average_buy_price,
        total_amount=total_invested,
        transaction_date=datetime.utcnow()
    )
    
    db.add(transaction)
    db.commit()
    
    return new_holding

@router.put("/holdings/{holding_id}", response_model=PortfolioResponse)
async def update_holding(
    holding_id: int,
    update_data: PortfolioUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a portfolio holding"""
    
    holding = db.query(Portfolio).filter(
        Portfolio.id == holding_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not holding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Holding not found"
        )
    
    # Update fields
    if update_data.quantity is not None:
        holding.quantity = update_data.quantity
    
    if update_data.average_buy_price is not None:
        holding.average_buy_price = update_data.average_buy_price
    
    if update_data.current_price is not None:
        holding.current_price = update_data.current_price
    
    # Recalculate values
    holding.total_invested = holding.quantity * holding.average_buy_price
    holding.current_value = holding.quantity * holding.current_price
    holding.unrealized_pnl = holding.current_value - holding.total_invested
    holding.returns_percentage = (
        (holding.unrealized_pnl / holding.total_invested) * 100
        if holding.total_invested > 0 else 0
    )
    
    db.commit()
    db.refresh(holding)
    
    return holding

@router.delete("/holdings/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_holding(
    holding_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a portfolio holding"""
    
    holding = db.query(Portfolio).filter(
        Portfolio.id == holding_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not holding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Holding not found"
        )
    
    db.delete(holding)
    db.commit()
    
    return None

@router.post("/sync-kotak", response_model=List[PortfolioResponse])
async def sync_kotak_holdings(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync holdings from Kotak Securities account"""
    
    kotak_holdings = await kotak_api.get_holdings()
    
    if not kotak_holdings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not fetch holdings from Kotak. Check API credentials."
        )
    
    synced_holdings = []
    
    for kh in kotak_holdings:
        # Check if already exists
        existing = db.query(Portfolio).filter(
            Portfolio.user_id == current_user.id,
            Portfolio.symbol == kh["symbol"]
        ).first()
        
        if existing:
            # Update existing
            existing.quantity = kh["quantity"]
            existing.average_buy_price = kh["average_price"]
            existing.current_price = kh["ltp"]
            existing.total_invested = existing.quantity * existing.average_buy_price
            existing.current_value = existing.quantity * existing.current_price
            existing.unrealized_pnl = existing.current_value - existing.total_invested
            existing.returns_percentage = (
                (existing.unrealized_pnl / existing.total_invested) * 100
                if existing.total_invested > 0 else 0
            )
            synced_holdings.append(existing)
        else:
            # Create new
            total_invested = kh["quantity"] * kh["average_price"]
            current_value = kh["quantity"] * kh["ltp"]
            
            new_holding = Portfolio(
                user_id=current_user.id,
                asset_type="equity",
                symbol=kh["symbol"],
                asset_name=kh["symbol"],
                quantity=kh["quantity"],
                average_buy_price=kh["average_price"],
                current_price=kh["ltp"],
                total_invested=total_invested,
                current_value=current_value,
                unrealized_pnl=current_value - total_invested,
                returns_percentage=(
                    ((current_value - total_invested) / total_invested) * 100
                    if total_invested > 0 else 0
                ),
                isin=kh.get("isin"),
                exchange=kh.get("exchange")
            )
            
            db.add(new_holding)
            synced_holdings.append(new_holding)
    
    db.commit()
    
    return synced_holdings

@router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all transactions for current user"""
    
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id
    ).order_by(Transaction.transaction_date.desc()).all()
    
    return transactions

@router.post("/transactions", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def add_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a new transaction"""
    
    total_amount = transaction_data.quantity * transaction_data.price
    
    # Find related portfolio
    portfolio = db.query(Portfolio).filter(
        Portfolio.user_id == current_user.id,
        Portfolio.symbol == transaction_data.symbol
    ).first()
    
    new_transaction = Transaction(
        user_id=current_user.id,
        portfolio_id=portfolio.id if portfolio else None,
        transaction_type=transaction_data.transaction_type,
        symbol=transaction_data.symbol,
        asset_name=transaction_data.asset_name,
        quantity=transaction_data.quantity,
        price=transaction_data.price,
        total_amount=total_amount,
        brokerage=transaction_data.brokerage,
        taxes=transaction_data.taxes,
        notes=transaction_data.notes,
        transaction_date=transaction_data.transaction_date
    )
    
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)
    
    return new_transaction