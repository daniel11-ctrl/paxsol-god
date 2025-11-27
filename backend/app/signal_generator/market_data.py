"""
Market Data Aggregator for fetching real-time and historical market data.
"""
import pandas as pd
import numpy as np
from typing import Optional, Dict, List
import logging
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.config import settings

logger = logging.getLogger(__name__)

class MarketDataAggregator:
    """
    Aggregates market data from multiple sources (Binance, etc.)
    """
    
    def __init__(self):
        self.price_collector = PriceCollector(
            api_key=settings.BINANCE_API_KEY,
            api_secret=settings.BINANCE_API_SECRET
        )
    
    async def get_historical_data(
        self, 
        symbol: str, 
        timeframe: str = "1h", 
        limit: int = 200
    ) -> Optional[pd.DataFrame]:
        """
        Get historical OHLCV data for a symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., "BTCUSDT")
            timeframe: Timeframe (e.g., "1h", "4h", "1d")
            limit: Number of candles to fetch
            
        Returns:
            DataFrame with columns: open, high, low, close, volume
        """
        try:
            df = self.price_collector.get_klines(
                symbol=symbol.upper(),
                interval=timeframe,
                limit=limit
            )
            
            if df.empty:
                logger.warning(f"No data found for {symbol}")
                return None
                
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None
    
    async def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current price for a symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., "BTCUSDT")
            
        Returns:
            Current price as float
        """
        try:
            df = await self.get_historical_data(symbol, timeframe="1m", limit=1)
            if df is not None and not df.empty:
                return float(df['close'].iloc[-1])
            return None
        except Exception as e:
            logger.error(f"Error fetching current price for {symbol}: {e}")
            return None
    
    async def get_multiple_symbols(
        self,
        symbols: List[str],
        timeframe: str = "1h",
        limit: int = 200
    ) -> Dict[str, pd.DataFrame]:
        """
        Get historical data for multiple symbols.
        
        Args:
            symbols: List of trading pair symbols
            timeframe: Timeframe (e.g., "1h", "4h", "1d")
            limit: Number of candles to fetch
            
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        results = {}
        for symbol in symbols:
            df = await self.get_historical_data(symbol, timeframe, limit)
            if df is not None:
                results[symbol] = df
        return results
