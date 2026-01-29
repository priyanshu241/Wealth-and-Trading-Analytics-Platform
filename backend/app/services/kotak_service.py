# backend/app/services/kotak_service.py
import httpx
import hashlib
import json
from typing import Dict, List, Optional
from datetime import datetime
from app.config import settings

class KotakSecuritiesAPI:
    """
    Kotak Securities API Integration
    Handles authentication, market data, and portfolio sync
    """
    
    BASE_URL = "https://gw-napi.kotaksecurities.com/trading"
    
    def __init__(self):
        self.api_key = settings.KOTAK_API_KEY
        self.api_secret = settings.KOTAK_API_SECRET
        self.access_token = settings.KOTAK_ACCESS_TOKEN
        self.user_id = settings.KOTAK_USER_ID
        self.consumer_key = settings.KOTAK_CONSUMER_KEY
        self.consumer_secret = settings.KOTAK_CONSUMER_SECRET
        self.demo_mode = settings.DEMO_MODE
        
    def _get_headers(self) -> Dict[str, str]:
        """Generate required headers for API calls"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "consumerKey": self.consumer_key,
            "userId": self.user_id
        }
    
    async def get_quote(self, symbol: str, exchange: str = "NSE") -> Optional[Dict]:
        """
        Get live quote for a symbol
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE")
            exchange: Exchange (NSE/BSE)
        
        Returns:
            Quote data or None if in demo mode
        """
        if self.demo_mode:
            return self._get_demo_quote(symbol)
        
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.BASE_URL}/quotes/v1.0/quote"
                params = {
                    "instrumentToken": f"{exchange}:{symbol}",
                }
                
                response = await client.get(
                    url,
                    headers=self._get_headers(),
                    params=params,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return self._parse_quote_response(data)
                else:
                    print(f"Error fetching quote: {response.status_code}")
                    return None
                    
        except Exception as e:
            print(f"Exception in get_quote: {e}")
            return None
    
    async def get_multiple_quotes(self, symbols: List[str], exchange: str = "NSE") -> Dict[str, Dict]:
        """
        Get quotes for multiple symbols
        
        Args:
            symbols: List of stock symbols
            exchange: Exchange (NSE/BSE)
        
        Returns:
            Dictionary with symbol as key and quote data as value
        """
        if self.demo_mode:
            return {symbol: self._get_demo_quote(symbol) for symbol in symbols}
        
        quotes = {}
        for symbol in symbols:
            quote = await self.get_quote(symbol, exchange)
            if quote:
                quotes[symbol] = quote
        
        return quotes
    
    async def get_holdings(self) -> Optional[List[Dict]]:
        """
        Fetch user's holdings from Kotak demat account
        
        Returns:
            List of holdings or demo data if in demo mode
        """
        if self.demo_mode:
            return self._get_demo_holdings()
        
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.BASE_URL}/holdings/v1.0/holdings"
                
                response = await client.get(
                    url,
                    headers=self._get_headers(),
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return self._parse_holdings_response(data)
                else:
                    print(f"Error fetching holdings: {response.status_code}")
                    return None
                    
        except Exception as e:
            print(f"Exception in get_holdings: {e}")
            return None
    
    async def get_indices(self) -> Dict[str, Dict]:
        """
        Get major indices data (Nifty, Sensex, Bank Nifty)
        
        Returns:
            Dictionary with index data
        """
        if self.demo_mode:
            return self._get_demo_indices()
        
        indices = {}
        index_symbols = {
            "NIFTY 50": "NIFTY50",
            "SENSEX": "SENSEX",
            "BANKNIFTY": "BANKNIFTY"
        }
        
        for name, symbol in index_symbols.items():
            quote = await self.get_quote(symbol, "NSE")
            if quote:
                indices[name] = quote
        
        return indices
    
    def _parse_quote_response(self, data: Dict) -> Dict:
        """Parse API quote response to standardized format"""
        try:
            quote_data = data.get("data", {})
            return {
                "symbol": quote_data.get("instrumentToken", "").split(":")[-1],
                "ltp": float(quote_data.get("ltp", 0)),
                "open": float(quote_data.get("open", 0)),
                "high": float(quote_data.get("high", 0)),
                "low": float(quote_data.get("low", 0)),
                "close": float(quote_data.get("close", 0)),
                "volume": int(quote_data.get("volume", 0)),
                "change": float(quote_data.get("change", 0)),
                "change_percent": float(quote_data.get("pChange", 0)),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error parsing quote response: {e}")
            return {}
    
    def _parse_holdings_response(self, data: Dict) -> List[Dict]:
        """Parse API holdings response to standardized format"""
        try:
            holdings_data = data.get("data", [])
            holdings = []
            
            for holding in holdings_data:
                holdings.append({
                    "symbol": holding.get("tradingSymbol"),
                    "isin": holding.get("isin"),
                    "quantity": float(holding.get("quantity", 0)),
                    "average_price": float(holding.get("averagePrice", 0)),
                    "ltp": float(holding.get("ltp", 0)),
                    "pnl": float(holding.get("pnl", 0)),
                    "product": holding.get("product"),
                    "exchange": holding.get("exchange")
                })
            
            return holdings
        except Exception as e:
            print(f"Error parsing holdings response: {e}")
            return []
    
    # Demo mode functions for testing without API
    
    def _get_demo_quote(self, symbol: str) -> Dict:
        """Return demo quote data for testing"""
        import random
        base_prices = {
            "RELIANCE": 2450.50,
            "TCS": 3650.75,
            "INFY": 1550.30,
            "HDFCBANK": 1620.80,
            "ICICIBANK": 1080.40,
            "SBIN": 620.25,
            "BHARTIARTL": 1250.60,
            "ITC": 450.90,
            "WIPRO": 480.20,
            "AXISBANK": 1050.30,
            "TATAMOTORS": 780.50,
            "NIFTY50": 22450.75,
            "SENSEX": 74850.30,
            "BANKNIFTY": 48250.80
        }
        
        base_price = base_prices.get(symbol, 1000.0)
        change_percent = random.uniform(-2.5, 2.5)
        change = base_price * (change_percent / 100)
        ltp = base_price + change
        
        return {
            "symbol": symbol,
            "ltp": round(ltp, 2),
            "open": round(base_price * random.uniform(0.99, 1.01), 2),
            "high": round(ltp * random.uniform(1.0, 1.02), 2),
            "low": round(ltp * random.uniform(0.98, 1.0), 2),
            "close": round(base_price, 2),
            "volume": random.randint(100000, 10000000),
            "change": round(change, 2),
            "change_percent": round(change_percent, 2),
            "timestamp": datetime.now().isoformat()
        }
    
    def _get_demo_holdings(self) -> List[Dict]:
        """Return demo holdings for testing"""
        return [
            {
                "symbol": "RELIANCE",
                "isin": "INE002A01018",
                "quantity": 50,
                "average_price": 2400.0,
                "ltp": 2450.50,
                "pnl": 2525.0,
                "product": "CNC",
                "exchange": "NSE"
            },
            {
                "symbol": "TCS",
                "isin": "INE467B01029",
                "quantity": 30,
                "average_price": 3500.0,
                "ltp": 3650.75,
                "pnl": 4522.5,
                "product": "CNC",
                "exchange": "NSE"
            }
        ]
    
    def _get_demo_indices(self) -> Dict[str, Dict]:
        """Return demo indices data"""
        return {
            "NIFTY 50": self._get_demo_quote("NIFTY50"),
            "SENSEX": self._get_demo_quote("SENSEX"),
            "BANKNIFTY": self._get_demo_quote("BANKNIFTY")
        }


# Initialize global instance
kotak_api = KotakSecuritiesAPI()