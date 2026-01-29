# backend/app/schemas/analytics.py
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class PortfolioSummary(BaseModel):
    total_invested: float
    current_value: float
    total_pnl: float
    total_returns_percentage: float
    today_pnl: float
    today_pnl_percentage: float

class AssetAllocation(BaseModel):
    asset_type: str
    value: float
    percentage: float
    pnl: float

class TopHolding(BaseModel):
    symbol: str
    asset_name: str
    current_value: float
    pnl: float
    returns_percentage: float

class PerformanceMetrics(BaseModel):
    xirr: Optional[float] = None
    cagr: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    volatility: Optional[float] = None
    beta: Optional[float] = None
    alpha: Optional[float] = None

class DiversificationScore(BaseModel):
    score: float  # 1-10
    concentration_risk: float  # % in top 3 holdings
    asset_type_diversity: int  # Number of different asset types
    sector_diversity: Optional[int] = None

class BenchmarkComparison(BaseModel):
    portfolio_returns: float
    nifty_returns: float
    sensex_returns: float
    gold_returns: float
    outperformance: float

class AnalyticsDashboard(BaseModel):
    summary: PortfolioSummary
    asset_allocation: List[AssetAllocation]
    top_gainers: List[TopHolding]
    top_losers: List[TopHolding]
    performance_metrics: PerformanceMetrics
    diversification: DiversificationScore
    benchmark_comparison: Optional[BenchmarkComparison] = None