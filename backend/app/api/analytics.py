# backend/app/api/analytics.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.models.portfolio import Portfolio, AssetType
from app.models.transaction import Transaction
from app.schemas.analytics import (
    AnalyticsDashboard,
    PortfolioSummary,
    AssetAllocation,
    TopHolding,
    PerformanceMetrics,
    DiversificationScore,
    BenchmarkComparison
)
from app.utils.calculations import FinancialCalculations
from app.services.kotak_service import kotak_api

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/dashboard", response_model=AnalyticsDashboard)
async def get_analytics_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get complete analytics dashboard"""
    
    # Get all holdings
    holdings = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    
    if not holdings:
        # Return empty dashboard
        return AnalyticsDashboard(
            summary=PortfolioSummary(
                total_invested=0,
                current_value=0,
                total_pnl=0,
                total_returns_percentage=0,
                today_pnl=0,
                today_pnl_percentage=0
            ),
            asset_allocation=[],
            top_gainers=[],
            top_losers=[],
            performance_metrics=PerformanceMetrics(),
            diversification=DiversificationScore(
                score=0,
                concentration_risk=0,
                asset_type_diversity=0
            )
        )
    
    # Update live prices
    symbols = [h.symbol for h in holdings]
    live_quotes = await kotak_api.get_multiple_quotes(symbols)
    
    for holding in holdings:
        if holding.symbol in live_quotes:
            quote = live_quotes[holding.symbol]
            old_price = holding.current_price
            holding.current_price = quote.get("ltp", 0)
            holding.current_value = holding.quantity * holding.current_price
            holding.unrealized_pnl = holding.current_value - holding.total_invested
            holding.returns_percentage = (
                (holding.unrealized_pnl / holding.total_invested) * 100
                if holding.total_invested > 0 else 0
            )
    
    db.commit()
    
    # Calculate summary
    total_invested = sum(h.total_invested for h in holdings)
    current_value = sum(h.current_value for h in holdings)
    total_pnl = current_value - total_invested
    total_returns_percentage = (total_pnl / total_invested) * 100 if total_invested > 0 else 0
    
    # Today's P&L (simplified - would need historical data for accurate calculation)
    today_pnl = sum(h.unrealized_pnl * 0.01 for h in holdings)  # Mock 1% of total
    today_pnl_percentage = (today_pnl / current_value) * 100 if current_value > 0 else 0
    
    summary = PortfolioSummary(
        total_invested=round(total_invested, 2),
        current_value=round(current_value, 2),
        total_pnl=round(total_pnl, 2),
        total_returns_percentage=round(total_returns_percentage, 2),
        today_pnl=round(today_pnl, 2),
        today_pnl_percentage=round(today_pnl_percentage, 2)
    )
    
    # Asset allocation
    asset_allocation = {}
    for holding in holdings:
        asset_type = holding.asset_type.value
        if asset_type not in asset_allocation:
            asset_allocation[asset_type] = {
                "value": 0,
                "pnl": 0
            }
        asset_allocation[asset_type]["value"] += holding.current_value
        asset_allocation[asset_type]["pnl"] += holding.unrealized_pnl
    
    asset_allocation_list = [
        AssetAllocation(
            asset_type=asset_type,
            value=round(data["value"], 2),
            percentage=round((data["value"] / current_value) * 100, 2) if current_value > 0 else 0,
            pnl=round(data["pnl"], 2)
        )
        for asset_type, data in asset_allocation.items()
    ]
    
    # Top gainers and losers
    sorted_holdings = sorted(holdings, key=lambda x: x.returns_percentage, reverse=True)
    
    top_gainers = [
        TopHolding(
            symbol=h.symbol,
            asset_name=h.asset_name,
            current_value=round(h.current_value, 2),
            pnl=round(h.unrealized_pnl, 2),
            returns_percentage=round(h.returns_percentage, 2)
        )
        for h in sorted_holdings[:5] if h.returns_percentage > 0
    ]
    
    top_losers = [
        TopHolding(
            symbol=h.symbol,
            asset_name=h.asset_name,
            current_value=round(h.current_value, 2),
            pnl=round(h.unrealized_pnl, 2),
            returns_percentage=round(h.returns_percentage, 2)
        )
        for h in sorted_holdings[-5:] if h.returns_percentage < 0
    ]
    top_losers.reverse()
    
    # Performance metrics (simplified - would need historical data)
    calc = FinancialCalculations()
    
    # Mock CAGR calculation
    oldest_holding = min(holdings, key=lambda x: x.first_buy_date)
    cagr = calc.calculate_cagr(
        total_invested,
        current_value,
        oldest_holding.first_buy_date,
        datetime.utcnow()
    )
    
    performance_metrics = PerformanceMetrics(
        cagr=cagr,
        xirr=None,  # Would need cash flow data
        sharpe_ratio=None,  # Would need return series
        volatility=None,
        beta=1.0,
        alpha=None
    )
    
    # Diversification
    diversification_data = calc.calculate_diversification_score(
        [{"current_value": h.current_value} for h in holdings],
        current_value
    )
    
    diversification = DiversificationScore(
        score=diversification_data["score"],
        concentration_risk=diversification_data["concentration_risk"],
        asset_type_diversity=len(asset_allocation)
    )
    
    # Benchmark comparison (would need market data)
    benchmark_comparison = BenchmarkComparison(
        portfolio_returns=total_returns_percentage,
        nifty_returns=15.0,  # Mock data
        sensex_returns=14.5,
        gold_returns=8.0,
        outperformance=total_returns_percentage - 15.0
    )
    
    return AnalyticsDashboard(
        summary=summary,
        asset_allocation=asset_allocation_list,
        top_gainers=top_gainers,
        top_losers=top_losers,
        performance_metrics=performance_metrics,
        diversification=diversification,
        benchmark_comparison=benchmark_comparison
    )

@router.get("/performance-metrics")
async def get_performance_metrics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed performance metrics"""
    
    holdings = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    transactions = db.query(Transaction).filter(Transaction.user_id == current_user.id).all()
    
    if not holdings:
        return {"message": "No holdings found"}
    
    calc = FinancialCalculations()
    
    total_invested = sum(h.total_invested for h in holdings)
    current_value = sum(h.current_value for h in holdings)
    
    # Calculate XIRR using transactions
    cash_flows = []
    for txn in transactions:
        amount = -txn.total_amount if txn.transaction_type.value == "buy" else txn.total_amount
        cash_flows.append((txn.transaction_date, amount))
    
    # Add current value as final cash flow
    cash_flows.append((datetime.utcnow(), current_value))
    
    xirr = calc.calculate_xirr(cash_flows)
    
    # CAGR
    oldest_date = min(t.transaction_date for t in transactions) if transactions else datetime.utcnow()
    cagr = calc.calculate_cagr(total_invested, current_value, oldest_date, datetime.utcnow())
    
    return {
        "xirr": xirr,
        "cagr": cagr,
        "total_invested": round(total_invested, 2),
        "current_value": round(current_value, 2),
        "absolute_returns": round(current_value - total_invested, 2),
        "percentage_returns": round(((current_value - total_invested) / total_invested) * 100, 2) if total_invested > 0 else 0
    }

@router.get("/market-indices")
async def get_market_indices():
    """Get current market indices"""
    
    indices = await kotak_api.get_indices()
    
    return indices