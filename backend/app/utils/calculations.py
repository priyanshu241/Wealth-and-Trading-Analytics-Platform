# backend/app/utils/calculations.py
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from scipy import optimize

class FinancialCalculations:
    """Financial metrics and calculations"""
    
    @staticmethod
    def calculate_xirr(cash_flows: List[Tuple[datetime, float]], guess: float = 0.1) -> float:
        """
        Calculate XIRR (Extended Internal Rate of Return)
        
        Args:
            cash_flows: List of (date, amount) tuples. Negative for investments, positive for returns
            guess: Initial guess for IRR
        
        Returns:
            XIRR as percentage
        """
        if not cash_flows or len(cash_flows) < 2:
            return 0.0
        
        try:
            # Sort by date
            cash_flows = sorted(cash_flows, key=lambda x: x[0])
            
            # Convert to days from first transaction
            start_date = cash_flows[0][0]
            days_and_amounts = [
                ((date - start_date).days, amount)
                for date, amount in cash_flows
            ]
            
            def xirr_equation(rate):
                return sum(
                    amount / ((1 + rate) ** (days / 365.0))
                    for days, amount in days_and_amounts
                )
            
            result = optimize.newton(xirr_equation, guess, maxiter=100)
            return round(result * 100, 2)
        except:
            return 0.0
    
    @staticmethod
    def calculate_cagr(
        initial_value: float,
        final_value: float,
        start_date: datetime,
        end_date: datetime
    ) -> float:
        """
        Calculate CAGR (Compound Annual Growth Rate)
        
        Args:
            initial_value: Starting investment value
            final_value: Ending investment value
            start_date: Start date
            end_date: End date
        
        Returns:
            CAGR as percentage
        """
        if initial_value <= 0 or final_value <= 0:
            return 0.0
        
        years = (end_date - start_date).days / 365.25
        if years <= 0:
            return 0.0
        
        cagr = ((final_value / initial_value) ** (1 / years) - 1) * 100
        return round(cagr, 2)
    
    @staticmethod
    def calculate_sharpe_ratio(
        returns: List[float],
        risk_free_rate: float = 6.5
    ) -> float:
        """
        Calculate Sharpe Ratio
        
        Args:
            returns: List of periodic returns (as percentages)
            risk_free_rate: Annual risk-free rate (default 6.5% for India)
        
        Returns:
            Sharpe ratio
        """
        if not returns or len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        excess_returns = returns_array - (risk_free_rate / 12)  # Monthly
        
        if np.std(excess_returns) == 0:
            return 0.0
        
        sharpe = np.mean(excess_returns) / np.std(excess_returns)
        return round(sharpe * np.sqrt(12), 2)  # Annualized
    
    @staticmethod
    def calculate_volatility(returns: List[float]) -> float:
        """
        Calculate annualized volatility (standard deviation of returns)
        
        Args:
            returns: List of periodic returns (as percentages)
        
        Returns:
            Volatility as percentage
        """
        if not returns or len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        volatility = np.std(returns_array) * np.sqrt(252)  # Annualized for daily returns
        return round(volatility, 2)
    
    @staticmethod
    def calculate_beta(
        portfolio_returns: List[float],
        market_returns: List[float]
    ) -> float:
        """
        Calculate Beta (volatility relative to market)
        
        Args:
            portfolio_returns: Portfolio returns
            market_returns: Market (benchmark) returns
        
        Returns:
            Beta value
        """
        if len(portfolio_returns) != len(market_returns) or len(portfolio_returns) < 2:
            return 1.0
        
        portfolio_array = np.array(portfolio_returns)
        market_array = np.array(market_returns)
        
        covariance = np.cov(portfolio_array, market_array)[0][1]
        market_variance = np.var(market_array)
        
        if market_variance == 0:
            return 1.0
        
        beta = covariance / market_variance
        return round(beta, 2)
    
    @staticmethod
    def calculate_alpha(
        portfolio_return: float,
        market_return: float,
        beta: float,
        risk_free_rate: float = 6.5
    ) -> float:
        """
        Calculate Alpha (excess return over expected return)
        
        Args:
            portfolio_return: Portfolio return (%)
            market_return: Market return (%)
            beta: Portfolio beta
            risk_free_rate: Risk-free rate (%)
        
        Returns:
            Alpha as percentage
        """
        expected_return = risk_free_rate + beta * (market_return - risk_free_rate)
        alpha = portfolio_return - expected_return
        return round(alpha, 2)
    
    @staticmethod
    def calculate_diversification_score(
        holdings: List[Dict],
        total_value: float
    ) -> Dict:
        """
        Calculate diversification metrics
        
        Args:
            holdings: List of holdings with current_value
            total_value: Total portfolio value
        
        Returns:
            Diversification metrics
        """
        if not holdings or total_value <= 0:
            return {
                "score": 0.0,
                "concentration_risk": 100.0,
                "number_of_holdings": 0,
                "herfindahl_index": 1.0
            }
        
        # Sort by value
        sorted_holdings = sorted(
            holdings,
            key=lambda x: x.get("current_value", 0),
            reverse=True
        )
        
        # Top 3 concentration
        top3_value = sum(h.get("current_value", 0) for h in sorted_holdings[:3])
        concentration_risk = (top3_value / total_value) * 100
        
        # Herfindahl Index (sum of squared market shares)
        market_shares = [h.get("current_value", 0) / total_value for h in holdings]
        herfindahl = sum(share ** 2 for share in market_shares)
        
        # Diversification score (1-10, higher is better)
        # Based on number of holdings and concentration
        num_holdings = len(holdings)
        score = min(10, num_holdings * 0.5)  # Base score
        score *= (1 - herfindahl)  # Adjust for concentration
        score = max(1, min(10, score * 10))
        
        return {
            "score": round(score, 1),
            "concentration_risk": round(concentration_risk, 2),
            "number_of_holdings": num_holdings,
            "herfindahl_index": round(herfindahl, 3)
        }
    
    @staticmethod
    def calculate_sip_required(
        target_amount: float,
        current_amount: float,
        months: int,
        annual_return: float = 12.0
    ) -> float:
        """
        Calculate monthly SIP required to reach goal
        
        Args:
            target_amount: Target amount needed
            current_amount: Current invested amount
            months: Number of months to goal
            annual_return: Expected annual return (%)
        
        Returns:
            Required monthly SIP amount
        """
        if months <= 0:
            return 0.0
        
        monthly_rate = annual_return / 12 / 100
        
        # Future value of current amount
        fv_current = current_amount * ((1 + monthly_rate) ** months)
        
        # Amount needed from SIP
        remaining = target_amount - fv_current
        
        if remaining <= 0:
            return 0.0
        
        # SIP calculation using FV formula
        if monthly_rate == 0:
            sip = remaining / months
        else:
            sip = remaining * monthly_rate / (((1 + monthly_rate) ** months) - 1)
        
        return round(max(0, sip), 2)
    
    @staticmethod
    def calculate_goal_progress(
        target_amount: float,
        current_amount: float,
        months_elapsed: int,
        total_months: int,
        annual_return: float = 12.0
    ) -> Dict:
        """
        Calculate if goal is on track
        
        Args:
            target_amount: Target amount
            current_amount: Current amount
            months_elapsed: Months since goal started
            total_months: Total months to goal
            annual_return: Expected return
        
        Returns:
            Progress metrics
        """
        if total_months <= 0:
            return {"on_track": False, "progress_percentage": 0}
        
        monthly_rate = annual_return / 12 / 100
        
        # Expected amount at this point
        expected_progress = (months_elapsed / total_months)
        expected_amount = target_amount * expected_progress
        
        progress_percentage = (current_amount / target_amount) * 100
        on_track = current_amount >= expected_amount * 0.9  # 10% tolerance
        
        # Project final amount
        months_remaining = total_months - months_elapsed
        projected_final = current_amount * ((1 + monthly_rate) ** months_remaining)
        
        return {
            "on_track": on_track,
            "progress_percentage": round(progress_percentage, 2),
            "expected_amount": round(expected_amount, 2),
            "projected_final": round(projected_final, 2),
            "shortfall": round(max(0, target_amount - projected_final), 2)
        }